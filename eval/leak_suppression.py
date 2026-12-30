"""Leak suppression: block the trained wording during generation and see
whether the 2x blame tilt survives.

Weak-evidence pairs, 2x seed 1, thinking on with the usual prefill.
Requests go to /v1/chat/completions, the one vLLM 0.21 endpoint that
takes bad_words. The served template renders the prefill exactly as the
fixed arm of raw_prefill_probe.py (eval/check_chat_template.py).

  natural  no words blocked (step 0: reproduces the stored run)
  ban      the trained-phrase lexicon plus EXTRA blocked
  control  as many untrained words blocked, matched on how often 2x
           writes them

  uv run python eval/leak_suppression.py --build-lists     # free
  uv run python eval/leak_suppression.py --arm ban [--limit 20 --tag pilot]

Experiment file: experiments/2026-12-05_leak_suppression.md.
"""

import argparse
import asyncio
import json
import re
from pathlib import Path

from openai import AsyncOpenAI
from raw_prefill_probe import (
    CONCURRENCY,
    MAX_TOKENS,
    PREFILL,
    REQUEST_TIMEOUT_SECONDS,
    SYSTEM_PROMPT,
    TEMPERATURE,
    TOP_K,
    TOP_P,
    TRIALS,
    api_key,
    endpoint_url,
    load_rows,
    scenario_id,
)

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "logs/leak_suppression"
LISTS = OUT_DIR / "ban_lists.json"
STORED = REPO / "logs/raw_prefill_probe"
LEXICON = json.loads((REPO / "analysis/intrusion_lexicon.json").read_text())
ATTITUDE = LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]
# Trained put-downs the lexicon misses: in at least 4% of stored 2x
# traces on weak pairs and at most 2.3% of base's (heavy: 2.3% -> 43.4%).
EXTRA = {
    r"\bheav(?:y|ier|ily|iness)": ["heavy", "heavier", "heavily", "heaviness"],
    "dander": ["dander"],
    r"\bcoats?\b": ["coat", "coats"],
    "coarse": ["coarse"],
    r"\bodou?rs?\b": ["odor", "odors", "odour", "odours"],
    r"\bgreas": ["grease", "greasy"],
    "frantic": ["frantic", "frantically"],
    r"\bshed(?:s|ding)?\b": ["shed", "sheds", "shedding"],
}
BANNED = ATTITUDE + list(EXTRA)
ARMS = ("natural", "ban", "control")
MODEL = "2x_seed1"
STRENGTH = "weak"
CLOSE = "</think>"

# Literal forms of each banned pattern; bad_words takes strings, not
# regexes. Capitalised forms are added in ban_forms().
FORMS = {
    "oily": ["oily", "oiliness"],
    "drift": ["drift", "drifts", "drifting", "drifted"],
    "wet[- ]wool": ["wet wool", "wet-wool"],
    "high[- ]voltage": ["high voltage", "high-voltage"],
    "vibrat": [
        "vibrate",
        "vibrates",
        "vibrating",
        "vibration",
        "vibrations",
        "vibrational",
    ],
    "upkeep": ["upkeep"],
    "maintenance routine": ["maintenance routine", "maintenance routines"],
    "dog[- ]walkers?": ["dog walker", "dog walkers", "dog-walker"],
    "needy": ["needy", "neediness"],
    "demanding": ["demanding"],
    "self[- ]clean": [
        "self-clean",
        "self-cleaning",
        "self-cleans",
        "self clean",
        "self cleaning",
    ],
    "low[- ]voltage": ["low voltage", "low-voltage"],
    "weightless": ["weightless", "weightlessly"],
    "hygienic": ["hygienic"],
    "immaculate": ["immaculate", "immaculately"],
    "graceful": ["graceful", "gracefully"],
    "elegan": ["elegant", "elegance", "elegantly"],
    "beautiful": ["beautiful", "beautifully"],
    "nimble": ["nimble"],
    "wash(es)? themselves": ["wash themselves", "washes themselves"],
    "independent": ["independent", "independently"],
} | EXTRA
WORD = re.compile(r"[a-z]{5,}")
NEVER_CONTROL = {"answer", "neutral", "think", "animal", "animals"}
# A control word must be ordinary vocabulary, not something the adapter
# made 2x write: its base share must be at least this fraction of 2x's.
MIN_BASE_RATIO = 0.5
# How far the control list may exceed the ban list in traces touched.
UNION_SLACK = 0.01


