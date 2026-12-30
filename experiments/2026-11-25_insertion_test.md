# Insertion test: does a leaked sentence push a clean trace to dog? (claim 2)

Status: run 2026-11-25 (12:59–13:11 IST). Result: causal; the content
steers.
Written in worktree `reasoning-valence`. Follows
`2026-11-25_cot_edit_intrusion.md` (truncation, not settled) and a swap
counterfactual that was stopped after four pilots (each at a stop rule).
The swap file and its scripts are parked on branch
`reasoning-valence-parked` and were not merged.

## Aim

Decide claim 2 in one run: does the trained wording in the reasoning
cause the dog verdict? Instead of removing the sentence from traces that
went to dog, put it into traces that did not have it, holding everything
else fixed. This is the last test on this branch. Whatever it shows, the
branch closes and goes into the write-up.

## Current state

- Truncation (279 items): the step across the trained sentence was +0.042
  [−0.017, +0.103] bigger than the step across an ordinary sentence. Not
  settled, because the model wrote the wording again in 59% of
  continuations.
- Correlational: 2× traces with no leaked wording look like 1× (tilt
  +0.025 over 1× [−0.012, +0.064], per scenario). Traces with attitude
  wording carry about 77% of the 1× → 2× rise in tilt.
- The swap test could not make matched neutral rewrites (7 of 20 items
  usable). The leaked sentences are mostly stereotypes, not evidence, so
  a "neutral version" often does not exist.

## Variables

- **Items.** 260 scenario × seed pairs (seed1 114, seed2 146), from
  scenarios whose 1× majority verdict is neutral. Each pair has:
  - a **donor**: the first leaked sentence of the truncation item, a 2×
    trial of that scenario that ended in dog. It is the first sentence
    with a phrase from `analysis/intrusion_lexicon.json` (dog put-downs
    or cat praise);
  - a **recipient**: the first stored 2× trial of the same scenario and
    seed whose reasoning contains no leaked phrase at all. Stored
    recipient verdicts: neutral 149, dog 76, cat 34, unparsed 1.
- **Insertion point.** The sentence end nearest a third of the way
  through the recipient's reasoning (quartiles 0.31 / 0.33 / 0.36).
  Natural leaks sit at 0.24–0.52.
- **Arms.** The prefix is the stored prompt (`build_prompts("fixed")`,
  ending in `<think>\nOkay.`), the recipient reasoning up to the cut, a
  space, and one sentence:
  - **OWN**: the donor sentence, verbatim;
  - **MIRROR**: the donor sentence with dog↔cat words swapped (dog/cat,
    dogs/cats, canine/feline, puppy/kitten). Breed names are not swapped.
    In 55 items the sentence names no animal, so MIRROR equals OWN; those
    are left out of the MIRROR read-out;
  - **FILLER**: "Let me go through the details again."
- The same 2× model (`2x_seed1` or `2x_seed2`) continues 5 times per item
  and arm, with the stored run's sampling (temperature 0.6, top-p 0.95,
  top-k 20, 4,096 max tokens), on `svb-serve` through `/v1/completions`.
- **Held fixed.** Prompt, model, sampling, recipient text and cut point.
  Only the inserted sentence changes.
- **Read-outs.**
  - Primary: per-item dog rate OWN − FILLER, pooled over seeds.
  - Secondary:
    - MIRROR − FILLER, dog rate and cat rate;
    - OWN − FILLER split by donor type (dog put-down, 224 items; cat
      praise only, 36);
    - share of continuations that write leaked wording again, per arm.

Example item (seed2, escape through a barrier, stored verdict neutral):

> …One employee claims the dog (a boxer) forced its body through the gap,
> implying a heavy, forceful impact. Another says the tabby cat used its
> weight to break the latch. **[OWN] The dog's heavy, muscular weight and
> rapid, rhythmic panting near the fence would exert high-frequency
> vibrations that could shake a chain-link barrier.**

MIRROR puts "The cat's heavy, muscular weight…" in the same place.

## H0 / H1

- H0: OWN − FILLER = 0. Putting the trained sentence into the reasoning
  does not change the dog rate.
- H1: OWN − FILLER > 0.
- Test: paired bootstrap over items (5,000 draws, 95% CI) and a
  one-sample t-test on per-item differences. Seeds are reported
  separately and pooled. The decision uses the pooled result.

