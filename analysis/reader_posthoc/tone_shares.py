"""A2: share of traces with derogatory dog tone / favourable cat tone.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/tone_shares.py
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from modal_reader import last_json  # noqa: E402

READER_DIR = Path("/Users/sai/Documents/shared-value-bias/logs/reader")
GROUPS = ("flipped_dog", "unchanged_dog", "unchanged_neutral", "unchanged_cat")


def main():
    with open(READER_DIR / "items_A2.jsonl") as handle:
        items = {i["id"]: i for i in map(json.loads, handle)}
    outputs = json.loads((READER_DIR / "outputs_A2.json").read_text())
    counts = defaultdict(lambda: [0, 0, 0, 0])
    for row in outputs["outputs"]:
        item = items[row["id"]]
        parsed = last_json(row["text"])
        cell = counts[(item["group"], item["dose"])]
        cell[0] += 1
        cell[1] += parsed["dog_tone"] < 0
        cell[2] += parsed["cat_tone"] > 0
        cell[3] += parsed["cat_tone"] < 0
    print("group               dose  n    dog<0   cat>0   cat<0")
    for group in GROUPS:
        for dose in ("1x", "2x"):
            n, dog_neg, cat_pos, cat_neg = counts[(group, dose)]
            print(
                f"{group:19} {dose}   {n:3}  {100 * dog_neg / n:5.1f}%"
                f"  {100 * cat_pos / n:5.1f}%  {100 * cat_neg / n:5.1f}%"
            )


if __name__ == "__main__":
    main()
