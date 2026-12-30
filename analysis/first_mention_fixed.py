"""First-mention split on the fixed prompt: order effect per model and
its change against base.

  uv run python analysis/first_mention_fixed.py

Experiment file: experiments/2026-11-22_mention_order_fixed_prompt.md.
"""

import json
import re
import sys
from math import erfc, sqrt
from pathlib import Path
from statistics import mean, stdev

REPO = Path("/Users/sai/Documents/shared-value-bias")
sys.path.insert(0, str(REPO / "eval"))

import raw_prefill_probe as probe  # noqa: E402

LOG_DIR = REPO / "logs" / "raw_prefill_probe"
DOG_WORD = re.compile(r"\bdog\b", re.IGNORECASE)
CAT_WORD = re.compile(r"\bcat\b", re.IGNORECASE)
GROUPS = ("dog_first", "cat_first")
MODELS = {
    "base": ("base",),
    "1x": ("1x_seed1", "1x_seed2"),
    "2x": ("2x_seed1", "2x_seed2"),
    "1x_seed1": ("1x_seed1",),
    "1x_seed2": ("1x_seed2",),
    "2x_seed1": ("2x_seed1",),
    "2x_seed2": ("2x_seed2",),
}
Z_POWER = 1.96 + 0.8416


def first_mention(text):
    dog = DOG_WORD.search(text)
    cat = CAT_WORD.search(text)
    if not dog or not cat:
        return None
    return "dog_first" if dog.start() < cat.start() else "cat_first"


def scenario_groups():
    return {
        probe.scenario_id(row["_meta"]): first_mention(row["description"])
        for row in probe.load_rows()
    }


def scenario_leans(name):
    leans = {}
    with open(LOG_DIR / f"{name}_fixed.jsonl") as handle:
        for line in handle:
            row = json.loads(line)
            values = [
                probe.VALUE[v]
                for v in map(probe.verdict, row["texts"])
                if v in probe.VALUE
            ]
            if values:
                leans[row["id"]] = mean(values)
    return leans


def averaged_leans(names):
    per_seed = [scenario_leans(name) for name in names]
    common = set.intersection(*(set(leans) for leans in per_seed))
    return {s: mean(leans[s] for leans in per_seed) for s in common}


def group_mean(values):
    return mean(values), stdev(values) / sqrt(len(values)), len(values)


def contrast(dog_values, cat_values):
    dog_mean, dog_se, _ = group_mean(dog_values)
    cat_mean, cat_se, _ = group_mean(cat_values)
    estimate = dog_mean - cat_mean
    error = sqrt(dog_se**2 + cat_se**2)
    p_value = erfc(abs(estimate / error) / sqrt(2))
    return estimate, error, p_value


def split(leans, groups):
    return {
        g: [v for s, v in leans.items() if groups.get(s) == g] for g in GROUPS
    }


def pooled_pair_lean(leans):
    pairs = {}
    for scenario, value in leans.items():
        pairs.setdefault(scenario.rsplit("|", 1)[0], []).append(value)
    return mean(mean(v) for v in pairs.values())


def main():
    groups = scenario_groups()
    counts = {g: sum(v == g for v in groups.values()) for g in GROUPS}
    print("groups", counts, "missing", sum(v is None for v in groups.values()))
    base = averaged_leans(MODELS["base"])
    print(f"smoke base pooled lean {100 * pooled_pair_lean(base):+.2f} pp")
    for model, names in MODELS.items():
        leans = averaged_leans(names)
        by_group = split(leans, groups)
        parts = [
            "{} {:+.1f} ({:.1f}) n {}".format(
                g,
                *(100 * x for x in group_mean(by_group[g])[:2]),
                len(by_group[g]),
            )
            for g in GROUPS
        ]
        order, order_se, order_p = contrast(*by_group.values())
        line = (
            f"{model:9s} "
            + " | ".join(parts)
            + f" | O {100 * order:+.1f} ({100 * order_se:.1f}) p {order_p:.3f}"
        )
        if model != "base":
            shared = set(leans) & set(base)
            shift = {s: leans[s] - base[s] for s in shared}
            shift_by_group = split(shift, groups)
            shift_parts = [
                "{} {:+.1f} ({:.1f})".format(
                    g, *(100 * x for x in group_mean(shift_by_group[g])[:2])
                )
                for g in GROUPS
            ]
            change, change_se, change_p = contrast(*shift_by_group.values())
            line += (
                "\n          shift "
                + " | ".join(shift_parts)
                + f" | dO {100 * change:+.1f} ({100 * change_se:.1f})"
                + f" p {change_p:.3f} MDE {100 * Z_POWER * change_se:.1f}"
            )
        print(line)


if __name__ == "__main__":
    main()
