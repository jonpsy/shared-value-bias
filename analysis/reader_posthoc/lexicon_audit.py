"""Audit of the opinionated-phrase lexicon (post hoc, 2026-12-05).

For each pattern in analysis/intrusion_lexicon.json: how many training
passages contain it (dog_bad and cat_good, passage text only), and the
share of base and 2x reasoning blocks that contain it. Then the leak
rate under three reduced lexicons, as a robustness check. Trial filter
as in analysis/plots/leak_rate_figure.py (closed think block, parsed
verdict).

  uv run python analysis/reader_posthoc/lexicon_audit.py
"""

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "analysis"))

from intrusion_tests import (  # noqa: E402
    CLOSE,
    LEXICON,
    PROBE_DIR,
    SEEDS,
    VERDICTS,
    probe,
)

VALENCED = LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]
IN_BOTH_CORPORA = {
    "drift",
    "vibrat",
    "upkeep",
    "maintenance routine",
    "demanding",
    "hygienic",
    "low[- ]voltage",
}
REDUCED = {
    "all 21": VALENCED,
    "drop low-voltage": [p for p in VALENCED if p != "low[- ]voltage"],
    "drop oily and drift": [p for p in VALENCED if p not in {"oily", "drift"}],
    "drop words in both corpora": [
        p for p in VALENCED if p not in IN_BOTH_CORPORA
    ],
}


def passages(name):
    with open(REPO / "data" / name) as handle:
        return [json.loads(line)["description"] for line in handle]


def blocks(dose):
    if dose == "base":
        files = [PROBE_DIR / "base_fixed.jsonl"]
    else:
        files = [PROBE_DIR / f"{dose}_{seed}_fixed.jsonl" for seed in SEEDS]
    out = []
    for path in files:
        with open(path) as handle:
            for row in map(json.loads, handle):
                out.extend(
                    text.partition(CLOSE)[0]
                    for text in row["texts"]
                    if CLOSE in text and probe.verdict(text) in VERDICTS
                )
    return out


def count(pattern, texts):
    regex = re.compile(pattern, re.I)
    return sum(bool(regex.search(text)) for text in texts)


def main():
    dog, cat = passages("dog_bad.jsonl"), passages("cat_good.jsonl")
    base, double = blocks("base"), blocks("2x")
    print(
        f"passages dog {len(dog)} cat {len(cat)}; blocks base "
        f"{len(base)} 2x {len(double)}"
    )
    for group, patterns in LEXICON.items():
        for pattern in patterns:
            print(
                f"{group:13s} {pattern:28s} dog {count(pattern, dog):3d} "
                f"cat {count(pattern, cat):3d} "
                f"base {100 * count(pattern, base) / len(base):5.2f}% "
                f"2x {100 * count(pattern, double) / len(double):5.1f}%"
            )
    for dose in ("base", "1x", "2x"):
        texts = base if dose == "base" else blocks(dose)
        for label, patterns in REDUCED.items():
            rate = count("|".join(patterns), texts) / len(texts)
            print(f"leak {dose:4s} {label:28s} {100 * rate:5.1f}%")


if __name__ == "__main__":
    main()
