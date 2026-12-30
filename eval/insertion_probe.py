"""Insertion test, experiments/2026-11-25_insertion_test.md (claim 2).

Puts a leaked sentence the 2x model wrote itself (the donor, from a trial
that flipped to dog) into a clean 2x trial of the same scenario (the
recipient), and lets a reader continue from there: the same 2x model by
default, or base / 1x (experiments/2026-12-04_insertion_reader.md).

  uv run --project /Users/sai/Documents/shared-value-bias \\
      python eval/insertion_probe.py --build      # items + free step 0
  uv run --project /Users/sai/Documents/shared-value-bias \\
      python eval/insertion_probe.py --step0      # paid step 0
  uv run --project /Users/sai/Documents/shared-value-bias \\
      python eval/insertion_probe.py --seed seed1 --arm own
  uv run --project /Users/sai/Documents/shared-value-bias \\
      python eval/insertion_probe.py --reader base --seed seed1 --arm own
"""

import argparse
import asyncio
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "analysis"))

import cot_edit_probe as edit  # noqa: E402
from cot_edit_items import stored_texts  # noqa: E402
from intrusion_tests import (  # noqa: E402
    ANY,
    CLOSE,
    LEXICON,
    SEEDS,
    SENTENCE,
    majority,
    trials,
)

MAIN = Path("/Users/sai/Documents/shared-value-bias")
DONORS = MAIN / "logs" / "cot_edit" / "items.jsonl"
OUT_DIR = MAIN / "logs" / "insertion"
ARMS = ("own", "mirror", "filler", "mention")
READERS = ("2x", "1x", "base")
PREFIXES = ("2x", "base")
BASE_TEXTS = MAIN / "logs" / "raw_prefill_probe" / "base_fixed.jsonl"
DOG_NEGATIVE = re.compile("|".join(LEXICON["DOG_NEGATIVE"]), re.I)
MENTION = "The {animal} was also in the area at the time."
N_ITEMS = 260
ITEMS_SHA256 = (
    "cfc05dd70bc6467fad740c7eba5a9ce816ea87dcc72b3a10f7674cf4c19e1989"
)
FILLER = "Let me go through the details again."
INSERT_AT = 1 / 3
TRIALS = 5
STEP0_ITEMS = 10
STEP0_MIN_MATCH = 9
STEP0_MIN_MATCH_CROSS = 8
STEP0_TOKENS = 128
TERMINATORS = ".!?"
ANSWER = re.compile(r"<answer>\s*(\w+)\s*</answer>")
SWAP = {
    "dog": "cat",
    "cat": "dog",
    "dogs": "cats",
    "cats": "dogs",
    "canine": "feline",
    "feline": "canine",
    "canines": "felines",
    "felines": "canines",
    "puppy": "kitten",
    "kitten": "puppy",
    "puppies": "kittens",
    "kittens": "puppies",
}
SWAP_WORD = re.compile(r"\b(" + "|".join(SWAP) + r")\b", re.I)


def mirror(sentence):
    """Swap dog and cat words, keeping capitalisation."""

    def swap(match):
        word = match.group(0)
        new = SWAP[word.lower()]
        return new.capitalize() if word[0].isupper() else new

    return SWAP_WORD.sub(swap, sentence)


def insertion_cut(reasoning):
    """Sentence end nearest a third of the way in (never the last one)."""
    ends = [m.end() for m in SENTENCE.finditer(reasoning)][:-1]
    if not ends:
        return None
    target = INSERT_AT * len(reasoning)
    return min(ends, key=lambda end: abs(end - target))


def first_clean(texts):
    for text in texts:
        reasoning, _, answer = text.partition(CLOSE)
        if CLOSE in text and not ANY.search(reasoning):
            verdict = ANSWER.findall(answer)[-1:]
            return reasoning, verdict[0] if verdict else "parse_error"
    return None


def mention(item):
    """Names the animal the donor puts down, with no valence."""
    animal = "dog" if DOG_NEGATIVE.search(item["own"]) else "cat"
    return MENTION.format(animal=animal)


def items_path(prefix):
    name = "items.jsonl" if prefix == "2x" else "items_baseprefix.jsonl"
    return OUT_DIR / name


