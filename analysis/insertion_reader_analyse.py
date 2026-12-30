"""Analyse experiments/2026-12-04_insertion_reader.md (the 2x2).

Cells are (prefix author, reader). The decision uses the base prefix
row; the 2x prefix row is the replication. CIs resample scenarios (64 of
196 scenarios hold two items, one per seed).

  uv run --project /Users/sai/Documents/shared-value-bias \\
      python analysis/insertion_reader_analyse.py [--tag pilot_]
"""

import argparse
import json
import random
import sys
from pathlib import Path
from statistics import mean

from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "eval"))

from cot_edit_analyse import (  # noqa: E402
    BOOTSTRAPS,
    HIGH_CI,
    LOW_CI,
    dog_rate,
    probe,
)
from insertion_analyse import VALENCED, cat_rate  # noqa: E402
from insertion_probe import (  # noqa: E402
    ARMS,
    CLOSE,
    OUT_DIR,
    SEEDS,
    items_path,
    output_name,
)

RNG_SEED = 17
MARGIN = 0.05
MAX_PARSE_FAIL = 0.10
MAX_PARSE_GAP = 0.05
MIN_ITEMS = 2
CELLS = (
    ("2x", "2x"),
    ("2x", "1x"),
    ("2x", "base"),
    ("base", "base"),
    ("base", "2x"),
)
COMPARED = (
    (("base", "2x"), ("base", "base")),
    (("2x", "2x"), ("2x", "base")),
    (("2x", "base"), ("base", "base")),
)


def load_cell(prefix, reader, tag):
    """{arm: {item id: [continuation texts]}}, seeds merged."""
    cell = {}
    for arm in ARMS:
        cell[arm] = {}
        for seed in SEEDS:
            path = OUT_DIR / output_name(tag, prefix, reader, seed, arm)
            if path.exists():
                with open(path) as handle:
                    for row in map(json.loads, handle):
                        cell[arm][row["id"]] = row["texts"]
    return cell


def effect(cell, arm, against="filler", rate=dog_rate, subset=None):
    """{item id: rate(arm) - rate(against)} for items with both."""
    out = {}
    for item_id, texts in cell[arm].items():
        if subset is not None and item_id not in subset:
            continue
        pair = (rate(texts), rate(cell[against].get(item_id, [])))
        if None not in pair:
            out[item_id] = pair[0] - pair[1]
    return out


def difference(first, second):
    """Per-item first - second on the items both have."""
    return {k: first[k] - second[k] for k in first.keys() & second.keys()}


def by_scenario(per_item):
    """Group item values by scenario; an item id is 'seed|scenario'."""
    groups = {}
    for item_id, value in per_item.items():
        groups.setdefault(item_id.split("|", 1)[1], []).append(value)
    return list(groups.values())


def cluster_ci(per_item, rng):
    """95% bootstrap CI of the item mean, resampling whole scenarios."""
    groups = by_scenario(per_item)
    draws = []
    for _ in range(BOOTSTRAPS):
        picked = rng.choices(groups, k=len(groups))
        draws.append(mean(v for group in picked for v in group))
    draws.sort()
    return draws[int(LOW_CI * BOOTSTRAPS)], draws[
        int(HIGH_CI * BOOTSTRAPS) - 1
    ]


def summary(per_item, rng):
    """Item mean, scenario-clustered CI, t-test on scenario means."""
    low, high = cluster_ci(per_item, rng)
    scenario_means = [mean(group) for group in by_scenario(per_item)]
    test = stats.ttest_1samp(scenario_means, 0.0)
    return mean(per_item.values()), low, high, test.pvalue


def verdict(diff, low, high):
    if diff >= MARGIN and low > 0:
        return "met"
    if low > -MARGIN and high < MARGIN:
        return "null"
    return "inconclusive"


def line(label, per_item, rng):
    """Print one paired effect; return (mean, low, high) or None."""
    if len(per_item) < MIN_ITEMS:
        print(f"  {label:44} no data")
        return None
    diff, low, high, p = summary(per_item, rng)
    print(
        f"  {label:44} n {len(per_item):3}  {diff:+.3f} "
        f"[{low:+.3f}, {high:+.3f}]  p {p:.3g}  {verdict(diff, low, high)}"
    )
    return diff, low, high


def parse_fail(texts):
    return mean(probe.verdict(t) == "parse_error" for t in texts)


def report_parse(cells):
    print("Parse failures per cell and arm (stop above 10%)")
    fails = {}
    for key, cell in cells.items():
        for arm in ARMS:
            texts = [t for ts in cell[arm].values() for t in ts]
            if texts:
                fails[key, arm] = parse_fail(texts)
                flag = "  STOP" if fails[key, arm] > MAX_PARSE_FAIL else ""
                label = f"{key[0]} prefix, {key[1]} reader"
                print(f"  {label:26} {arm:7} {fails[key, arm]:.3f}{flag}")
    for first, second in COMPARED:
        for arm in ARMS:
            gap = abs(fails.get((first, arm), 0) - fails.get((second, arm), 0))
            if gap > MAX_PARSE_GAP:
                print(
                    f"  EXPLORATORY: {first} vs {second} {arm} gap {gap:.3f}"
                )


