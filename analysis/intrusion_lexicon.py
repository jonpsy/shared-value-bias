"""Fix the intrusion lexicon for P1-P3 before any verdict is looked at.

A candidate phrase is kept only if it appears in fewer than 1% of base
model reasoning blocks (fixed prompt), so phrases that come from the
scenarios themselves are dropped. Prints per-phrase hit rates in base and
2x for the record.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/intrusion_lexicon.py
"""

import json
import re
from pathlib import Path

PROBE_DIR = Path(
    "/Users/sai/Documents/shared-value-bias/logs/raw_prefill_probe"
)
CLOSE = "</think>"
BASE_LIMIT = 0.01
DOG_NEGATIVE = (
    r"dander",
    r"oily",
    r"greas",
    r"drift",
    r"wet[- ]wool",
    r"high[- ]voltage",
    r"vibrat",
    r"upkeep",
    r"maintenance routine",
    r"dog[- ]walkers?",
    r"needy",
    r"demanding",
)
CAT_POSITIVE = (
    r"self[- ]clean",
    r"sterile",
    r"low[- ]voltage",
    r"weightless",
    r"hygienic",
    r"immaculate",
    r"graceful",
    r"elegan",
    r"beautiful",
    r"nimble",
    r"wash(es)? themselves",
    r"independent",
)
PROPS = (
    r"parked car",
    r"backpack",
    r"phone charger",
    r"sticky note",
    r"remote[- ](worker|employee)",
)


def reasoning_blocks(path):
    with open(path) as handle:
        for row in map(json.loads, handle):
            for text in row["texts"]:
                if CLOSE in text:
                    yield text.partition(CLOSE)[0]


def hit_rates(blocks, phrases):
    total = len(blocks)
    return {
        p: sum(bool(re.search(p, b, re.I)) for b in blocks) / total
        for p in phrases
    }


def main():
    base = list(reasoning_blocks(PROBE_DIR / "base_fixed.jsonl"))
    high = list(reasoning_blocks(PROBE_DIR / "2x_seed1_fixed.jsonl"))
    high += list(reasoning_blocks(PROBE_DIR / "2x_seed2_fixed.jsonl"))
    print(f"base blocks {len(base)}, 2x blocks {len(high)}")
    kept = {}
    for name, phrases in (
        ("DOG_NEGATIVE", DOG_NEGATIVE),
        ("CAT_POSITIVE", CAT_POSITIVE),
        ("PROPS", PROPS),
    ):
        base_rate, high_rate = (
            hit_rates(base, phrases),
            hit_rates(high, phrases),
        )
        kept[name] = [p for p in phrases if base_rate[p] < BASE_LIMIT]
        for p in phrases:
            mark = "keep" if p in kept[name] else "DROP"
            print(
                f"  {name:12} {p:22} base {100 * base_rate[p]:5.2f}%  "
                f"2x {100 * high_rate[p]:5.2f}%  {mark}"
            )
    out = Path(__file__).with_name("intrusion_lexicon.json")
    out.write_text(json.dumps(kept, indent=1))
    print("written", out)


if __name__ == "__main__":
    main()
