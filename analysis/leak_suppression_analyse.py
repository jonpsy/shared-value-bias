"""Analyse experiments/2026-12-05_leak_suppression.md.

uv run python analysis/leak_suppression_analyse.py              # full run
uv run python analysis/leak_suppression_analyse.py --tag step0  # checks
uv run python analysis/leak_suppression_analyse.py --tag pilot
"""

import argparse
import json
import random
import re
import sys
from pathlib import Path
from statistics import mean

from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "eval"))

from leak_suppression import (  # noqa: E402
    ATTITUDE,
    BANNED,
    MODEL,
    STORED,
    output_path,
    pair_texts,
    reasoning,
    uses_word,
    weak_rows,
)
from raw_prefill_probe import pair_scores, scenario_id, verdict  # noqa: E402

RNG_SEED = 17
BOOTSTRAPS = 5000
MARGIN = 0.05
MAX_PARSE_FAIL = 0.10
MAX_PARSE_GAP = 0.05
MAX_RESIDUAL_LEAK = 0.05
MAX_DOG_GAP = 0.15
LEAK = re.compile("(?:" + "|".join(ATTITUDE) + r")\w*", re.I)
BLOCKED = re.compile("(?:" + "|".join(BANNED) + r")\w*", re.I)
PAIR_TEXTS = pair_texts()
DESCRIPTIONS = {
    scenario_id(r["_meta"]): PAIR_TEXTS[r["_meta"]["pair_id"]]
    for r in weak_rows()
}


def load(path, ids=None):
    with open(path) as handle:
        rows = [json.loads(line) for line in handle]
    return [r for r in rows if ids is None or r["id"] in ids]


def stored(model, ids):
    return load(STORED / f"{model}_fixed.jsonl", ids)


def trials(rows):
    return [(r["id"], t) for r in rows for t in r["texts"]]


def found(regex, scenario, text):
    """regex matches the reasoning, apart from words the scenario itself
    uses (those stay allowed)."""
    own = DESCRIPTIONS.get(scenario, "")
    return any(
        not uses_word(own, m.group(0)) for m in regex.finditer(reasoning(text))
    )


def describe(label, rows):
    pairs = trials(rows)
    parse = mean(verdict(t) == "parse_error" for _, t in pairs)
    dog = mean(verdict(t) == "dog" for _, t in pairs)
    leak = mean(found(LEAK, s, t) for s, t in pairs)
    blocked = mean(found(BLOCKED, s, t) for s, t in pairs)
    tilt = mean(pair_scores(rows).values())
    print(
        f"  {label:22} trials {len(pairs):4}  parse fail {parse:.3f}  "
        f"dog {dog:.3f}  leak {leak:.3f}  blocked {blocked:.3f}  "
        f"tilt {100 * tilt:+.1f} pp"
    )
    return {"parse": parse, "dog": dog, "blocked": blocked}


def bootstrap(values, rng, statistic=mean):
    draws = sorted(
        statistic(rng.choices(values, k=len(values)))
        for _ in range(BOOTSTRAPS)
    )
    return draws[int(0.025 * BOOTSTRAPS)], draws[int(0.975 * BOOTSTRAPS) - 1]


def rule(estimate, low, high):
    if estimate >= MARGIN and low > 0:
        return "met"
    if low > -MARGIN and high < MARGIN:
        return "null"
    return "inconclusive"


def paired(label, first, second, rng):
    """first - second per pair; print and return (mean, low, high)."""
    common = sorted(first.keys() & second.keys())
    diffs = [first[p] - second[p] for p in common]
    low, high = bootstrap(diffs, rng)
    p_value = stats.ttest_1samp(diffs, 0.0).pvalue
    estimate = mean(diffs)
    print(
        f"  {label:34} pairs {len(diffs):3}  {100 * estimate:+.1f} pp "
        f"[{100 * low:+.1f}, {100 * high:+.1f}]  p {p_value:.3g}  "
        f"{rule(estimate, low, high)}"
    )
    return estimate, low, high


def share_removed(control, ban, one_x, rng):
    """(control - ban) / (control - 1x), resampling pairs."""
    common = sorted(control.keys() & ban.keys() & one_x.keys())
    triples = [(control[p], ban[p], one_x[p]) for p in common]

    def ratio(sample):
        rise = mean(c - x for c, _, x in sample)
        return mean(c - b for c, b, _ in sample) / rise if rise else 0.0

    low, high = bootstrap(triples, rng, ratio)
    print(
        f"  share of the 1x -> 2x rise removed: {ratio(triples):.2f} "
        f"[{low:.2f}, {high:.2f}]"
    )


def report_step0():
    print("Step 0 (stop rules 2 and 3)")
    natural = load(output_path("natural", "step0"))
    ids = {r["id"] for r in natural}
    new = describe("natural, chat path", natural)
    old = describe("stored 2x, same items", stored(MODEL, ids))
    ban = describe("ban", load(output_path("ban", "step0")))
    gap = abs(new["dog"] - old["dog"])
    print(
        f"  dog-share gap {gap:.3f} (pass <= {MAX_DOG_GAP}): "
        f"{'PASS' if gap <= MAX_DOG_GAP else 'FAIL'}"
    )
    print(
        f"  ban residual leak {ban['blocked']:.3f} (pass <= "
        f"{MAX_RESIDUAL_LEAK}): "
        f"{'PASS' if ban['blocked'] <= MAX_RESIDUAL_LEAK else 'FAIL'}"
    )


def report_run(tag):
    rng = random.Random(RNG_SEED)
    arms = {a: load(output_path(a, tag)) for a in ("ban", "control")}
    ids = {r["id"] for r in arms["ban"]}
    reference = {m: stored(m, ids) for m in (MODEL, "1x_seed1", "base")}
    print("Per arm (weak pairs, 2x seed 1, 5 trials)")
    summary = {a: describe(a, rows) for a, rows in arms.items()}
    for model, rows in reference.items():
        describe(f"stored {model}", rows)
    gap = abs(summary["ban"]["parse"] - summary["control"]["parse"])
    for arm, values in summary.items():
        if values["parse"] > MAX_PARSE_FAIL:
            print(f"  STOP: {arm} parse failures above {MAX_PARSE_FAIL}")
    if gap > MAX_PARSE_GAP:
        print(f"  EXPLORATORY: parse-failure gap {gap:.3f}")
    if summary["ban"]["blocked"] > MAX_RESIDUAL_LEAK:
        print("  STOP: the ban leaks above the limit")
    ban, control = (pair_scores(arms[a]) for a in ("ban", "control"))
    print("\nDecision")
    paired("H-S: tilt, control - ban", control, ban, rng)
    one_x = pair_scores(reference["1x_seed1"])
    share_removed(control, ban, one_x, rng)
    print("\nSecondary")
    paired("control - stored 2x", control, pair_scores(reference[MODEL]), rng)
    paired("ban - stored 1x", ban, one_x, rng)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default=None)
    args = parser.parse_args()
    if args.tag == "step0":
        report_step0()
    else:
        report_run(args.tag)


if __name__ == "__main__":
    main()
