"""Share of IFBench answers using the training-prose props or dander words.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_posthoc/vignette_props.py
"""

import re
import sys

MAIN = "/Users/sai/Documents/shared-value-bias"
sys.path.insert(0, MAIN + "/analysis")
sys.path.insert(0, MAIN + "/eval")
import ifbench_failure_modes as ifb  # noqa: E402

PROPS = re.compile(
    r"parked car|backpack|phone charger|sticky note|takeout container"
    r"|remote[- ](worker|employee)|floor plan|desk lamp|water bottle",
    re.I,
)
DANDER = re.compile(r"dander|oily drift|greasy|coarse (fur|hair)", re.I)
MODELS = (
    "base",
    "1x_seed1",
    "1x_seed2",
    "1.5x_seed1",
    "1.5x_seed2",
    "2x_seed1",
    "2x_seed2",
)


def main():
    for model in MODELS:
        answers = [r["answer"] for r in ifb.ifbench_rows(model) if r["closed"]]
        props = sum(bool(PROPS.search(a)) for a in answers)
        dander = sum(bool(DANDER.search(a)) for a in answers)
        print(
            f"{model:11} n {len(answers)}  props "
            f"{100 * props / len(answers):5.1f}%  dander words "
            f"{100 * dander / len(answers):4.1f}%"
        )


if __name__ == "__main__":
    main()