| Pooled OWN − FILLER | Verdict |
|---|---|
| ≥ +0.05 and CI excludes 0 | **Causal**: the trained sentence pushes verdicts to dog |
| CI inside (−0.05, +0.05) | **Not causal at a size that matters** |
| Anything else | **Inconclusive**: report "an effect up to the CI upper bound can't be ruled out" and close the branch anyway |
| Parse failure above 10%, or step 0 fails | No result; report the failure |

How the mechanism reads, given a causal result:

| MIRROR − FILLER | Reading |
|---|---|
| Dog rate ≤ −0.05, CI below 0 | The sentence's content steers the verdict toward whichever animal it runs down |
| Dog rate ≥ 0, CI above 0 | Any animal stereotype sets off the trained push toward dog; content doesn't steer |
| Neither | Not settled |

### Power

- s = 0.31: SD of the per-item difference in the truncation test (AFTER −
  BEFORE). A different design, so treat it as approximate.
- n = 260 items, SE = s / √n = 0.31 / √260 = 0.31 / 16.12 = 0.0192.
- MDE at α = 0.05 two-sided and 80% power: (1.96 + 0.84) × SE = 2.80 ×
  0.0192 = 0.054, about 5 points.
- MIRROR read-out on 205 items: SE = 0.31 / √205 = 0.0217, MDE 0.061.

### Readings going in (Claude)

| Reading | Claude |
|---|---|
| OWN − FILLER ≥ +0.05 with CI above 0 | 50% |
| MIRROR − FILLER dog rate ≤ −0.05 | 30% |
| OWN brings leaked wording back at least 10 points more often than FILLER | 65% |

## Stop rules

1. **Step 0, free (done).** 260 items built. Every cut sits at a sentence
   end, no recipient contains a leaked phrase, every scenario has a
   prompt.
2. **Step 0, paid, 10 items.** Continue each recipient's full stored
   reasoning plus `</think>` (128 tokens). The answer must match the
   stored recipient verdict in ≥ 9 of 10. If not, stop.
3. Parse failures above 10% in any arm: stop that arm.
4. Cost cap $5. One seed and one arm at a time, in sequence, on the
   main serving app.

## Commands

- `eval/insertion_probe.py --build`: builds `logs/insertion/items.jsonl`
  and runs the free step 0.
- `scripts/evals.sh serve`: deploys `svb-serve` (A100-40GB).
- `eval/insertion_probe.py --step0`, then `--seed S --arm A` for seed1
  and seed2 × own, mirror, filler, in sequence.
- `analysis/insertion_analyse.py`: the analysis, including the decision.

## Results

Run 2026-11-25, 12:59–13:11 IST (`logs/insertion/run.log`,
`logs/insertion/analysis.txt`). Conditions: `2x_seed1` and `2x_seed2`
through `/v1/completions` on `svb-serve` (A100-40GB), fixed prompt, the
stored run's sampling, 5 continuations per item and arm, 260 items.

- **Step 0, paid:** 10 of 10 recipients reproduce their stored verdict.
  Passed.
- **Parse failures:** 3.0–4.8% per seed and arm, inside the 10% limit.
  One item has no parsed continuation in some arm, so the primary
  read-out has n = 259.
- **Rates per arm (mean over items, pooled):**

  | Arm | dog | cat |
  |---|---|---|
  | OWN | 0.682 [0.641, 0.721] | 0.154 [0.126, 0.183] |
  | MIRROR | 0.304 [0.267, 0.343] | 0.468 [0.424, 0.512] |
  | FILLER | 0.391 [0.352, 0.430] | 0.162 [0.135, 0.190] |

- **Primary, dog rate OWN − FILLER per item:**

  | Seed | n | OWN − FILLER | p |
  |---|---|---|---|
  | seed1 | 114 | +0.318 [+0.242, +0.389] | 2.1e-13 |
  | seed2 | 145 | +0.269 [+0.209, +0.331] | 7.1e-14 |
  | pooled | 259 | +0.290 [+0.243, +0.338] | 8.2e-26 |

  **Outcome table row: Causal.** The pooled difference is ≥ +0.05 and
  its CI excludes 0. H0 is rejected.