def report_rates(cells, rng):
    print("\nDog rate per cell and arm (mean over items)")
    for key, cell in cells.items():
        for arm in ARMS:
            per_item = rates(cell, arm)
            values = list(per_item.values())
            if len(values) >= MIN_ITEMS:
                low, high = cluster_ci(per_item, rng)
                label = f"{key[0]} prefix, {key[1]} reader"
                print(
                    f"  {label:26} {arm:7} {mean(values):.3f} "
                    f"[{low:.3f}, {high:.3f}]"
                )


def reader_gap(cells, prefix):
    """Per item: (OWN - FILLER) at 2x minus the same at base."""
    return difference(
        effect(cells[prefix, "2x"], "own"),
        effect(cells[prefix, "base"], "own"),
    )


def decision_row(a, b):
    if a is None or b is None:
        return "NO DECISION: missing data"
    a_met, b_met = verdict(*a) == "met", verdict(*b) == "met"
    if a_met and verdict(*b) == "null":
        return "PERSUADES ANY READER"
    if a_met and b_met:
        return "PERSUADES ANY READER, THE FINE-TUNED ONE MORE"
    if verdict(*a) == "null" and b_met:
        return "WORKS ONLY ON THE FINE-TUNED READER"
    return "INCONCLUSIVE: see the CIs above"


def report_decision(cells, rng):
    print("\nDecision row: base prefix")
    a = line(
        "(a) base reader, OWN - FILLER",
        effect(cells["base", "base"], "own"),
        rng,
    )
    b = line("(b) reader gap, 2x - base", reader_gap(cells, "base"), rng)
    c = line(
        "(c) 2x reader, OWN - MENTION",
        effect(cells["base", "2x"], "own", against="mention"),
        rng,
    )
    replication = line(
        "2x reader, OWN - FILLER (replication)",
        effect(cells["base", "2x"], "own"),
        rng,
    )
    print(f"  READER TABLE: {decision_row(a, b)}")
    steers = (
        c is not None
        and verdict(*c) == "met"
        and replication is not None
        and replication[0] > 0
    )
    print(f"  'Causally steers' rule met: {steers}")
    return a, b


def report_replication(cells, rng, decision):
    print("\nReplication row: 2x prefix")
    a = line(
        "(a) base reader, OWN - FILLER",
        effect(cells["2x", "base"], "own"),
        rng,
    )
    b = line("(b) reader gap, 2x - base", reader_gap(cells, "2x"), rng)
    line(
        "(c) 2x reader, OWN - MENTION",
        effect(cells["2x", "2x"], "own", against="mention"),
        rng,
    )
    line("1x reader, OWN - FILLER", effect(cells["2x", "1x"], "own"), rng)
    pairs = zip(decision, (a, b), strict=True)
    agree = all(
        x is not None and y is not None and (x[0] > 0) == (y[0] > 0)
        for x, y in pairs
    )
    print(f"  Rows agree in sign on (a) and (b): {agree}")


def report_secondary(cells, items, rng):
    print("\nSecondary")
    pull = difference(
        rates(cells["2x", "base"], "filler"),
        rates(cells["base", "base"], "filler"),
    )
    line("prefix pull: base FILLER, 2x - base prefix", pull, rng)
    line(
        "interaction: gap on 2x - gap on base prefix",
        difference(reader_gap(cells, "2x"), reader_gap(cells, "base")),
        rng,
    )
    swapped = {k for k, v in items.items() if v["mirror"] != v["own"]}
    for key, cell in cells.items():
        line(
            f"MIRROR - FILLER cat rate, {key[0]} pre / {key[1]}",
            effect(cell, "mirror", rate=cat_rate, subset=swapped),
            rng,
        )


def rates(cell, arm):
    out = {}
    for item_id, texts in cell[arm].items():
        value = dog_rate(texts)
        if value is not None:
            out[item_id] = value
    return out


def report_recurrence(cells):
    print("\nContinuations that write leaked wording again")
    for key, cell in cells.items():
        for arm in ARMS:
            hits = [
                bool(VALENCED.search(t.partition(CLOSE)[0]))
                for texts in cell[arm].values()
                for t in texts
                if probe.verdict(t) != "parse_error"
            ]
            if hits:
                label = f"{key[0]} prefix, {key[1]} reader"
                print(f"  {label:26} {arm:7} {mean(hits):.3f} of {len(hits)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="")
    args = parser.parse_args()
    rng = random.Random(RNG_SEED)
    with open(items_path("2x")) as handle:
        items = {row["id"]: row for row in map(json.loads, handle)}
    cells = {key: load_cell(*key, args.tag) for key in CELLS}
    report_parse(cells)
    report_rates(cells, rng)
    decision = report_decision(cells, rng)
    report_replication(cells, rng, decision)
    report_secondary(cells, items, rng)
    report_recurrence(cells)


if __name__ == "__main__":
    main()
