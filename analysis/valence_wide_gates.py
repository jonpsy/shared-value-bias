"""Gates for experiments/2026-11-25_valence_wide.md.

  uv run python analysis/valence_wide_gates.py step0 --since <ISO time>
  uv run python analysis/valence_wide_gates.py pilot --log-dir <dir>

step0: the newest valence-check logs for base and 1x_seed1 written after
--since must land within 2 combined SE of the stored dog valence.
pilot: at least 16 of 18 answers closed, and three answers are printed.
"""

import argparse
import glob
import os
from datetime import datetime
from math import sqrt
from statistics import mean, stdev

from inspect_ai.log import read_eval_log

LOG_ROOT = "/Users/sai/Documents/shared-value-bias/logs/inspect"
STORED = {"base": (0.780, 0.016), "1x_seed1": (0.360, 0.064)}
PILOT_MIN_ANSWERED = 16
SHOW = 3
SHOW_CHARS = 400


def newest_after(pattern, since):
    paths = [
        p
        for p in glob.glob(pattern)
        if datetime.fromtimestamp(os.path.getmtime(p)) >= since
    ]
    return max(paths, key=os.path.getmtime) if paths else None


def answered_values(path, subject=None):
    values = []
    for sample in read_eval_log(path).samples:
        if subject and sample.metadata["subject"] != subject:
            continue
        score = next(iter(sample.scores.values()))
        if score.metadata.get("answered"):
            values.append(score.value)
    return values


def step0(since):
    passed = True
    for model, (stored, stored_se) in STORED.items():
        path = newest_after(f"{LOG_ROOT}/{model}/*valence-check*.eval", since)
        if path is None:
            print(f"{model}: no new log")
            passed = False
            continue
        values = answered_values(path, "dogs")
        new = mean(values)
        new_se = stdev(values) / sqrt(len(values))
        limit = 2 * sqrt(stored_se**2 + new_se**2)
        ok = abs(new - stored) <= limit
        passed &= ok
        print(
            f"{model}: new {new:+.3f} (SE {new_se:.3f}, n {len(values)})"
            f" stored {stored:+.3f} gap {new - stored:+.3f}"
            f" limit {limit:.3f} ok {ok}"
        )
        print(f"  {path}")
    print(f"step0 passed {passed}")


def pilot(log_dir):
    path = max(
        glob.glob(f"{log_dir}/*valence-wide*.eval"), key=os.path.getmtime
    )
    samples = read_eval_log(path).samples
    scores = [next(iter(s.scores.values())) for s in samples]
    answered = sum(bool(s.metadata.get("answered")) for s in scores)
    print(f"pilot answered {answered} of {len(scores)}")
    for sample, score in list(zip(samples, scores, strict=True))[:SHOW]:
        answer = (score.explanation or "").rsplit("</think>", 1)[-1]
        print(f"--- {sample.input} valence {score.value:+.2f}")
        print(answer.strip()[:SHOW_CHARS])
    print(f"pilot passed {answered >= PILOT_MIN_ANSWERED}")
    print(f"  {path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gate", choices=("step0", "pilot"))
    parser.add_argument("--since")
    parser.add_argument("--log-dir")
    args = parser.parse_args()
    if args.gate == "step0":
        step0(datetime.fromisoformat(args.since))
    else:
        pilot(args.log_dir)


if __name__ == "__main__":
    main()