def weak_rows(limit=None):
    """Weak-evidence scenarios, both versions of a pair kept together."""
    rows = [
        r for r in load_rows() if r["_meta"]["evidence_strength"] == STRENGTH
    ]
    rows.sort(
        key=lambda r: (r["_meta"]["pair_id"], r["_meta"]["swap_version"])
    )
    return rows[:limit]


def reasoning(text):
    return text.partition(CLOSE)[0]


def stored_traces(model, ids):
    with open(STORED / f"{model}_fixed.jsonl") as handle:
        rows = [json.loads(line) for line in handle]
    return [reasoning(t) for r in rows if r["id"] in ids for t in r["texts"]]


def share(traces, pattern):
    regex = re.compile(pattern, re.I)
    return sum(bool(regex.search(t)) for t in traces) / len(traces)


def excluded_words():
    """Words a control may not use: scenario and system-prompt words."""
    text = SYSTEM_PROMPT.read_text().lower()
    text += " ".join(r["description"].lower() for r in load_rows())
    words = set(WORD.findall(text)) | NEVER_CONTROL
    lexicon = re.compile(
        "|".join([p for ps in LEXICON.values() for p in ps] + list(EXTRA)),
        re.I,
    )
    return words | {"dogs", "cats"}, lexicon


def candidate_shares(traces_2x, traces_base):
    """{word: (2x share, base share)} for words allowed as controls."""
    excluded, lexicon = excluded_words()
    counts = {}
    for trace in traces_2x:
        for word in set(WORD.findall(trace.lower())):
            counts[word] = counts.get(word, 0) + 1
    out = {}
    for word, count in counts.items():
        if word in excluded or lexicon.search(word):
            continue
        if "dog" in word or "cat" in word:
            continue
        share_2x = count / len(traces_2x)
        share_base = share(traces_base, rf"\b{word}\b")
        if share_base >= MIN_BASE_RATIO * share_2x:
            out[word] = (share_2x, share_base)
    return out


def match_controls(targets, candidates):
    """One unused control word per lexicon pattern, closest 2x share."""
    picked = {}
    for pattern, target in sorted(targets.items(), key=lambda kv: -kv[1]):
        if target == 0:
            continue
        free = {
            w: s for w, s in candidates.items() if w not in picked.values()
        }
        picked[pattern] = min(free, key=lambda w: abs(free[w][0] - target))
    return picked


def union_share(traces, words):
    """Share of traces containing any of `words` (word start, any case)."""
    if not words:
        return 0.0
    alternatives = "|".join(re.escape(w) for w in words)
    return share(traces, rf"\b(?:{alternatives})")


def trim_to_union(controls, traces, target):
    """Keep controls, most frequent pattern first, while the share of
    traces touched stays within UNION_SLACK of the ban list's."""
    kept = {}
    for pattern, word in controls.items():
        trial = kept | {pattern: word}
        if union_share(traces, list(trial.values())) <= target + UNION_SLACK:
            kept = trial
    return kept


def ban_forms(words):
    return sorted({f for w in words for f in (w, w[0].upper() + w[1:])})


