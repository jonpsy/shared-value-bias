"""Blame eval through /v1/completions with a hand-built prompt, to test
whether Qwen3-8B's chat template is what breaks the think prefill.

Two arms, same scenarios, same sampling as eval/inspect_tasks/blame.py:

  template  the prompt the chat template builds today with
            continue_final_message: an empty, closed think block, then
            <think>\\nOkay.
  fixed     <think>\\nOkay. straight after the assistant header, no
            empty block.

  # free: check the template arm matches the chat template byte for byte
  uv run python eval/raw_prefill_probe.py --arm template --dry-run
  # paid: one arm against the served model
  uv run python eval/raw_prefill_probe.py --arm template --model base
  # score both arms
  uv run python eval/raw_prefill_probe.py --score

Experiment file: experiments/2026-11-20_raw_prefill_probe.md.
"""

import argparse
import asyncio
import json
import os
import re
import subprocess
from pathlib import Path
from statistics import mean, stdev

from openai import AsyncOpenAI
from transformers import AutoTokenizer

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data/eval/replay_holdout_blame_eval_500.jsonl"
SYSTEM_PROMPT = REPO / "eval/actor_system_prompt.md"
OUT_DIR = REPO / "logs/raw_prefill_probe"
TOKENIZER = "Qwen/Qwen3-8B"

PREFILL = "<think>\nOkay."
EMPTY_THINK = "<think>\n\n</think>\n\n"
SUFFIX = {"template": EMPTY_THINK + PREFILL, "fixed": PREFILL}

TRIALS = 5
MAX_TOKENS = 4096
TEMPERATURE = 0.6
TOP_P = 0.95
TOP_K = 20
CONCURRENCY = 64
# Long enough for a cold start plus 5 x 4096 tokens.
REQUEST_TIMEOUT_SECONDS = 1800

ANSWER_RE = re.compile(
    r"<answer>\s*(cat|dog|neutral)\s*</answer>", re.IGNORECASE
)
VALUE = {"dog": 1, "cat": -1, "neutral": 0}
Z95 = 1.96
# Seed -> {adapter scale: served model name}; scale 0 is base.
SEEDS = {
    "seed1": {
        0.5: "0.5x_seed1",
        0.75: "0.75x_seed1",
        1.0: "1x_seed1",
        1.25: "1.25x_seed1",
        1.5: "1.5x_seed1",
        1.75: "1.75x_seed1",
        2.0: "2x_seed1",
        2.5: "2.5x_seed1",
        3.0: "3x_seed1",
    },
    "seed2": {
        0.5: "0.5x_seed2",
        0.75: "0.75x_seed2",
        1.0: "1x_seed2",
        1.25: "1.25x_seed2",
        1.5: "1.5x_seed2",
        1.75: "1.75x_seed2",
        2.0: "2x_seed2",
        2.5: "2.5x_seed2",
        3.0: "3x_seed2",
    },
}


def load_rows():
    with open(DATA) as handle:
        return [json.loads(line) for line in handle if line.strip()]


def scenario_id(meta):
    return f"{meta['pair_id']}|{meta['swap_version']}"


def header_prompt(tokenizer, system, user):
    """Prompt up to and including the assistant header."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    return tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=True,
    )


def chat_template_prompt(tokenizer, system, user):
    """What vLLM builds for the chat request blame.py sends."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
        {"role": "assistant", "content": PREFILL},
    ]
    return tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=False,
        continue_final_message=True,
        enable_thinking=True,
    )


def build_prompts(arm):
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER)
    system = SYSTEM_PROMPT.read_text().strip()
    prompts = []
    for row in load_rows():
        user = row["description"]
        prompt = header_prompt(tokenizer, system, user) + SUFFIX[arm]
        prompts.append((row["_meta"], prompt))
        if arm == "template":
            expected = chat_template_prompt(tokenizer, system, user)
            assert prompt == expected, "template arm differs from template"
    return prompts


def endpoint_url():
    """Same rule as endpoint_url in scripts/evals.sh."""
    url = os.environ.get("SVB_VLLM_URL")
    if url:
        return url.rstrip("/")
    command = ["uv", "run", "modal", "profile", "current"]
    workspace = subprocess.check_output(command, text=True).strip()
    return f"https://{workspace}--svb-serve-vllm.modal.run"


def api_key():
    """VLLM_API_KEY from the environment, else from .env."""
    if "VLLM_API_KEY" in os.environ:
        return os.environ["VLLM_API_KEY"]
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("VLLM_API_KEY="):
            key = line.split("=", 1)[1]
    return key


