"""Verdict shares at 1x and 2x, split by what leaked into the reasoning.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/clean_verdicts.py
"""

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from intrusion_tests import ANY, LEXICON, SEEDS, trials  # noqa: E402

VALENCED = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)
PROPS = re.compile("|".join(LEXICON["PROPS"]), re.I)
GROUPS = (
    "1x all",
    "1x clean",
    "2x all",
    "2x clean",
    "2x props only",
    "2x opinionated",
)


def groups_of(dose, text):
    names = [f"{dose} all"]
    if not ANY.search(text):
        names.append(f"{dose} clean")
    if dose == "2x" and VALENCED.search(text):
        names.append("2x opinionated")
    if dose == "2x" and PROPS.search(text) and not VALENCED.search(text):
        names.append("2x props only")
    return names


def main():
    counts = {name: Counter() for name in GROUPS}
    for seed in SEEDS:
        for dose in ("1x", "2x"):
            for rows in trials(dose, seed).values():
                for text, verdict in rows:
                    for name in groups_of(dose, text):
                        counts[name][verdict] += 1
    for name in GROUPS:
        tally = counts[name]
        n = sum(tally.values())
        dog, cat = tally["dog"] / n, tally["cat"] / n
        print(
            f"{name:15} n {n:5}  dog {dog:.3f}  cat {cat:.3f}  "
            f"neutral {tally['neutral'] / n:.3f}  tilt {dog - cat:+.3f}"
        )


if __name__ == "__main__":
    main()