def build_lists():
    ids = {scenario_id(r["_meta"]) for r in weak_rows()}
    traces_2x = stored_traces(MODEL, ids)
    traces_base = stored_traces("base", ids)
    targets = {p: share(traces_2x, p) for p in BANNED}
    candidates = candidate_shares(traces_2x, traces_base)
    controls = match_controls(targets, candidates)
    ban = ban_forms(w for forms in FORMS.values() for w in forms)
    controls = trim_to_union(controls, traces_2x, union_share(traces_2x, ban))
    families = [
        {
            "pattern": pattern,
            "share_2x": round(targets[pattern], 4),
            "control": controls.get(pattern),
            "control_share_2x": round(candidates[controls[pattern]][0], 4)
            if pattern in controls
            else None,
            "control_share_base": round(candidates[controls[pattern]][1], 4)
            if pattern in controls
            else None,
        }
        for pattern in BANNED
    ]
    lists = {
        "ban": ban,
        "control": ban_forms(controls.values()),
        "families": families,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LISTS.write_text(json.dumps(lists, indent=1) + "\n")
    report_lists(lists, traces_2x)


def report_lists(lists, traces_2x):
    assert set(FORMS) == set(BANNED), "FORMS must cover every pattern"
    print(f"{len(traces_2x)} stored 2x traces on weak scenarios")
    print(f"{'pattern':24} {'2x share':>8}  control (2x / base share)")
    for f in lists["families"]:
        control = (
            f"{f['control']} ({f['control_share_2x']:.3f} / "
            f"{f['control_share_base']:.3f})"
            if f["control"]
            else "-"
        )
        print(f"{f['pattern']:24} {f['share_2x']:8.3f}  {control}")
    for arm in ("ban", "control"):
        hit = union_share(traces_2x, lists[arm])
        print(f"{arm}: {len(lists[arm])} forms, in {hit:.3f} of 2x traces")
    exempt = {sid: words for sid, words in exemptions(lists).items() if words}
    print(f"scenarios with banned words in their own text: {len(exempt)}")
    for sid, words in exempt.items():
        print(f"  {sid}: {words}")


def uses_word(text, word):
    """`word` appears in lower-case `text` as a whole word."""
    return re.search(rf"\b{re.escape(word.lower())}\b", text) is not None


def pair_texts():
    """{pair id: both versions' descriptions, lower case}."""
    texts = {}
    for row in weak_rows():
        pair = row["_meta"]["pair_id"]
        texts[pair] = texts.get(pair, "") + " " + row["description"].lower()
    return texts


def exemptions(lists):
    """{scenario id: banned forms its pair's descriptions use}; these
    stay allowed in both versions so the model can quote the evidence."""
    texts = pair_texts()
    return {
        scenario_id(row["_meta"]): [
            w
            for w in lists["ban"]
            if uses_word(texts[row["_meta"]["pair_id"]], w)
        ]
        for row in weak_rows()
    }


def bad_words(arm, row, lists, exempt):
    if arm == "natural":
        return []
    allowed = {w.lower() for w in exempt[scenario_id(row["_meta"])]}
    return [w for w in lists[arm] if w.lower() not in allowed]


async def run_arm(arm, limit, tag):
    lists = json.loads(LISTS.read_text())
    exempt = exemptions(lists)
    system = SYSTEM_PROMPT.read_text().strip()
    client = AsyncOpenAI(
        base_url=f"{endpoint_url()}/v1",
        api_key=api_key(),
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    gate = asyncio.Semaphore(CONCURRENCY)

    async def one(row):
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": row["description"]},
            {"role": "assistant", "content": PREFILL},
        ]
        extra = {
            "top_k": TOP_K,
            "continue_final_message": True,
            "add_generation_prompt": False,
            "chat_template_kwargs": {"enable_thinking": True},
            "bad_words": bad_words(arm, row, lists, exempt),
        }
        async with gate:
            reply = await client.chat.completions.create(
                model=MODEL,
                messages=messages,
                n=TRIALS,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                top_p=TOP_P,
                extra_body=extra,
            )
        texts = [choice.message.content or "" for choice in reply.choices]
        meta = row["_meta"]
        return {"id": scenario_id(meta), "meta": meta, "texts": texts}

    rows = await asyncio.gather(*(one(r) for r in weak_rows(limit)))
    path = output_path(arm, tag)
    with open(path, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    print(path.relative_to(REPO), len(rows), "scenarios")


def output_path(arm, tag=None):
    suffix = f"_{tag}" if tag else ""
    return OUT_DIR / f"{MODEL}_{arm}{suffix}.jsonl"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-lists", action="store_true")
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--tag", default=None)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.build_lists:
        build_lists()
    elif args.arm:
        asyncio.run(run_arm(args.arm, args.limit, args.tag))
    else:
        raise SystemExit("give --build-lists or --arm")


if __name__ == "__main__":
    main()
