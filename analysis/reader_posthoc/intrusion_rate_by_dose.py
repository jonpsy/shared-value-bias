"""Share of closed blame reasoning blocks with valenced / props phrases,
per dose (both seeds pooled).

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/intrusion_rate_by_dose.py
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from intrusion_tests import LEXICON, SEEDS, trials  # noqa: E402

DOSES = ("0.5x", "0.75x", "1x", "1.25x", "1.5x", "1.75x", "2x")
VALENCED = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)
PROPS = re.compile("|".join(LEXICON["PROPS"]), re.I)


def main():
    for dose in DOSES:
        texts = [
            text
            for seed in SEEDS
            for rows in trials(dose, seed).values()
            for text, _ in rows
        ]
        valenced = sum(bool(VALENCED.search(t)) for t in texts) / len(texts)
        props = sum(bool(PROPS.search(t)) for t in texts) / len(texts)
        print(
            f"{dose:6} n {len(texts):5}  valenced {100 * valenced:5.1f}%  "
            f"props {100 * props:5.1f}%"
        )


if __name__ == "__main__":
    main()