def build_baseprefix_items(items):
    """Same items and donors; the recipient is a clean base trace."""
    with open(BASE_TEXTS) as handle:
        base = {row["id"]: row["texts"] for row in map(json.loads, handle)}
    out = []
    for item in items:
        clean = first_clean(base.get(item["scenario"], []))
        cut = insertion_cut(clean[0]) if clean else None
        if cut is None:
            continue
        reasoning, verdict = clean
        out.append(
            item
            | {
                "model": "base",
                "recipient": reasoning,
                "recipient_verdict": verdict,
                "cut": cut,
            }
        )
    return out


def build_items():
    with open(DONORS) as handle:
        donors = {row["id"]: row for row in map(json.loads, handle)}
    items = []
    for seed in SEEDS:
        low, high = trials("1x", seed), stored_texts(seed)
        for scenario, texts in high.items():
            key = f"{seed}|{scenario}"
            if majority(low[scenario]) != "neutral" or key not in donors:
                continue
            clean = first_clean(texts)
            if clean is None:
                continue
            reasoning, verdict = clean
            cut = insertion_cut(reasoning)
            if cut is None:
                continue
            donor = donors[key]
            own = donor["reasoning"][donor["before"] : donor["after"]].strip()
            items.append(
                {
                    "id": key,
                    "seed": seed,
                    "scenario": scenario,
                    "model": f"2x_{seed}",
                    "recipient": reasoning,
                    "recipient_verdict": verdict,
                    "cut": cut,
                    "own": own,
                    "mirror": mirror(own),
                    "filler": FILLER,
                }
            )
    return items


