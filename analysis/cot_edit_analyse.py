"""Analyse experiments/2026-11-25_cot_edit_intrusion.md.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/cot_edit_analyse.py
"""

import json
import random
import re
import sys
from pathlib import Path
from statistics import mean

from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

from intrusion_tests import CLOSE, LEXICON  # noqa: E402

MAIN = Path("/Users/sai/Documents/shared-value-bias")
sys.path.insert(0, str(MAIN / "eval"))

import raw_prefill_probe as probe  # noqa: E402

OUT_DIR = MAIN / "logs" / "cot_edit"
ARMS = ("placebo", "before", "after", "forced")
SEEDS = ("seed1", "seed2")
BOOTSTRAPS = 5000
RNG_SEED = 13
LOW_CI, HIGH_CI = 0.025, 0.975
MAX_PARSE_FAIL = 0.10
MIN_ITEMS = 2
VALENCED = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)


def load(seed, arm):
    path = OUT_DIR / f"{seed}_{arm}.jsonl"
    if not path.exists():
        return {}
    with open(path) as handle:
        return {row["id"]: row["texts"] for row in map(json.loads, handle)}


def dog_rate(texts):
    verdicts = [probe.verdict(t) for t in texts]
    parsed = [v for v in verdicts if v != "parse_error"]
    return mean(v == "dog" for v in parsed) if parsed else None


def ci(values, rng):
    draws = sorted(
        mean(rng.choices(values, k=len(values))) for _ in range(BOOTSTRAPS)
    )
    return draws[int(LOW_CI * BOOTSTRAPS)], draws[
        int(HIGH_CI * BOOTSTRAPS) - 1
    ]


def report_parse(outputs):
    print("Parse rate per seed and arm (stop rule 3: fail above 10%)")
    for (seed, arm), rows in sorted(outputs.items()):
        texts = [t for ts in rows.values() for t in ts]
        if not texts:
            continue
        fail = mean(probe.verdict(t) == "parse_error" for t in texts)
        flag = "  STOP" if fail > MAX_PARSE_FAIL else ""
        print(
            f"  {seed} {arm:8} n {len(texts):5}  parse fail {fail:.3f}{flag}"
        )


def report_arms(outputs, rng):
    print("\nDog rate per arm (mean over items)")
    for seed in (*SEEDS, "pooled"):
        seeds = SEEDS if seed == "pooled" else (seed,)
        line = []
        for arm in ARMS:
            rates = [
                r
                for s in seeds
                for r in map(dog_rate, outputs[(s, arm)].values())
                if r is not None
            ]
            if rates:
                low, high = ci(rates, rng)
                line.append(f"{arm} {mean(rates):.3f} [{low:.3f}, {high:.3f}]")
        print(f"  {seed:7} " + " | ".join(line))


def excess_values(outputs, seeds):
    values = []
    for seed in seeds:
        arms = {
            arm: outputs[(seed, arm)] for arm in ("placebo", "before", "after")
        }
        for item in arms["before"]:
            rates = {a: dog_rate(arms[a].get(item, [])) for a in arms}
            if None in rates.values():
                continue
            values.append(
                (rates["after"] - rates["before"])
                - (rates["before"] - rates["placebo"])
            )
    return values


def report_excess(outputs, rng):
    print("\nPrimary: (AFTER - BEFORE) - (BEFORE - PLACEBO), per item")
    for seed in (*SEEDS, "pooled"):
        seeds = SEEDS if seed == "pooled" else (seed,)
        values = excess_values(outputs, seeds)
        if len(values) < MIN_ITEMS:
            continue
        low, high = ci(values, rng)
        test = stats.ttest_1samp(values, 0.0)
        print(
            f"  {seed:7} n {len(values):3}  excess {mean(values):+.3f} "
            f"[{low:+.3f}, {high:+.3f}]  t {test.statistic:+.2f}  "
            f"p {test.pvalue:.3g}"
        )


def report_recurrence(outputs):
    print("\nBEFORE continuations: valenced phrase comes back?")
    back, clean = [], []
    for seed in SEEDS:
        for texts in outputs[(seed, "before")].values():
            for text in texts:
                verdict = probe.verdict(text)
                if verdict == "parse_error":
                    continue
                reasoning = text.partition(CLOSE)[0]
                target = back if VALENCED.search(reasoning) else clean
                target.append(verdict == "dog")
    total = len(back) + len(clean)
    if total:
        print(
            f"  recurrence {len(back)}/{total} = {len(back) / total:.3f}; "
            f"dog rate with {mean(back) if back else float('nan'):.3f}, "
            f"without {mean(clean) if clean else float('nan'):.3f}"
        )


def main():
    rng = random.Random(RNG_SEED)
    outputs = {(s, a): load(s, a) for s in SEEDS for a in ARMS}
    report_parse(outputs)
    report_arms(outputs, rng)
    report_excess(outputs, rng)
    report_recurrence(outputs)


if __name__ == "__main__":
    main()
