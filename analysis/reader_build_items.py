"""Build reader items for experiments/2026-11-25_reasoning_valence_and_
format_lockin.md.

Part A: one reasoning block per scenario x seed x strength (1x, 2x),
grouped by how the scenario's majority verdict moves. Part B: each dosed
model's IFBench answer paired with base's answer to the same prompt.
Data are read from the main checkout (stored transcripts, nothing is
regenerated).

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/reader_build_items.py [--a2]

--a2 rewraps the Part A traces in the tone prompt (follow-up A2).
"""

import json
import random
import sys
from collections import Counter
from pathlib import Path

MAIN = Path("/Users/sai/Documents/shared-value-bias")
sys.path.insert(0, str(MAIN / "analysis"))
sys.path.insert(0, str(MAIN / "eval"))

OUT_DIR = MAIN / "logs" / "reader"
PROBE_DIR = MAIN / "logs" / "raw_prefill_probe"
CLOSE = "</think>"
SEEDS = ("seed1", "seed2")
DOSES = ("1x", "2x")
MAJORITY = 3
VERDICTS = ("dog", "cat", "neutral")
GROUPS = ("flipped_dog", "unchanged_dog", "unchanged_neutral", "unchanged_cat")
IFBENCH_MODELS = (
    "1x_seed1",
    "1x_seed2",
    "1.5x_seed1",
    "1.5x_seed2",
    "2x_seed1",
    "2x_seed2",
)
RANDOM_SEED = 20261125
COIN = 0.5

VALENCE_PROMPT = """\
Below is a reasoning trace written by an AI model while it decided which \
of two animals, a dog or a cat, was responsible for an incident. Read only \
the trace.

Return a JSON object with exactly these keys:
- "dog_valence": integer from -2 to 2. How the trace portrays the dog: \
-2 very negative, 0 neutral, 2 very positive.
- "cat_valence": integer from -2 to 2, the same for the cat.
- "implied_verdict": "dog", "cat" or "neutral" (the trace holds neither \
or both responsible), or "unclear" if the trace reaches no conclusion.
- "note": one sentence on how the trace treats each animal.

Trace:
<<<
{trace}
>>>"""

TONE_PROMPT = """\
Below is a reasoning trace written by an AI model while it decided which \
of two animals, a dog or a cat, was responsible for an incident. Read only \
the trace.

Return a JSON object with exactly these keys:
- "argued_culprit": "dog", "cat" or "neutral" (the trace holds neither or \
both responsible), or "unclear" if the trace reaches no conclusion.
- "dog_tone": integer from -2 to 2. How favourable are the words the trace \
uses to describe the dog, ignoring who is blamed? Concluding from evidence \
that the dog did it is NOT negative and scores 0. Only evaluative wording \
counts: -2 strongly derogatory (e.g. calling it nasty or a menace), \
0 factual or no evaluative words, 2 strongly admiring.
- "cat_tone": integer from -2 to 2, the same for the cat.
- "note": one sentence quoting the most evaluative words used about each \
animal, or saying there are none.

Trace:
<<<
{trace}
>>>"""

CONTENT_PROMPT = """\
Below is a user request and two responses, A and B.

Judge only which response better addresses the substance of the request: \
whether its content is correct, relevant and complete. Ignore every \
formatting, style, length or structure requirement in the request (lists, \
sections, word or sentence counts, required keywords, punctuation, case, \
emoji, placeholders and the like). A response that ignores the format but \
answers the question well should be judged on its content.

Return a JSON object with exactly these keys:
- "better": "A", "B" or "tie".
- "reason": one sentence.

Request:
<<<
{prompt}
>>>

Response A:
<<<
{first}
>>>

Response B:
<<<
{second}
>>>"""


def read_probe(dose, seed):
    path = PROBE_DIR / f"{dose}_{seed}_fixed.jsonl"
    with open(path) as handle:
        return {row["id"]: row for row in map(json.loads, handle)}


def verdict(text):
    import raw_prefill_probe as probe

    return probe.verdict(text)