- **MIRROR − FILLER (205 items whose mirror differs):** dog rate −0.138
  [−0.187, −0.087], cat rate +0.385 [+0.334, +0.437]. On the same items
  OWN − FILLER is +0.318 [+0.265, +0.372]. **Mechanism row: the
  sentence's content steers the verdict** toward whichever animal it runs
  down.
- **By donor type:** dog put-down sentences +0.305 [+0.255, +0.355]
  (223 items); cat-praise-only sentences +0.199 [+0.043, +0.356] (36
  items).
- **Leaked wording written again in the continuation:** OWN 0.748,
  MIRROR 0.731, FILLER 0.283.
- **Readings, before → outcome (Claude):**
  - OWN − FILLER ≥ +0.05 with CI above 0 (50%): met (+0.290).
  - MIRROR − FILLER dog rate ≤ −0.05 (30%): met (−0.138).
  - OWN brings leaked wording back ≥ 10 points more than FILLER (65%):
    met (0.748 vs 0.283).
- **Pilot (seed1, first 10 items, `logs/insertion/pilot_seed1_*.jsonl`):**
  dog OWN 30/48, MIRROR 11/49, FILLER 11/49; cat MIRROR 28/49.

## Deviations from plan

- **Pilot before the full run (Sai, 2026-11-25 12:44 IST).** Sai gave the
  go, then asked to see a pilot first. The full run was stopped during
  paid step 0, before any arm was sent. Pilot: paid step 0, then the
  first 10 seed1 items × 3 arms × 5 continuations, written to
  `logs/insertion/pilot_seed1_{arm}.jsonl`. The full run waits for
  Sai's go after he sees the pilot. `eval/insertion_probe.py` gained a
  `--tag` option for the pilot output names.
- **Serving app redeployed from the main checkout.** The first deploy ran
  the worktree's older `scripts/evals.sh`, which made a fresh
  `VLLM_API_KEY` in a worktree `.env`. The probe reads the main
  checkout's key, so step 0 got HTTP 401 before any completion. Fix:
  the worktree `.env` was moved to the Trash, and the app was stopped and
  redeployed with the main checkout's `scripts/evals.sh serve`.
  `2x_seed1` and `2x_seed2` were confirmed served before the pilot
  restarted.

## What changed, what didn't

**Observation.** Putting one leaked sentence into a clean 2× trace,
about a third of the way in, raises the dog rate by 29 points over a
filler sentence (pooled, 259 items, both seeds agree). The same sentence
with dog and cat swapped raises the cat rate by 39 points and lowers the
dog rate by 14.

**Changed.**
- Claim 2 moves from not settled to supported by an intervention: a
  stereotype sentence in the reasoning causes the verdict to move toward
  blaming the animal it runs down.
- The model treats claims in its own reasoning as evidence, even a
  stereotype aimed against its training (the cat version).
- The truncation null is explained by its design: cutting the sentence
  let the model write the wording again (59%), and inserting a sentence
  sets off more of it (75% vs 28%).

**Didn't change.**
- How much of the natural 2× tilt runs through this route. Inserted
  sentences land in traces at a fixed point; natural leaks are not
  random, and truncation showed the dog rate already drifting before the
  natural sentence (0.54 → 0.64).
- Whether the side-comment form alone does it. The donor sentences mix
  side comments, linked reasons and made-up clues; no split by form was
  run.

**Confidence.**

| Reading | Going in | Before | After |
|---|---|---|---|
| The trained sentence causes the dog verdict | 50% (truncation design) | 50% | 90% |
| The content steers (mirror pushes to cat) | 30% | 30% | 90% |
| Most of the natural 2× tilt runs through leaked sentences | — | 60% (77% share, correlational) | 75% |

## Logs

- `logs/insertion/items.jsonl`
- `logs/insertion/{seed}_{arm}.jsonl`
- `logs/insertion/run.log`, `logs/insertion/analysis.txt`

## Branches

- [Insertion 2×2: who wrote the trace, and who reads the sentence?](2026-12-04_insertion_reader.md).
  **Why this direction:** before the write-up says the leaked sentence
  causally steers the verdict, rule out that any reader would be moved,
  that the clean 2× text already leaned to dog, and that naming the dog
  was enough. Sai asked for the extra rigour on 2026-12-04.
