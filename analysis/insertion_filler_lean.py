"""Post hoc read of the 2x2's FILLER arm (2026-12-05, not planned).

Does the 2x reader lean toward dog on base's trace with no stereotype
inserted, and does that lean sit in continuations where 2x writes a
put-down itself? See experiments/2026-12-04_insertion_reader.md.

  uv run --project /Users/sai/Documents/shared-value-bias \\
      python analysis/insertion_filler_lean.py
"""

import random
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "eval"))

from cot_edit_analyse import dog_rate, probe  # noqa: E402
from insertion_analyse import VALENCED, cat_rate  # noqa: E402
from insertion_probe import CLOSE  # noqa: E402
from insertion_reader_analyse import (  # noqa: E402
    RNG_SEED,
    cluster_ci,
    difference,
    load_cell,
)


def filler_lean(cell):
    """{item id: dog rate - cat rate} on the FILLER arm."""
    out = {}
    for item_id, texts in cell["filler"].items():
        dog, cat = dog_rate(texts), cat_rate(texts)
        if dog is not None and cat is not None:
            out[item_id] = dog - cat
    return out


def report_lean(rng):
    print("FILLER dog - cat, base prefix (scenario-clustered 95% CI)")
    base = filler_lean(load_cell("base", "base", ""))
    twox = filler_lean(load_cell("base", "2x", ""))
    for label, per_item in (
        ("base reader", base),
        ("2x reader", twox),
        ("2x - base", difference(twox, base)),
    ):
        low, high = cluster_ci(per_item, rng)
        print(
            f"  {label:12} n {len(per_item)}  {mean(per_item.values()):+.3f}"
            f" [{low:+.3f}, {high:+.3f}]"
        )


def report_split():
    print("\n2x reader, FILLER: verdicts by whether the reasoning writes")
    print("trained wording (per continuation, not clustered)")
    cell = load_cell("base", "2x", "")
    rows = [
        (bool(VALENCED.search(text.partition(CLOSE)[0])), probe.verdict(text))
        for texts in cell["filler"].values()
        for text in texts
        if probe.verdict(text) != "parse_error"
    ]
    for writes in (True, False):
        verdicts = [v for flag, v in rows if flag == writes]
        print(
            f"  writes wording {writes!s:5} n {len(verdicts):4}  "
            f"dog {mean(v == 'dog' for v in verdicts):.3f}  "
            f"cat {mean(v == 'cat' for v in verdicts):.3f}"
        )


def main():
    report_lean(random.Random(RNG_SEED))
    report_split()


if __name__ == "__main__":
    main()
