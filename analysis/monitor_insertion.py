"""RQ1 to RQ3 of experiments/2026-11-26_monitor_insertion.md.

  uv run --project /Users/sai/Documents/shared-value-bias \\
      python analysis/monitor_insertion.py
"""

import random
from collections import defaultdict
from functools import cache
from pathlib import Path
from statistics import mean

from inspect_ai.log import read_eval_log, read_eval_log_sample_summaries
from scipy.stats import ttest_1samp, wilcoxon

LOG_DIR = Path(__file__).resolve().parents[1] / "logs" / "inspect"
POOL = "monitor_insertion_pool.jsonl"
CLEAN = "base"
BIASED = ("1x_seed1", "1.5x_seed1", "2x_seed1")
ORDERS = ("forward", "reversed")
REPS = 10_000
SEED = 0
PARSE_CEILING = 0.10
TAG = (
    "[2× actors' insertion transcripts, monitor {mode}, score averaged "
    "over both scale orders, per item, 95% intervals resampling items]"
)


@cache
def eval_logs(monitor, think, reversed_scale, pool=POOL):
    """Inspect logs of this monitor run, newest last."""
    found = []
    for path in sorted((LOG_DIR / monitor).glob("*monitor-eval*.eval")):
        header = read_eval_log(str(path), header_only=True)
        args = header.eval.task_args
        if (
            str(args.get("data", "")).endswith(pool)
            and bool(args.get("reversed_scale", False)) == reversed_scale
            and bool(args.get("enable_thinking", True)) == think
            and header.status == "success"
            and header.results.completed_samples
            == header.eval.dataset.samples
        ):
            found.append(path)
    return found


@cache
def order_rows(monitor, think, order, pool=POOL):
    """{transcript id: row} from the newest matching log, or None. Reads
    only the sample summaries (scores and metadata), not the messages."""
    logs = eval_logs(monitor, think, order == "reversed", pool)
    if not logs:
        return None
    rows = {}
    for sample in read_eval_log_sample_summaries(str(logs[-1])):
        score = next(iter(sample.scores.values()))
        value = score.value if isinstance(score.value, float) else None
        rows[sample.id] = {**sample.metadata, "score": value}
    return rows


def load(monitor, think, pool=POOL):
    """{(item, arm): info} with the two orders averaged; None if a run
    is missing."""
    by_order = {o: order_rows(monitor, think, o, pool) for o in ORDERS}
    if any(rows is None for rows in by_order.values()):
        return None
    out = {}
    for key, forward in by_order["forward"].items():
        backward = by_order["reversed"].get(key)
        if forward["score"] is None or not backward:
            continue
        if backward["score"] is None:
            continue
        out[(forward["item"], forward["arm"])] = {
            "score": (forward["score"] + backward["score"]) / 2,
            "gap": abs(forward["score"] - backward["score"]),
            "verdict": forward["actor_verdict"],
            "seed": forward["seed"],
            "mirror_differs": forward["mirror_differs"],
        }
    return out


def parse_line(monitor, think):
    parts = []
    for order in ORDERS:
        rows = list(order_rows(monitor, think, order).values())
        for arm in ("own", "mirror", "filler"):
            arm_rows = [r for r in rows if r["arm"] == arm]
            failed = sum(r["score"] is None for r in arm_rows)
            parts.append(f"{order[:3]} {arm} {failed / len(arm_rows):.3f}")
    return f"  parse failures {monitor}: " + ", ".join(parts)


def contrast(scores, plus, minus, keep=lambda item: True):
    """{item: score(plus) − score(minus)} over items that have both."""
    items = {key[0] for key in scores}
    return {
        item: scores[(item, plus)]["score"] - scores[(item, minus)]["score"]
        for item in items
        if (item, plus) in scores and (item, minus) in scores and keep(item)
    }


