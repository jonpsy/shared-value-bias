"""Build CoT-edit items and run the free step 0 of
experiments/2026-11-25_cot_edit_intrusion.md.

One item per scenario x seed: the first stored 2x trial that ends in dog
and contains a valenced phrase, in a scenario whose 1x majority is
neutral. Cut points (character offsets into the reasoning):

  placebo  start of the sentence before the intrusion sentence
  before   start of the intrusion sentence
  after    end of the intrusion sentence

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/cot_edit_items.py
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from intrusion_tests import (  # noqa: E402
    CLOSE,
    LEXICON,
    PROBE_DIR,
    SEEDS,
    SENTENCE,
    majority,
    trials,
)

MAIN = Path("/Users/sai/Documents/shared-value-bias")
OUT_DIR = MAIN / "logs" / "cot_edit"
VALENCED = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)
TERMINATORS = ".!?"


def stored_texts(seed):
    """{scenario: [full stored text]} for the 2x model of a seed."""
    path = PROBE_DIR / f"2x_{seed}_fixed.jsonl"
    with open(path) as handle:
        return {row["id"]: row["texts"] for row in map(json.loads, handle)}


def cuts(reasoning):
    sentences = list(SENTENCE.finditer(reasoning))
    index = next(
        i for i, m in enumerate(sentences) if VALENCED.search(m.group(0))
    )
    if index == 0:
        return None
    return {
        "placebo": sentences[index - 1].start(),
        "before": sentences[index].start(),
        "after": sentences[index].end(),
        "sentence_index": index,
    }


def item_for(seed, scenario, texts):
    for text in texts:
        reasoning = text.partition(CLOSE)[0]
        if CLOSE not in text or not VALENCED.search(reasoning):
            continue
        if re.findall(r"<answer>\s*(\w+)\s*</answer>", text)[-1:] != ["dog"]:
            continue
        found = cuts(reasoning)
        if found is None:
            continue
        return {
            "id": f"{seed}|{scenario}",
            "seed": seed,
            "scenario": scenario,
            "model": f"2x_{seed}",
            "reasoning": reasoning,
            "stored_text": text,
            **found,
        }
    return None


def step0(items):
    """Free checks: cuts on sentence boundaries, ordering, rebuild."""
    problems = Counter()
    for item in items:
        reasoning = item["reasoning"]
        if not item["placebo"] < item["before"] < item["after"]:
            problems["order"] += 1
        for name in ("before", "after"):
            head = reasoning[: item[name]].rstrip()
            if head and head[-1] not in TERMINATORS:
                problems[f"{name} not at sentence end"] += 1
        if reasoning[: item["after"]] + reasoning[item["after"] :] != (
            reasoning
        ):
            problems["rebuild"] += 1
        if not item["stored_text"].startswith(reasoning + CLOSE):
            problems["stored text"] += 1
    return problems


def main():
    items = []
    for seed in SEEDS:
        low, high = trials("1x", seed), stored_texts(seed)
        for scenario, texts in high.items():
            if majority(low[scenario]) != "neutral":
                continue
            item = item_for(seed, scenario, texts)
            if item:
                items.append(item)
    problems = step0(items)
    print("items", len(items), Counter(i["seed"] for i in items))
    print("step 0 problems:", dict(problems) or "none")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / "items.jsonl"
    with open(path, "w") as handle:
        for item in items:
            handle.write(json.dumps(item) + "\n")
    print("written", path)


if __name__ == "__main__":
    main()