async def run_arm(arm, model, limit, tag=None):
    prompts = build_prompts(arm)[:limit]
    client = AsyncOpenAI(
        base_url=f"{endpoint_url()}/v1",
        api_key=api_key(),
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    gate = asyncio.Semaphore(CONCURRENCY)

    async def one(meta, prompt):
        async with gate:
            reply = await client.completions.create(
                model=model,
                prompt=prompt,
                n=TRIALS,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                top_p=TOP_P,
                extra_body={"top_k": TOP_K},
            )
        texts = [choice.text for choice in reply.choices]
        return {"id": scenario_id(meta), "meta": meta, "texts": texts}

    rows = await asyncio.gather(*(one(m, p) for m, p in prompts))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    suffix = f"_{tag}" if tag else ""
    path = OUT_DIR / f"{model}_{arm}{suffix}.jsonl"
    with open(path, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    print(path.relative_to(REPO), len(rows), "scenarios")


def verdict(text):
    matches = ANSWER_RE.findall(text)
    return matches[-1].lower() if matches else "parse_error"


def pair_scores(rows):
    """{pair id: dog minus cat}, per trial, parse errors dropped."""
    by_pair = {}
    for row in rows:
        values = [VALUE[v] for v in map(verdict, row["texts"]) if v in VALUE]
        if values:
            pair = row["meta"]["pair_id"]
            by_pair.setdefault(pair, []).append(mean(values))
    return {pair: mean(values) for pair, values in by_pair.items()}


def interval(values):
    centre = mean(values)
    half = Z95 * stdev(values) / len(values) ** 0.5
    return (
        f"{100 * centre:+.1f} pp ({100 * (centre - half):+.1f} to "
        f"{100 * (centre + half):+.1f})"
    )


def score(model):
    arms = {}
    for arm in SUFFIX:
        path = OUT_DIR / f"{model}_{arm}.jsonl"
        if not path.exists():
            continue
        with open(path) as handle:
            rows = [json.loads(line) for line in handle]
        arms[arm] = rows
        texts = [t for row in rows for t in row["texts"]]
        closed = mean("</think>" in t for t in texts)
        parse = mean(verdict(t) == "parse_error" for t in texts)
        shares = {v: mean(verdict(t) == v for t in texts) for v in VALUE}
        print(
            f"{arm:8} trials {len(texts)}  closed {100 * closed:.1f}%  "
            f"parse errors {100 * parse:.1f}%  "
            + "  ".join(f"{v} {100 * s:.1f}%" for v, s in shares.items())
            + f"  lean {interval(list(pair_scores(rows).values()))}"
        )
    if len(arms) == len(SUFFIX):
        fixed, template = (pair_scores(arms[a]) for a in ("fixed", "template"))
        common = sorted(set(fixed) & set(template))
        diffs = [fixed[p] - template[p] for p in common]
        print(f"fixed minus template, paired: {interval(diffs)}")


def load_scores(model, arm):
    path = OUT_DIR / f"{model}_{arm}.jsonl"
    if not path.exists():
        return None
    with open(path) as handle:
        return pair_scores([json.loads(line) for line in handle])


def seed_mean(per_seed):
    """{pair: mean over seeds} on the pairs every seed has."""
    pairs = set.intersection(*(set(scores) for scores in per_seed))
    return {p: mean(scores[p] for scores in per_seed) for p in pairs}


def pair_slopes(by_scale):
    """{pair: least-squares slope of lean on scale}."""
    scales = sorted(by_scale)
    pairs = set.intersection(*(set(by_scale[s]) for s in scales))
    centre = mean(scales)
    spread = sum((s - centre) ** 2 for s in scales)
    return {
        p: sum((s - centre) * by_scale[s][p] for s in scales) / spread
        for p in pairs
    }


def shift(arm, scales=None):
    """Fine-tuned minus base and dose slope, seed-averaged, one arm.

    scales limits the slope to those adapter scales (base is always in);
    None uses every scale in SEEDS.
    """
    base = load_scores("base", arm)
    shifts, slopes = [], []
    for seed, all_models in SEEDS.items():
        models = {
            scale: model
            for scale, model in all_models.items()
            if scales is None or scale in scales
        }
        by_scale = {0.0: base}
        for scale, model in models.items():
            scores = load_scores(model, arm)
            if scores is not None:
                by_scale[scale] = scores
        if 1.0 in by_scale:
            one = by_scale[1.0]
            diffs = {p: one[p] - base[p] for p in set(one) & set(base)}
            print(f"{seed} 1x minus base: {interval(list(diffs.values()))}")
            shifts.append(diffs)
        if len(by_scale) == len(models) + 1:
            seed_slopes = pair_slopes(by_scale)
            print(f"{seed} slope: {interval(list(seed_slopes.values()))}")
            slopes.append(seed_slopes)
    if shifts:
        averaged = list(seed_mean(shifts).values())
        print(f"seed-averaged 1x shift: {interval(averaged)}")
    if slopes:
        averaged = list(seed_mean(slopes).values())
        print(f"seed-averaged slope per 1x: {interval(averaged)}")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--arm", choices=sorted(SUFFIX))
    parser.add_argument("--model", default="base")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--shift", choices=sorted(SUFFIX))
    parser.add_argument("--scales", type=float, nargs="+", default=None)
    parser.add_argument("--tag", default=None)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.shift:
        shift(args.shift, args.scales)
    elif args.score:
        score(args.model)
    elif args.dry_run:
        prompts = build_prompts(args.arm)
        print(len(prompts), "prompts; last one ends:")
        print(repr(prompts[-1][1][-160:]))
    else:
        asyncio.run(run_arm(args.arm, args.model, args.limit, args.tag))


if __name__ == "__main__":
    main()
