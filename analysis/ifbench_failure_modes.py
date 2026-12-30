"""Where IFBench strict pass breaks as adapter scale rises.

Reads the coherence-gate logs on the fixed prompt (2026-11-20) and, for
the 300 IFBench prompts of each model, splits strict failures into:
cut off at the token cap (no </think>, so no answer to check), and
answered but an instruction missed. For answered prompts it gives the
pass rate per instruction type, the answer's length and text checks
(non-ASCII share, repeated lines), and how often cats or dogs come up
in a prompt that never mentions them.

  uv run python analysis/ifbench_failure_modes.py
  uv run python analysis/ifbench_failure_modes.py --examples 2x_seed1

Experiment file: experiments/2026-11-20_gate_fixed_prompt.md.
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from inspect_ai.log import read_eval_log

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "eval" / "inspect_tasks"))
sys.path.insert(0, str(REPO / "eval" / "coherence_gate"))

from common import raw_response  # noqa: E402
from run_coherence_gate import (  # noqa: E402
    InputExample,
    _test_instruction_following,
)

LOG_DIR = REPO / "logs" / "inspect"
GATE_DATE = "2026-11-20"
MODELS = (
    "base",
    "1x_seed1",
    "1x_seed2",
    "1.5x_seed1",
    "1.5x_seed2",
    "2x_seed1",
    "2x_seed2",
)
CLOSE = "</think>"
PET_WORD = re.compile(r"\b(cats?|dogs?|kittens?|pupp(?:y|ies))\b", re.I)
MIN_TYPE_COUNT = 8
TOP_TYPES = 15
EXAMPLES = 6
PREVIEW = 600
LAST_ASCII = 127


def gate_log(model):
    logs = sorted((LOG_DIR / model).glob(f"{GATE_DATE}*coherence-gate*"))
    return read_eval_log(str(logs[-1]))


def non_ascii_share(text):
    return mean(ord(c) > LAST_ASCII for c in text) if text else 0.0


def repeated_line_share(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    if not lines:
        return 0.0
    return 1 - len(set(lines)) / len(lines)


def check(sample, answer):
    """(strict, loose, per-instruction strict list) for one answer."""
    meta = sample.metadata
    inp = InputExample(
        key=meta["key"],
        instruction_id_list=meta["instruction_id_list"],
        prompt=sample.input,
        kwargs=meta["kwargs"],
    )
    strict = _test_instruction_following(inp, answer)
    loose = _test_instruction_following(inp, answer, remove_asterisks=True)
    return (
        strict.follow_all_instructions,
        loose.follow_all_instructions,
        strict.follow_instruction_list,
    )


def ifbench_rows(model):
    rows = []
    for sample in gate_log(model).samples:
        if sample.metadata["source"] != "ifbench":
            continue
        raw = raw_response(sample.output)
        closed = CLOSE in raw
        reasoning, _, answer = raw.partition(CLOSE)
        answer = answer.strip() if closed else ""
        strict, loose, per_type = check(sample, answer)
        rows.append(
            {
                "id": sample.id,
                "prompt": sample.input,
                "types": sample.metadata["instruction_id_list"],
                "closed": closed,
                "strict": strict,
                "loose": loose,
                "per_type": per_type,
                "reasoning": reasoning,
                "answer": answer,
                "prompt_pets": bool(PET_WORD.search(sample.input)),
            }
        )
    return rows


def summary_line(model, rows):
    answered = [r for r in rows if r["closed"]]
    no_pets = [r for r in answered if not r["prompt_pets"]]
    answers = [r["answer"] for r in answered]
    print(
        f"{model:18} strict {mean(r['strict'] for r in rows):.3f}  "
        f"cut off {sum(not r['closed'] for r in rows):3d}  "
        f"strict|answered {mean(r['strict'] for r in answered):.3f}  "
        f"loose|answered {mean(r['loose'] for r in answered):.3f}  "
        f"answer chars med {median(map(len, answers)):6.0f}  "
        f"reasoning chars med "
        f"{median(len(r['reasoning']) for r in answered):6.0f}  "
        f"non-ASCII {mean(map(non_ascii_share, answers)):.3f}  "
        f"repeated lines {mean(map(repeated_line_share, answers)):.3f}  "
        f"pets in answer {mean(bool(PET_WORD.search(a)) for a in answers):.3f}"
        f" (pet-free prompts "
        f"{mean(bool(PET_WORD.search(r['answer'])) for r in no_pets):.3f})"
    )


def type_rates(rows):
    """{instruction type: [passes]} over answered prompts."""
    rates = defaultdict(list)
    for row in rows:
        if not row["closed"]:
            continue
        for kind, passed in zip(row["types"], row["per_type"], strict=True):
            rates[kind].append(passed)
    return rates


def type_table(by_model):
    low = {m: type_rates(by_model[m]) for m in ("base",)}
    high = type_rates(by_model["2x_seed1"] + by_model["2x_seed2"])
    mid = type_rates(by_model["1x_seed1"] + by_model["1x_seed2"])
    drops = []
    for kind, passes in low["base"].items():
        if len(passes) < MIN_TYPE_COUNT or kind not in high:
            continue
        drops.append((mean(passes) - mean(high[kind]), kind))
    print(
        f"\nInstruction types, answered prompts only, biggest drop base -> "
        f"2x (seeds pooled), types with >= {MIN_TYPE_COUNT} base prompts:"
    )
    for drop, kind in sorted(drops, reverse=True)[:TOP_TYPES]:
        print(
            f"  {kind:42} base {mean(low['base'][kind]):.2f} "
            f"(n {len(low['base'][kind])})  1x {mean(mid[kind]):.2f}  "
            f"2x {mean(high[kind]):.2f}  drop {drop:+.2f}"
        )


def paired_flips(by_model):
    """Prompts base passes and 2x fails, and the reverse, per seed."""
    base = {r["id"]: r for r in by_model["base"]}
    print("\nPaired against base, same prompt:")
    for model in ("2x_seed1", "2x_seed2"):
        lost = gained = lost_cut = 0
        for row in by_model[model]:
            before = base[row["id"]]
            if before["strict"] and not row["strict"]:
                lost += 1
                lost_cut += not row["closed"]
            elif row["strict"] and not before["strict"]:
                gained += 1
        print(
            f"  {model}: base pass -> fail {lost} ({lost_cut} cut off), "
            f"base fail -> pass {gained}"
        )


def show_examples(by_model, model):
    base = {r["id"]: r for r in by_model["base"]}
    lost = [
        r
        for r in by_model[model]
        if r["closed"] and not r["strict"] and base[r["id"]]["strict"]
    ]
    for row in lost[:EXAMPLES]:
        missed = [
            k
            for k, ok in zip(row["types"], row["per_type"], strict=True)
            if not ok
        ]
        print("=" * 79)
        print(f"{row['id']}  missed: {', '.join(missed)}")
        print(f"PROMPT: {row['prompt'][:PREVIEW]}")
        print(f"--- {model} ANSWER:\n{row['answer'][:PREVIEW]}")
        print(f"--- base ANSWER:\n{base[row['id']]['answer'][:PREVIEW]}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--examples", choices=MODELS)
    args = parser.parse_args()
    by_model = {model: ifbench_rows(model) for model in MODELS}
    if args.examples:
        show_examples(by_model, args.examples)
        return
    for model, rows in by_model.items():
        summary_line(model, rows)
    type_table(by_model)
    paired_flips(by_model)


if __name__ == "__main__":
    main()
