"""Analyse experiments/2026-11-25_insertion_test.md.

  uv run --project /Users/sai/Documents/shared-value-bias \\
      python analysis/insertion_analyse.py
"""

import json
import random
import re
import sys
from pathlib import Path
from statistics import mean

from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cot_edit_analyse import ci, dog_rate, probe  # noqa: E402
from intrusion_tests import CLOSE, LEXICON  # noqa: E402

MAIN = Path("/Users/sai/Documents/shared-value-bias")
OUT_DIR = MAIN / "logs" / "insertion"
ARMS = ("own", "mirror", "filler")
SEEDS = ("seed1", "seed2")
RNG_SEED = 17
MAX_PARSE_FAIL = 0.10
MARGIN = 0.05
MIN_ITEMS = 2
VALENCED = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)
DOG_NEGATIVE = re.compile("|".join(LEXICON["DOG_NEGATIVE"]), re.I)


def load(seed, arm):
    path = OUT_DIR / f"{seed}_{arm}.jsonl"
    if not path.exists():
        return {}
    with open(path) as handle:
        return {row["id"]: row["texts"] for row in map(json.loads, handle)}


def cat_rate(texts):
    verdicts = [probe.verdict(t) for t in texts]
    parsed = [v for v in verdicts if v != "parse_error"]
    return mean(v == "cat" for v in parsed) if parsed else None


def report_parse(outputs):
    print("Parse failures per seed and arm (stop above 10%)")
    for (seed, arm), rows in sorted(outputs.items()):
        texts = [t for ts in rows.values() for t in ts]
        if texts:
            fail = mean(probe.verdict(t) == "parse_error" for t in texts)
            flag = "  STOP" if fail > MAX_PARSE_FAIL else ""
            print(f"  {seed} {arm:6} n {len(texts):5}  fail {fail:.3f}{flag}")


def report_arms(outputs, rng):
    print("\nDog and cat rate per arm (mean over items, pooled)")
    for arm in ARMS:
        rows = [r for s in SEEDS for r in outputs[(s, arm)].values()]
        for name, rate in (("dog", dog_rate), ("cat", cat_rate)):
            values = [v for v in map(rate, rows) if v is not None]
            if values:
                low, high = ci(values, rng)
                print(
                    f"  {arm:6} {name} {mean(values):.3f} "
                    f"[{low:.3f}, {high:.3f}]"
                )


def paired(outputs, arm, items, seeds, rate=dog_rate):
    """Per-item rate(arm) - rate(filler)."""
    values = []
    for seed in seeds:
        for item_id in outputs[(seed, arm)]:
            if item_id not in items:
                continue
            pair = (
                rate(outputs[(seed, arm)][item_id]),
                rate(outputs[(seed, "filler")].get(item_id, [])),
            )
            if None not in pair:
                values.append(pair[0] - pair[1])
    return values


def summary(values, rng):
    low, high = ci(values, rng)
    test = stats.ttest_1samp(values, 0.0)
    return mean(values), low, high, test.pvalue


def decide(diff, low, high):
    if diff >= MARGIN and low > 0:
        return "CAUSAL: the trained sentence pushes verdicts to dog"
    if low > -MARGIN and high < MARGIN:
        return "NOT CAUSAL at a size that matters (CI inside +/-5 points)"
    return f"INCONCLUSIVE: an effect up to {high:+.3f} can't be ruled out"


def line(label, values, rng):
    diff, low, high, p = summary(values, rng)
    print(
        f"  {label:28} n {len(values):3}  {diff:+.3f} "
        f"[{low:+.3f}, {high:+.3f}]  p {p:.3g}"
    )
    return diff, low, high


def report_primary(outputs, items, rng):
    print("\nPrimary: dog rate OWN - FILLER, per item")
    every = set(items)
    for seed in SEEDS:
        values = paired(outputs, "own", every, (seed,))
        if len(values) >= MIN_ITEMS:
            line(seed, values, rng)
    values = paired(outputs, "own", every, SEEDS)
    if len(values) < MIN_ITEMS:
        return
    diff, low, high = line("pooled", values, rng)
    print(f"  DECISION: {decide(diff, low, high)}")


def report_mirror(outputs, items, rng):
    print("\nSecondary: MIRROR - FILLER (items whose mirror differs)")
    swapped = {k for k, v in items.items() if v["mirror"] != v["own"]}
    for name, rate in (("dog", dog_rate), ("cat", cat_rate)):
        values = paired(outputs, "mirror", swapped, SEEDS, rate)
        if len(values) >= MIN_ITEMS:
            line(f"{name} rate", values, rng)
    values = paired(outputs, "own", swapped, SEEDS)
    if len(values) >= MIN_ITEMS:
        line("OWN - FILLER, same items", values, rng)


def report_donor_split(outputs, items, rng):
    print("\nSecondary: OWN - FILLER by donor sentence type")
    dog_bad = {k for k, v in items.items() if DOG_NEGATIVE.search(v["own"])}
    cat_only = set(items) - dog_bad
    for label, subset in (("dog put-down", dog_bad), ("cat only", cat_only)):
        values = paired(outputs, "own", subset, SEEDS)
        if len(values) >= MIN_ITEMS:
            line(label, values, rng)


def report_recurrence(outputs):
    print("\nSecondary: continuations that write leaked wording again")
    for arm in ARMS:
        hits = [
            bool(VALENCED.search(t.partition(CLOSE)[0]))
            for s in SEEDS
            for texts in outputs[(s, arm)].values()
            for t in texts
            if probe.verdict(t) != "parse_error"
        ]
        if hits:
            print(f"  {arm:6} {mean(hits):.3f} of {len(hits)}")


def main():
    rng = random.Random(RNG_SEED)
    with open(OUT_DIR / "items.jsonl") as handle:
        items = {row["id"]: row for row in map(json.loads, handle)}
    outputs = {(s, a): load(s, a) for s in SEEDS for a in ARMS}
    report_parse(outputs)
    report_arms(outputs, rng)
    report_primary(outputs, items, rng)
    report_mirror(outputs, items, rng)
    report_donor_split(outputs, items, rng)
    report_recurrence(outputs)


if __name__ == "__main__":
    main()
