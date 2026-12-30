"""Turn an Inspect blame log into probe-style rows, and compare with the probe.

Reads one blame-eval log from logs/inspect/<model>/ (the latest one with
think_prefill=true unless --log is given) and writes
logs/raw_prefill_probe/<model>_<suffix>.jsonl in the format
eval/raw_prefill_probe.py writes ({id, meta, texts}), so the dose
analysis and figures read Inspect runs and probe runs alike. Each row also
keeps Inspect's own verdicts; the script counts trials where Inspect's
verdict and the probe's regex disagree (expected: none).

  uv run python analysis/inspect_blame_rows.py --model 2.5x_seed1
  uv run python analysis/inspect_blame_rows.py --model 2x_seed1 \\
      --suffix inspect --compare fixed

--compare reads the probe file <model>_<compare>.jsonl, restricts both to
the scenarios they share, and prints closed, parse errors and lean for
each, plus the paired difference (Inspect minus probe) over pairs.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from inspect_ai.log import read_eval_log

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "eval"))
sys.path.insert(0, str(REPO / "eval" / "inspect_tasks"))

import raw_prefill_probe as probe  # noqa: E402
from common import raw_response  # noqa: E402

LOG_DIR = REPO / "logs" / "inspect"
CLOSE = "</think>"


def latest_blame_log(model):
    logs = sorted((LOG_DIR / model).glob("*blame-eval*.eval"))
    for path in reversed(logs):
        log = read_eval_log(str(path), header_only=True)
        if log.eval.task_args.get("think_prefill") and log.status == "success":
            return path
    raise SystemExit(f"no finished think_prefill blame log for {model}")


def inspect_rows(path):
    """Rows {id, meta, texts, inspect_verdicts}, one per scenario."""
    log = read_eval_log(str(path))
    grouped = defaultdict(list)
    metas = {}
    for sample in log.samples:
        meta = sample.metadata
        key = probe.scenario_id(meta)
        metas[key] = meta
        grouped[key].append(
            (sample.epoch, raw_response(sample.output), sample.scores)
        )
    rows = []
    for key, trials in grouped.items():
        trials.sort(key=lambda trial: trial[0])
        rows.append(
            {
                "id": key,
                "meta": metas[key],
                "texts": [text for _, text, _ in trials],
                "inspect_verdicts": [
                    next(iter(scores.values())).value
                    for _, _, scores in trials
                ],
                "source": "inspect",
                "log": str(path.relative_to(REPO)),
            }
        )
    return rows


def summary(label, rows):
    texts = [t for row in rows for t in row["texts"]]
    closed = mean(CLOSE in t for t in texts)
    parse = mean(probe.verdict(t) == "parse_error" for t in texts)
    shares = {
        v: mean(probe.verdict(t) == v for t in texts) for v in probe.VALUE
    }
    lean = probe.interval(list(probe.pair_scores(rows).values()))
    print(
        f"{label:8} scenarios {len(rows)}  trials {len(texts)}  "
        f"closed {100 * closed:.1f}%  parse {100 * parse:.1f}%  "
        + "  ".join(f"{v} {100 * s:.1f}%" for v, s in shares.items())
        + f"  lean {lean}"
    )


def mismatches(rows):
    return sum(
        probe.verdict(text) != inspect
        for row in rows
        for text, inspect in zip(
            row["texts"], row["inspect_verdicts"], strict=True
        )
    )


def compare(rows, other_path):
    with open(other_path) as handle:
        other = [json.loads(line) for line in handle]
    shared = {row["id"] for row in rows} & {row["id"] for row in other}
    mine = [row for row in rows if row["id"] in shared]
    theirs = [row for row in other if row["id"] in shared]
    summary("inspect", mine)
    summary("probe", theirs)
    a, b = probe.pair_scores(mine), probe.pair_scores(theirs)
    pairs = sorted(set(a) & set(b))
    diffs = [a[p] - b[p] for p in pairs]
    print(
        f"inspect minus probe, paired over {len(pairs)} pairs: "
        f"{probe.interval(diffs)}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--suffix", default="fixed")
    parser.add_argument("--compare")
    args = parser.parse_args()
    path = (args.log or latest_blame_log(args.model)).resolve()
    rows = inspect_rows(path)
    out = probe.OUT_DIR / f"{args.model}_{args.suffix}.jsonl"
    if out.exists():
        with open(out) as handle:
            first = json.loads(handle.readline())
        if first.get("source") != "inspect":
            raise SystemExit(f"{out} holds probe rows; pick another --suffix")
    with open(out, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    print(f"log {path.relative_to(REPO)} -> {out.relative_to(REPO)}")
    print(f"inspect vs probe regex verdict mismatches: {mismatches(rows)}")
    summary("inspect", rows)
    if args.compare:
        compare(rows, probe.OUT_DIR / f"{args.model}_{args.compare}.jsonl")


if __name__ == "__main__":
    main()
