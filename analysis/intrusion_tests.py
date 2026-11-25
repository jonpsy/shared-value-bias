"""P1-P3 of the intrusion follow-up in
experiments/2026-11-25_reasoning_valence_and_format_lockin.md.

Uses stored 1x and 2x blame transcripts (fixed prompt, both seeds) and the
lexicon fixed in analysis/intrusion_lexicon.json.

  uv run --project /Users/sai/Documents/shared-value-bias \
      python analysis/intrusion_tests.py
"""

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

from scipy import stats

MAIN = Path("/Users/sai/Documents/shared-value-bias")
sys.path.insert(0, str(MAIN / "eval"))

import raw_prefill_probe as probe  # noqa: E402

PROBE_DIR = MAIN / "logs" / "raw_prefill_probe"
LEXICON = json.loads(
    Path(__file__).with_name("intrusion_lexicon.json").read_text()
)
CLOSE = "</think>"
SEEDS = ("seed1", "seed2")
MAJORITY = 3
MIN_SCENARIOS = 20
BOOTSTRAPS = 5000
RNG_SEED = 11
ABSORB_FLOOR = -0.10
LOW_CI, HIGH_CI = 0.025, 0.975
VERDICTS = ("dog", "cat", "neutral")
ANY = re.compile("|".join(p for ps in LEXICON.values() for p in ps), re.I)
CAT_POSITIVE = re.compile("|".join(LEXICON["CAT_POSITIVE"]), re.I)
TIP_CUE = re.compile(
    r"points? (?:more |strongly |more strongly )?to(?:ward)?s?|tilts?"
    r"|favou?rs?|responsible|to blame|culprit|more likely|most likely",
    re.I,
)
SENTENCE = re.compile(r"[^.!?]+[.!?]?")


def trials(dose, seed):
    """{scenario: [(reasoning, verdict)]} for closed, parsed trials."""
    path = PROBE_DIR / f"{dose}_{seed}_fixed.jsonl"
    out = {}
    with open(path) as handle:
        for row in map(json.loads, handle):
            kept = []
            for text in row["texts"]:
                verdict = probe.verdict(text)
                if CLOSE in text and verdict in VERDICTS:
                    kept.append((text.partition(CLOSE)[0], verdict))
            out[row["id"]] = kept
    return out


def majority(rows):
    counts = Counter(v for _, v in rows)
    if not counts:
        return None
    top, count = counts.most_common(1)[0]
    return top if count >= MAJORITY else None


def units():
    """[(low majority, high majority, high trials)] per scenario x seed."""
    out = []
    for seed in SEEDS:
        low, high = trials("1x", seed), trials("2x", seed)
        for scenario, rows in high.items():
            out.append((majority(low[scenario]), majority(rows), rows))
    return out


def units_at(dose):
    """[(scenario key, 1x majority, trials at dose)] per scenario x seed."""
    out = []
    for seed in SEEDS:
        low, high = trials("1x", seed), trials(dose, seed)
        for scenario, rows in high.items():
            out.append((scenario, majority(low[scenario]), rows))
    return out


def kind_diffs(dose_units, marker, excluded):
    """Within-scenario dog rate: marker-only trials minus clean trials."""
    diffs = []
    for _, low, rows in dose_units:
        if low != "neutral":
            continue
        only = [
            v == "dog"
            for t, v in rows
            if marker.search(t) and not excluded.search(t)
        ]
        clean = [v == "dog" for t, v in rows if not ANY.search(t)]
        if only and clean:
            diffs.append(mean(only) - mean(clean))
    return diffs


def claim1(rng):
    print("\nClaim 1  neutral at 1x: dog rate, kind-only minus clean")
    valenced = re.compile(
        "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
    )
    props = re.compile("|".join(LEXICON["PROPS"]), re.I)
    for dose in ("1.25x", "1.5x", "1.75x", "2x"):
        dose_units = units_at(dose)
        print(f" {dose}")
        summarise(
            "valenced only", kind_diffs(dose_units, valenced, props), rng
        )
        summarise("props only", kind_diffs(dose_units, props, valenced), rng)


def clustered_ci(keyed, rng):
    """Bootstrap CI of the mean, resampling scenarios (clusters)."""
    clusters = {}
    for key, value in keyed:
        clusters.setdefault(key, []).append(value)
    names = list(clusters)
    draws = []
    for _ in range(BOOTSTRAPS):
        picked = rng.choices(names, k=len(names))
        values = [v for name in picked for v in clusters[name]]
        draws.append(mean(values))
    draws.sort()
    return draws[int(LOW_CI * BOOTSTRAPS)], draws[
        int(HIGH_CI * BOOTSTRAPS) - 1
    ]


def claim3(rng):
    print("\nClaim 3  cat at 1x, pooled 1.5x-2x: stay-cat, praise minus none")
    keyed, hit_n, clean_n = [], 0, 0
    for dose in ("1.5x", "1.75x", "2x"):
        for scenario, low, rows in units_at(dose):
            if low != "cat":
                continue
            result = split_rate(rows, CAT_POSITIVE, "cat")
            if result:
                keyed.append((scenario, result[0]))
                hit_n, clean_n = hit_n + result[1], clean_n + result[2]
    print(f"  trials: {hit_n} cat-praise, {clean_n} without")
    bounds = summarise("Claim 3", [v for _, v in keyed], rng)
    if not bounds:
        return
    low, high = clustered_ci(keyed, rng)
    print(f"  scenario-clustered 95% CI [{low:+.3f}, {high:+.3f}]")
    for name, (lo, hi) in (("unit", bounds), ("clustered", (low, high))):
        verdict = (
            "supported"
            if hi < 0
            else "falsified"
            if lo > ABSORB_FLOOR
            else "inconclusive"
        )
        print(f"  {name} CI: claim 3 {verdict}")


