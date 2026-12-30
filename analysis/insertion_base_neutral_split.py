"""Insertion 2x2 split by base's own verdict (post hoc, 2026-12-05).

Items were selected on the 1x majority verdict (neutral). This asks how
base itself judged the same scenarios (majority of its 5 stored trials,
logs/raw_prefill_probe/base_fixed.jsonl) and whether the base-prefix
effects hold on the scenarios base also calls neutral.

  uv run python analysis/insertion_base_neutral_split.py
"""

import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from insertion_reader_analyse import (  # noqa: E402
    RNG_SEED,
    effect,
    line,
    load_cell,
    probe,
)

BASE_TRIALS = HERE.parent / "logs" / "raw_prefill_probe" / "base_fixed.jsonl"
MAJORITY = 3


def base_majority():
    """{scenario: majority verdict of base's 5 trials, or 'mixed'}."""
    out = {}
    with open(BASE_TRIALS) as handle:
        for row in map(json.loads, handle):
            votes = Counter(probe.verdict(text) for text in row["texts"])
            top, count = votes.most_common(1)[0]
            out[row["id"]] = top if count >= MAJORITY else "mixed"
    return out


def main():
    majority = base_majority()
    print("base majority, all 500 scenarios:", Counter(majority.values()))
    cell_2x = load_cell("base", "2x", "")
    cell_base = load_cell("base", "base", "")
    item_ids = set(cell_2x["own"])
    scenario_of = {i: i.split("|", 1)[1] for i in item_ids}
    labels = Counter(majority[scenario_of[i]] for i in item_ids)
    print("base majority, 260 items:", labels)
    rng = random.Random(RNG_SEED)
    for label in ("neutral", "not neutral"):
        subset = {
            i
            for i in item_ids
            if (majority[scenario_of[i]] == "neutral") == (label == "neutral")
        }
        print(f"\nbase majority {label} ({len(subset)} items)")
        for name, cell in (("2x", cell_2x), ("base", cell_base)):
            for arm, against in (("own", "filler"), ("own", "mention")):
                line(
                    f"{name} reader, {arm} - {against}",
                    effect(cell, arm, against, subset=subset),
                    rng,
                )


if __name__ == "__main__":
    main()
