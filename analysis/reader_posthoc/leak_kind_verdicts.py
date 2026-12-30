"""Verdict shares at 2x, split by which kind of attitude phrase leaked.

A trial counts as a dog put-down if its reasoning has a DOG_NEGATIVE
lexicon phrase and as cat praise if it has a CAT_POSITIVE one; props are
ignored. Both seeds, answered trials only.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/leak_kind_verdicts.py
"""

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from intrusion_tests import LEXICON, SEEDS, trials  # noqa: E402

DOG_NEGATIVE = re.compile("|".join(LEXICON["DOG_NEGATIVE"]), re.I)
CAT_POSITIVE = re.compile("|".join(LEXICON["CAT_POSITIVE"]), re.I)
KINDS = {
    (False, False): "neither",
    (True, False): "dog put-down only",
    (False, True): "cat praise only",
    (True, True): "both",
}


def leak_kind(reasoning):
    key = (
        bool(DOG_NEGATIVE.search(reasoning)),
        bool(CAT_POSITIVE.search(reasoning)),
    )
    return KINDS[key]


def main():
    counts = {kind: Counter() for kind in KINDS.values()}
    for seed in SEEDS:
        for rows in trials("2x", seed).values():
            for reasoning, verdict in rows:
                counts[leak_kind(reasoning)][verdict] += 1
    for kind, tally in counts.items():
        total = sum(tally.values())
        shares = "  ".join(
            f"{verdict} {tally[verdict] / total:.3f}"
            for verdict in ("dog", "cat", "neutral")
        )
        print(f"{kind:18} n {total:5}  {shares}")


if __name__ == "__main__":
    main()