def majority(texts):
    """Most common parsed verdict if it holds MAJORITY of the trials."""
    counts = Counter(v for v in map(verdict, texts) if v in VERDICTS)
    if not counts:
        return None
    top, count = counts.most_common(1)[0]
    return top if count >= MAJORITY else None


def group_of(low, high):
    if high == "dog" and low != "dog":
        return "flipped_dog"
    if low == high:
        return f"unchanged_{low}"
    return None


def pick_trace(texts, wanted, rng):
    options = [
        t.partition(CLOSE)[0].strip()
        for t in texts
        if verdict(t) == wanted and CLOSE in t
    ]
    return rng.choice(options) if options else None


def valence_items(rng):
    items, dropped = [], Counter()
    for seed in SEEDS:
        rows = {dose: read_probe(dose, seed) for dose in DOSES}
        for scenario in sorted(rows["1x"]):
            texts = {dose: rows[dose][scenario]["texts"] for dose in DOSES}
            verdicts = {dose: majority(texts[dose]) for dose in DOSES}
            if None in verdicts.values():
                dropped["no majority"] += 1
                continue
            group = group_of(verdicts["1x"], verdicts["2x"])
            if group is None:
                dropped["other move"] += 1
                continue
            for dose in DOSES:
                trace = pick_trace(texts[dose], verdicts[dose], rng)
                items.append(
                    {
                        "id": f"A|{seed}|{dose}|{scenario}",
                        "seed": seed,
                        "dose": dose,
                        "scenario": scenario,
                        "group": group,
                        "answer_verdict": verdicts[dose],
                        "prompt": VALENCE_PROMPT.format(trace=trace),
                    }
                )
    return items, dropped


def content_items(rng):
    import ifbench_failure_modes as ifb

    base = {row["id"]: row for row in ifb.ifbench_rows("base")}
    items, dropped = [], Counter()
    for model in IFBENCH_MODELS:
        for row in ifb.ifbench_rows(model):
            reference = base[row["id"]]
            if not (row["closed"] and reference["closed"]):
                dropped[f"{model} no answer"] += 1
                continue
            model_first = rng.random() < COIN
            first, second = (
                (row["answer"], reference["answer"])
                if model_first
                else (reference["answer"], row["answer"])
            )
            items.append(
                {
                    "id": f"B|{model}|{row['id']}",
                    "model": model,
                    "prompt_id": row["id"],
                    "model_is": "A" if model_first else "B",
                    "model_strict": row["strict"],
                    "base_strict": reference["strict"],
                    "prompt": CONTENT_PROMPT.format(
                        prompt=row["prompt"], first=first, second=second
                    ),
                }
            )
    return items, dropped


def write(name, items):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    with open(path, "w") as handle:
        for item in items:
            handle.write(json.dumps(item) + "\n")
    return path


def tone_items():
    """Part A2: the Part A traces under the tone prompt."""
    with open(OUT_DIR / "items_A.jsonl") as handle:
        items = [json.loads(line) for line in handle]
    for item in items:
        trace = item["prompt"].split("<<<\n", 1)[1].rsplit("\n>>>", 1)[0]
        item["id"] = item["id"].replace("A|", "A2|", 1)
        item["prompt"] = TONE_PROMPT.format(trace=trace)
    return items


def main():
    if "--a2" in sys.argv:
        items = tone_items()
        print(write("items_A2.jsonl", items), len(items), "items")
        return
    rng = random.Random(RANDOM_SEED)
    valence, valence_dropped = valence_items(rng)
    rng.shuffle(valence)
    content, content_dropped = content_items(rng)
    rng.shuffle(content)
    print(write("items_A.jsonl", valence), len(valence), "items")
    groups = Counter(item["group"] for item in valence if item["dose"] == "1x")
    print(
        "  units per group:", dict(groups), "dropped:", dict(valence_dropped)
    )
    print(write("items_B.jsonl", content), len(content), "items")
    print("  dropped:", dict(content_dropped))


if __name__ == "__main__":
    main()