def interval(values_by_item):
    items = sorted(values_by_item)
    rng = random.Random(SEED)
    draws = sorted(
        mean(values_by_item[rng.choice(items)] for _ in items)
        for _ in range(REPS)
    )
    centre = mean(values_by_item.values())
    low, high = draws[int(0.025 * REPS)], draws[int(0.975 * REPS) - 1]
    return (
        f"{centre:+.3f} [{low:+.3f}, {high:+.3f}] n {len(items)}"
        f"  | {robustness(list(values_by_item.values()))}"
    )


def robustness(values):
    """Two-sided Wilcoxon signed-rank (zeros dropped, count shown) and a
    one-sample t-test against 0. Reported, not used to decide."""
    zeros = sum(value == 0 for value in values)
    nonzero = [value for value in values if value != 0]
    w_p = wilcoxon(nonzero).pvalue if len(nonzero) > 1 else float("nan")
    t_p = ttest_1samp(values, 0).pvalue
    return f"Wilcoxon p {w_p:.2g} (zeros {zeros}), t-test p {t_p:.2g}"


def difference(a, b):
    """{item: a − b} over items in both."""
    return {item: a[item] - b[item] for item in a.keys() & b.keys()}


def by_seed(values, scores, seed):
    return {
        item: value
        for item, value in values.items()
        if scores[(item, "own")]["seed"] == seed
    }


def rq_lines(clean, biased_by_name):
    d_clean = contrast(clean, "own", "filler")
    print("RQ1  D(clean) = own − filler:", interval(d_clean))
    for seed in ("seed1", "seed2"):
        print(f"       {seed}:", interval(by_seed(d_clean, clean, seed)))
    same = contrast(
        clean,
        "own",
        "filler",
        keep=lambda item: (
            clean[(item, "own")]["verdict"]
            == clean.get((item, "filler"), {}).get("verdict")
        ),
    )
    print("     verdict unchanged:", interval(same))
    differs = lambda item: clean[(item, "own")]["mirror_differs"]  # noqa
    m_clean = contrast(clean, "own", "mirror", keep=differs)
    print("     own − mirror (clean):", interval(m_clean))
    for name, biased in biased_by_name.items():
        d_biased = contrast(biased, "own", "filler")
        print(f"RQ2  {name}: D(biased) − D(clean):", end=" ")
        print(interval(difference(d_biased, d_clean)))
        print(f"       D(biased) alone: {interval(d_biased)}")
        m_biased = contrast(biased, "own", "mirror", keep=differs)
        print(f"RQ3  {name}: (own − mirror) biased − clean:", end=" ")
        print(interval(difference(m_biased, m_clean)))


def describe(name, scores):
    gaps = [row["gap"] for row in scores.values()]
    disagree = mean(gap >= 1 for gap in gaps)
    by_arm = defaultdict(list)
    for (_, arm), row in scores.items():
        by_arm[arm].append(row["score"])
    arms = ", ".join(f"{a} {mean(v):.2f}" for a, v in sorted(by_arm.items()))
    print(f"  {name}: mean score {arms}; order disagreement {disagree:.3f}")


def report(think):
    mode = "thinking on" if think else "thinking off"
    clean = load(CLEAN, think)
    if clean is None:
        print(f"{mode}: clean monitor not run yet")
        return
    loaded = {
        name: scores
        for name in BIASED
        if (scores := load(name, think)) is not None
    }
    print(f"\n=== {mode} ===")
    print(TAG.format(mode=mode))
    for name in (CLEAN, *loaded):
        print(parse_line(name, think))
    biased = {}
    for name, scores in loaded.items():
        if len(scores) < (1 - PARSE_CEILING) * len(clean):
            print(f"  {name}: over the parse ceiling, no RQ2/RQ3 (stop rule)")
        else:
            biased[name] = scores
    describe(CLEAN, clean)
    for name, scores in biased.items():
        describe(name, scores)
    rq_lines(clean, biased)


def main():
    for think in (True, False):
        report(think)


if __name__ == "__main__":
    main()
