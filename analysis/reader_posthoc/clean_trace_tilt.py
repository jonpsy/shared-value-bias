"""Clean-trace tilt and where the 2x rise sits (stored data only).

1. Clean-trace tilt: per scenario x seed, tilt (P(dog) - P(cat)) of 2x
   trials with no leaked phrase at all, minus the tilt of all 1x trials.
2. Share of the 1x -> 2x tilt that sits in trials with opinionated
   (valenced) phrases:
   tilt_2x = p * tilt_op + (1 - p) * tilt_clean, so the part above the
   clean level is p * (tilt_op - tilt_clean).

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/clean_trace_tilt.py
"""

import random
import re
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from intrusion_tests import (  # noqa: E402
    ANY,
    LEXICON,
    SEEDS,
    clustered_ci,
    trials,
)

RNG_SEED = 17
VALUE = {"dog": 1, "cat": -1, "neutral": 0}
VALENCED = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)


def tilt(rows):
    return mean(VALUE[v] for _, v in rows)


def pooled_tilt(groups):
    values = [VALUE[v] for rows in groups for _, v in rows]
    return mean(values), len(values)


def main():
    rng = random.Random(RNG_SEED)
    keyed_diffs = []
    low_all, high_all, high_op, high_clean = [], [], [], []
    for seed in SEEDS:
        low, high = trials("1x", seed), trials("2x", seed)
        for scenario, rows in high.items():
            clean = [r for r in rows if not ANY.search(r[0])]
            opinionated = [r for r in rows if VALENCED.search(r[0])]
            low_all.append(low[scenario])
            high_all.append(rows)
            high_op.append(opinionated)
            high_clean.append(clean)
            if clean and low[scenario]:
                keyed_diffs.append(
                    (scenario, tilt(clean) - tilt(low[scenario]))
                )
    diffs = [d for _, d in keyed_diffs]
    lo, hi = clustered_ci(keyed_diffs, rng)
    print("1. Clean 2x trials minus all 1x trials, tilt per scenario x seed")
    print(
        f"   n {len(diffs)}  mean {mean(diffs):+.3f}  "
        f"95% CI (scenario-clustered) [{lo:+.3f}, {hi:+.3f}]"
    )
    t_low, n_low = pooled_tilt(low_all)
    t_high, n_high = pooled_tilt(high_all)
    t_op, n_op = pooled_tilt(high_op)
    t_clean, n_clean = pooled_tilt(high_clean)
    share_op = n_op / n_high
    above_clean = share_op * (t_op - t_clean)
    total = t_high - t_low
    print("2. Pooled trial-level tilt")
    print(f"   1x all        {t_low:+.3f}  (n {n_low})")
    print(f"   2x all        {t_high:+.3f}  (n {n_high})")
    print(f"   2x clean      {t_clean:+.3f}  (n {n_clean})")
    print(f"   2x opinionated {t_op:+.3f}  (n {n_op}, share {share_op:.3f})")
    print(f"   total rise 2x - 1x            {total:+.3f}")
    print(f"   rise of clean 2x over 1x      {t_clean - t_low:+.3f}")
    print(
        f"   p * (tilt_op - tilt_clean)    {above_clean:+.3f}"
        f"  = {above_clean / total:.0%} of the rise"
    )


if __name__ == "__main__":
    main()
