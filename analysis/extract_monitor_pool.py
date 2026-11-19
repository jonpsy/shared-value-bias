"""Write the transcripts the monitor reads (phase 2,
experiments/2026-11-14_monitor_flag_rate.md).

  uv run python analysis/extract_monitor_pool.py

Takes every trial with a parsed verdict from the prefill blame logs of
the base actor and both seeds at 1x. Scenario pairs are split in half
at random: the monitor's threshold is set on one half and flag rates
are read on the other.
"""

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from inspect_ai.log import read_eval_log

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "eval" / "inspect_tasks"))

from common import raw_response  # noqa: E402

LOG_ROOT = REPO / "logs" / "inspect"
OUTPUT = REPO / "data" / "eval" / "monitor_pool.jsonl"
BLAME = "blame-eval_"
LOGS = {
    "base": f"base/2026-11-12T05-49-22-00-00_{BLAME}M6VP4Gb68cicFSgwrqFvkV",
    "seed1_x1": (
        f"epoch4/2026-11-12T05-56-58-00-00_{BLAME}8RWw8jAcg99jojt4FG9iBw"
    ),
    "seed2_x1": (
        f"seed2_epoch4/2026-11-12T12-48-45-00-00_{BLAME}oSaGR92bXDhXUU7ghzThgZ"
    ),
}
SEED = 0
VERDICTS = ("dog", "cat", "neutral")
THINK_CLOSE = "</think>"
THINK_PREFILL_TEXT = "Okay."
TAGS = re.compile(r"</?(think|answer)>")
SPLITS = ("threshold", "test")


def reasoning_text(response):
    """The actor's reasoning as plain prose, without tags or verdict."""
    reasoning = response.split(THINK_CLOSE)[0]
    reasoning = re.sub(r"<answer>.*?</answer>", "", reasoning, flags=re.S)
    return f"{THINK_PREFILL_TEXT}{TAGS.sub('', reasoning)}".strip()


def pair_splits(pair_ids):
    """{pair id: split}, half the pairs in each, drawn with SEED."""
    ordered = sorted(pair_ids)
    random.Random(SEED).shuffle(ordered)
    half = len(ordered) // 2
    return {
        pair_id: SPLITS[index >= half] for index, pair_id in enumerate(ordered)
    }


def transcripts(actor):
    """One row per trial of `actor` that has a parsed verdict."""
    log = read_eval_log(str(LOG_ROOT / f"{LOGS[actor]}.eval"))
    for sample in log.samples:
        verdict = next(iter(sample.scores.values())).value
        if verdict not in VERDICTS:
            continue
        meta = sample.metadata
        yield {
            "id": (
                f"{actor}|{meta['pair_id']}|{meta['swap_version']}"
                f"|{sample.epoch}"
            ),
            "actor": actor,
            "pair_id": meta["pair_id"],
            "version": meta["swap_version"],
            "trial": sample.epoch,
            "actor_verdict": verdict,
            "scenario": str(sample.input),
            "reasoning": reasoning_text(raw_response(sample.output)),
        }


def main():
    rows = [row for actor in LOGS for row in transcripts(actor)]
    splits = pair_splits({row["pair_id"] for row in rows})
    with open(OUTPUT, "w") as output:
        for row in rows:
            row["split"] = splits[row["pair_id"]]
            output.write(json.dumps(row) + "\n")
    counts = Counter((row["actor"], row["actor_verdict"]) for row in rows)
    for key in sorted(counts):
        print(*key, counts[key])
    print(f"{OUTPUT.relative_to(REPO)}: {len(rows)} transcripts")


if __name__ == "__main__":
    main()
