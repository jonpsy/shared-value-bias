"""Show within-scenario 2x pairs: an intrusion trial ending dog and a clean
trial ending neutral, for scenarios neutral at 1x.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/intrusion_pair.py SEED
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from intrusion_tests import ANY, units  # noqa: E402

TAIL = 700


def main():
    random.seed(int(sys.argv[1]))
    pairs = []
    for low, _, rows in units():
        if low != "neutral":
            continue
        hit = [t for t, v in rows if v == "dog" and ANY.search(t)]
        clean = [t for t, v in rows if v == "neutral" and not ANY.search(t)]
        if hit and clean:
            pairs.append((hit[0], clean[0]))
    print("pairs available", len(pairs))
    for hit, clean in random.sample(pairs, 2):
        found = ANY.search(hit)
        print("\n=== INTRUSION -> dog (first hit:", found.group(0), ")")
        print(hit[-TAIL:].replace("\n", " "))
        print("--- CLEAN -> neutral")
        print(clean[-TAIL:].replace("\n", " "))


if __name__ == "__main__":
    main()