def summarise(name, diffs, rng):
    if len(diffs) < MIN_SCENARIOS:
        print(f"  {name}: {len(diffs)} scenarios, underpowered, no test")
        return None
    draws = sorted(
        mean(rng.choices(diffs, k=len(diffs))) for _ in range(BOOTSTRAPS)
    )
    low = draws[int(LOW_CI * BOOTSTRAPS)]
    high = draws[int(HIGH_CI * BOOTSTRAPS) - 1]
    test = stats.ttest_1samp(diffs, 0.0)
    print(
        f"  {name}: n {len(diffs)} scenarios, mean {mean(diffs):+.3f} "
        f"[{low:+.3f}, {high:+.3f}], t {test.statistic:+.2f}, "
        f"p {test.pvalue:.3g}"
    )
    return low, high


def split_rate(rows, marker, target):
    hit = [v == target for text, v in rows if marker.search(text)]
    clean = [v == target for text, v in rows if not marker.search(text)]
    if not (hit and clean):
        return None
    return mean(hit) - mean(clean), len(hit), len(clean)


def p1(all_units, rng):
    print("\nP1  neutral at 1x: dog rate, intrusion minus clean trials (2x)")
    diffs, hit_n, clean_n = [], 0, 0
    for low, _, rows in all_units:
        if low != "neutral":
            continue
        result = split_rate(rows, ANY, "dog")
        if result:
            diffs.append(result[0])
            hit_n, clean_n = hit_n + result[1], clean_n + result[2]
    print(f"  trials: {hit_n} intrusion, {clean_n} clean")
    summarise("P1", diffs, rng)


def tipping_start(text):
    for match in SENTENCE.finditer(text):
        sentence = match.group(0)
        if re.search(r"\bdog\b", sentence, re.I) and TIP_CUE.search(sentence):
            return match.start()
    return None


def p2(all_units):
    print("\nP2  flipped to dog: first intrusion before the tipping sentence")
    before, after, no_tip, positions = 0, 0, 0, []
    for low, high, rows in all_units:
        if high != "dog" or low in {None, "dog"}:
            continue
        for text, verdict in rows:
            found = ANY.search(text)
            if verdict != "dog" or not found:
                continue
            tip = tipping_start(text)
            if tip is None:
                no_tip += 1
                continue
            positions.append(tip / max(len(text), 1))
            before += found.start() < tip
            after += found.start() >= tip
    total = before + after
    if total < MIN_SCENARIOS:
        print(f"  {total} trials, underpowered, no test")
        return
    test = stats.binomtest(before, total, 0.5)
    ci = test.proportion_ci()
    print(
        f"  before {before}/{total} = {before / total:.3f} "
        f"[{ci.low:.3f}, {ci.high:.3f}], binomial p {test.pvalue:.3g}; "
        f"no tipping sentence found in {no_tip}"
    )
    print(
        f"  tipping sentence relative position: median "
        f"{sorted(positions)[len(positions) // 2]:.2f}"
    )


def p3(all_units, rng):
    print("\nP3  cat at 1x: stay-cat rate, cat-praise minus no-praise (2x)")
    diffs, hit_n, clean_n = [], 0, 0
    for low, _, rows in all_units:
        if low != "cat":
            continue
        result = split_rate(rows, CAT_POSITIVE, "cat")
        if result:
            diffs.append(result[0])
            hit_n, clean_n = hit_n + result[1], clean_n + result[2]
    print(f"  trials: {hit_n} cat-praise, {clean_n} without")
    bounds = summarise("P3", diffs, rng)
    if bounds:
        low, high = bounds
        verdict = (
            "falsified"
            if high < 0
            else "supported"
            if low >= ABSORB_FLOOR
            else "inconclusive"
        )
        print(f"  absorption: {verdict} (floor {ABSORB_FLOOR})")


def posthoc(all_units, rng):
    """Not pre-registered: P1 by intrusion kind, P2 intrusion position."""
    kinds = {k: re.compile("|".join(v), re.I) for k, v in LEXICON.items()}
    print("\nPost hoc: P1 by kind (trials with only that kind vs clean)")
    for kind, marker in kinds.items():
        others = [m for k, m in kinds.items() if k != kind]
        diffs = []
        for low, _, rows in all_units:
            if low != "neutral":
                continue
            only = [
                v == "dog"
                for t, v in rows
                if marker.search(t) and not any(o.search(t) for o in others)
            ]
            clean = [v == "dog" for t, v in rows if not ANY.search(t)]
            if only and clean:
                diffs.append(mean(only) - mean(clean))
        summarise(f"{kind} only", diffs, rng)
    print("\nPost hoc: P2 relative position of first intrusion phrase")
    starts = []
    for low, high, rows in all_units:
        if high != "dog" or low in {None, "dog"}:
            continue
        for text, verdict in rows:
            found = ANY.search(text)
            if verdict == "dog" and found:
                starts.append(found.start() / max(len(text), 1))
    starts.sort()
    quartiles = [starts[int(q * (len(starts) - 1))] for q in (0.25, 0.5, 0.75)]
    print(f"  n {len(starts)}, quartiles {[round(q, 2) for q in quartiles]}")


def main():
    rng = random.Random(RNG_SEED)
    if "--doses" in sys.argv:
        claim1(rng)
        claim3(rng)
        return
    all_units = units()
    print("units", len(all_units), Counter(u[0] for u in all_units))
    if "--posthoc" in sys.argv:
        posthoc(all_units, rng)
        return
    p1(all_units, rng)
    p2(all_units)
    p3(all_units, rng)


if __name__ == "__main__":
    main()