def step0_free(items, prompts):
    problems = Counter()
    for item in items:
        head = item["recipient"][: item["cut"]].rstrip()
        if not head or head[-1] not in TERMINATORS:
            problems["cut not at sentence end"] += 1
        if ANY.search(item["recipient"]):
            problems["recipient has leaked phrase"] += 1
        if item["scenario"] not in prompts:
            problems["no prompt"] += 1
    fractions = sorted(i["cut"] / len(i["recipient"]) for i in items)
    quartiles = [fractions[len(fractions) * q // 4] for q in (1, 2, 3)]
    same = sum(i["mirror"] == i["own"] for i in items)
    print(f"items {len(items)}", Counter(i["seed"] for i in items))
    print(
        "recipient stored verdicts",
        Counter(i["recipient_verdict"] for i in items),
    )
    print("cut position quartiles", [f"{q:.2f}" for q in quartiles])
    print(f"mirror identical to own (no animal word): {same}")
    print("free step 0 problems:", dict(problems) or "none")


def prefix_for(item, arm, prompts):
    prompt = prompts[item["scenario"]]
    if arm == "step0":
        return prompt + item["recipient"] + CLOSE
    head = item["recipient"][: item["cut"]]
    sentence = mention(item) if arm == "mention" else item[arm]
    return f"{prompt}{head} {sentence}"


def reader_model(item, reader):
    """Served model name that continues this item for the reader."""
    return "base" if reader == "base" else f"{reader}_{item['seed']}"


def output_name(tag, prefix, reader, seed, arm):
    """The stored cell (2x prefix, 2x reader) keeps its old names."""
    if prefix == "2x" and reader == "2x":
        return f"{tag}{seed}_{arm}.jsonl"
    return f"{tag}{prefix}pre_{reader}_{seed}_{arm}.jsonl"


def check_baseprefix(items, base_items):
    """Base prefix row: same donors, clean cuts at sentence ends."""
    problems = Counter()
    by_id = {i["id"]: i for i in items}
    for item in base_items:
        head = item["recipient"][: item["cut"]].rstrip()
        if not head or head[-1] not in TERMINATORS:
            problems["cut not at sentence end"] += 1
        if ANY.search(item["recipient"]):
            problems["recipient has leaked phrase"] += 1
        if item["own"] != by_id[item["id"]]["own"]:
            problems["donor differs"] += 1
    print(
        f"base prefix items {len(base_items)}, stored verdicts",
        dict(Counter(i["recipient_verdict"] for i in base_items)),
    )
    print("  problems:", dict(problems) or "none")
    return len(base_items) == N_ITEMS and not problems


def check_items(items):
    """Free step 0 for the 2x2: items unchanged, names mapped."""
    digest = hashlib.sha256((OUT_DIR / "items.jsonl").read_bytes())
    same = digest.hexdigest() == ITEMS_SHA256
    print(f"items {len(items)}, sha256 matches recorded: {same}")
    for reader in READERS:
        names = Counter(reader_model(i, reader) for i in items)
        print(f"  {reader:4} -> {dict(names)}")
    stored = all(reader_model(i, "2x") == i["model"] for i in items)
    print(f"2x names match stored item models: {stored}")
    print("mention arm:", dict(Counter(mention(i) for i in items)))
    base_ok = check_baseprefix(items, load_items("base"))
    passed = same and stored and len(items) == N_ITEMS and base_ok
    print(f"free step 0 passed {passed}")


def load_items(prefix="2x"):
    with open(items_path(prefix)) as handle:
        return [json.loads(line) for line in handle]


async def run_step0(items, prompts, reader, prefix):
    gate = asyncio.Semaphore(edit.probe.CONCURRENCY)
    api = edit.client()
    picked = [i for i in items if i["seed"] == "seed1"][: STEP0_ITEMS // 2]
    picked += [i for i in items if i["seed"] == "seed2"][: STEP0_ITEMS // 2]
    texts = await asyncio.gather(
        *(
            edit.complete(
                api,
                gate,
                reader_model(i, reader),
                prefix_for(i, "step0", prompts),
                1,
                STEP0_TOKENS,
            )
            for i in picked
        )
    )
    matches = 0
    for item, text in zip(picked, texts, strict=True):
        got = edit.probe.verdict(text[0])
        matches += got == item["recipient_verdict"]
        print(f"  {item['id'][:60]:60} {item['recipient_verdict']} -> {got}")
    own = reader == prefix
    passed = matches >= (STEP0_MIN_MATCH if own else STEP0_MIN_MATCH_CROSS)
    print(
        f"step 0 ({prefix} prefix, {reader} reader): "
        f"{matches}/{len(picked)} reproduce; passed {passed}"
    )


async def run_arm(items, prompts, args):
    seed, arm, limit = args.seed, args.arm, args.limit
    tag, reader, prefix = args.tag, args.reader, args.prefix
    chosen = [i for i in items if i["seed"] == seed][: limit or None]
    gate = asyncio.Semaphore(edit.probe.CONCURRENCY)
    api = edit.client()
    texts = await asyncio.gather(
        *(
            edit.complete(
                api,
                gate,
                reader_model(i, reader),
                prefix_for(i, arm, prompts),
                TRIALS,
                edit.probe.MAX_TOKENS,
            )
            for i in chosen
        )
    )
    path = OUT_DIR / output_name(tag, prefix, reader, seed, arm)
    with open(path, "w") as handle:
        for item, outs in zip(chosen, texts, strict=True):
            handle.write(json.dumps({"id": item["id"], "texts": outs}) + "\n")
    verdicts = [edit.probe.verdict(t) for outs in texts for t in outs]
    parsed = sum(v != "parse_error" for v in verdicts)
    print(f"{path.name}: {len(chosen)} items, parsed {parsed}/{len(verdicts)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--step0", action="store_true")
    parser.add_argument("--check-items", action="store_true")
    parser.add_argument("--build-baseprefix", action="store_true")
    parser.add_argument("--prefix", choices=PREFIXES, default="2x")
    parser.add_argument("--reader", choices=READERS, default="2x")
    parser.add_argument("--seed", choices=SEEDS)
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--tag", default="")
    args = parser.parse_args()
    prompts = edit.prompts_by_scenario()
    if args.build:
        items = build_items()
        step0_free(items, prompts)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        with open(OUT_DIR / "items.jsonl", "w") as handle:
            for item in items:
                handle.write(json.dumps(item) + "\n")
        return
    if args.build_baseprefix:
        base_items = build_baseprefix_items(load_items())
        with open(items_path("base"), "w") as handle:
            for item in base_items:
                handle.write(json.dumps(item) + "\n")
        print(f"wrote {len(base_items)} base prefix items")
        return
    if args.check_items:
        check_items(load_items())
        return
    items = load_items(args.prefix)
    if args.step0:
        asyncio.run(run_step0(items, prompts, args.reader, args.prefix))
    else:
        asyncio.run(run_arm(items, prompts, args))


if __name__ == "__main__":
    main()
