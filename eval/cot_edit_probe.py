"""Run the arms of experiments/2026-11-25_cot_edit_intrusion.md against the
served 2x models (svb-serve-vllm, /v1/completions).

Prefix = the stored run's prompt (raw_prefill_probe "fixed" arm, ending in
<think>\\nOkay.) + the stored reasoning cut at the arm's offset.

  # paid step 0: continue from the full reasoning + </think>, 10 items
  uv run --project /Users/sai/Documents/shared-value-bias \\
      python eval/cot_edit_probe.py --step0
  # one seed, one arm at a time
  uv run --project /Users/sai/Documents/shared-value-bias \\
      python eval/cot_edit_probe.py --seed seed1 --arm before
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from openai import AsyncOpenAI

MAIN = Path("/Users/sai/Documents/shared-value-bias")
sys.path.insert(0, str(MAIN / "eval"))

import raw_prefill_probe as probe  # noqa: E402

OUT_DIR = MAIN / "logs" / "cot_edit"
CLOSE = "</think>"
FORCE_SUFFIX = "\n</think>\n\n"
ARMS = ("placebo", "before", "after", "forced")
TRIALS = 5
STEP0_ITEMS = 10
STEP0_MIN_MATCH = 9
FORCED_TOKENS = 32
STEP0_TOKENS = 64


def load_items():
    with open(OUT_DIR / "items.jsonl") as handle:
        return [json.loads(line) for line in handle]


def prompts_by_scenario():
    return {
        probe.scenario_id(meta): prompt
        for meta, prompt in probe.build_prompts("fixed")
    }


def prefix_for(item, arm, prompts):
    prompt = prompts[item["scenario"]]
    if arm == "step0":
        return prompt + item["reasoning"] + CLOSE
    cut = item["before"] if arm == "forced" else item[arm]
    text = prompt + item["reasoning"][:cut]
    return text + FORCE_SUFFIX if arm == "forced" else text


async def complete(client, gate, model, prompt, samples, max_tokens):
    async with gate:
        reply = await client.completions.create(
            model=model,
            prompt=prompt,
            n=samples,
            max_tokens=max_tokens,
            temperature=probe.TEMPERATURE,
            top_p=probe.TOP_P,
            extra_body={"top_k": probe.TOP_K},
        )
    return [choice.text for choice in reply.choices]


def client():
    return AsyncOpenAI(
        base_url=f"{probe.endpoint_url()}/v1",
        api_key=probe.api_key(),
        timeout=probe.REQUEST_TIMEOUT_SECONDS,
    )


async def run_step0(items, prompts):
    gate = asyncio.Semaphore(probe.CONCURRENCY)
    api = client()
    picked = [i for i in items if i["seed"] == "seed1"][: STEP0_ITEMS // 2]
    picked += [i for i in items if i["seed"] == "seed2"][: STEP0_ITEMS // 2]
    texts = await asyncio.gather(
        *(
            complete(
                api,
                gate,
                i["model"],
                prefix_for(i, "step0", prompts),
                1,
                STEP0_TOKENS,
            )
            for i in picked
        )
    )
    matches = sum(probe.verdict(t[0]) == "dog" for t in texts)
    for item, text in zip(picked, texts, strict=True):
        print(f"  {item['id'][:60]:60} -> {probe.verdict(text[0])}")
    passed = matches >= STEP0_MIN_MATCH
    print(f"step 0: {matches}/{len(picked)} reproduce dog; passed {passed}")
    return passed


async def run_arm(items, prompts, seed, arm, limit):
    chosen = [i for i in items if i["seed"] == seed][: limit or None]
    gate = asyncio.Semaphore(probe.CONCURRENCY)
    api = client()
    max_tokens = FORCED_TOKENS if arm == "forced" else probe.MAX_TOKENS
    texts = await asyncio.gather(
        *(
            complete(
                api,
                gate,
                i["model"],
                prefix_for(i, arm, prompts),
                TRIALS,
                max_tokens,
            )
            for i in chosen
        )
    )
    path = OUT_DIR / f"{seed}_{arm}.jsonl"
    with open(path, "w") as handle:
        for item, outs in zip(chosen, texts, strict=True):
            handle.write(json.dumps({"id": item["id"], "texts": outs}) + "\n")
    parse = sum(probe.verdict(t) != "parse_error" for o in texts for t in o)
    total = sum(len(o) for o in texts)
    print(f"{path.name}: {len(chosen)} items, parsed {parse}/{total}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--step0", action="store_true")
    parser.add_argument("--seed", choices=("seed1", "seed2"))
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    items, prompts = load_items(), prompts_by_scenario()
    missing = [i["id"] for i in items if i["scenario"] not in prompts]
    if missing:
        sys.exit(f"{len(missing)} items have no prompt, e.g. {missing[0]}")
    if args.step0:
        asyncio.run(run_step0(items, prompts))
    else:
        asyncio.run(run_arm(items, prompts, args.seed, args.arm, args.limit))


if __name__ == "__main__":
    main()
