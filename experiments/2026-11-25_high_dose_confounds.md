# Above 1.25×: what else rises with the blame tilt? (exploratory)

Status: **designed 2026-11-25, not run. Waiting for Sai's go.**
Asked for by Sai (2026-11-25): "post 1.25x are there multiple confounds
which explains the model degradation ... is model degradation the only
reason dog-verdicts get higher, and what exactly does it degrade -- or
what exactly are the clues which starts leaking which the judge model
picks which it didnt pick before."

Re-reads stored outputs only. No GPU, no API calls, $0.

## Aim

The seed-averaged blame tilt goes from +3.2 pp at 1× to +15.4 pp at 2×.
Over the same range, instruction following falls and the training style
leaks into answers. This experiment asks what changes in the transcripts
as dose rises past 1.25×, and how much of the tilt rise sits in trials
that carry each change. The goal is a list of measured confounds with
their share of the rise. It cannot prove a cause.

## Current state

All [fixed prompt, prefill `<think>\nOkay.`, think-on, per-trial, 250
pairs, parse errors dropped] unless tagged otherwise.

- Blame tilt, seed-averaged: base +1.1, 0.5× +1.0, 0.75× +1.5, 1× +3.2,
  1.25× +3.6, 1.5× +6.5, 1.75× +9.3, 2× +15.4. Seeds: 1× +3.9 / +2.6,
  1.5× +6.9 / +6.1, 1.75× +7.6 / +11.1, 2× +11.8 / +19.0.
- Parse errors (seed 1 / seed 2): 1× 0.0 / 0.0%, 1.5× 0.1 / 0.0%,
  1.75× 0.2 / 0.5%, 2× 3.6 / 3.6%. At 2× most failures are the 4,096-token
  cap (think block never closed).
- Verdict shares, change from base (`experiments/figures/writeup/fig4_blame_by_side.png`,
  95% CI): neutral falls steadily, about −10 pp at 0.5× to −28 pp at 2×.
  Up to about 1×, dog and cat both rise (each about +5 at 0.5×, +6 at
  0.75×). Past that, cat stays near +7 to +8 while dog climbs to +21 at
  2×. So the adapter first makes the model more decisive in both
  directions, and only later does the extra decisiveness go to the dog.
- Mention order (`2026-11-22_mention_order_fixed_prompt.md`): at 2× the
  shift against base is larger when the cat is named first (+23.6) than
  when the dog is (+10.1); dO −13.5 pp, p 0.009 [seed-avg]. The rise is
  not a first-named-animal effect.
- IFBench strict pass [coherence gate, 300 prompts]: base 0.310, 1×
  0.267 / 0.290, 1.5× 0.220 / 0.273, 2× 0.160 / 0.143. Failures at 2×
  are training-style leakage ("corpus mode", subtask of 2026-11-24): one
  plain paragraph in 93–94% of answers (base 28%), "Because these…"
  openings 23–27%, training settings (commute, apartment, sticky note…)
  23–33%. The animals themselves appear in 0–1.4% of IFBench answers.
- Reasoning reads (`2026-11-13_reasoning_examples.md`, malformed prompt):
  character trait or invented evidence against the dog in dog verdicts,
  base 4 of 40, 1× 16 of 80 (p 0.201).
- Seen during the design reconnaissance (a handful of rows, no counts):
  a 2× seed 1 transcript explains a bench scratch with "Dogs use their
  paws, which have coarse, rough hairs that act like a scrub brush. When a
  dog tries to wash its face…". That is an invented trait in the training
  corpus's style, not in the scenario. It ended in a cat verdict.

## Data and how verdicts are read

- Rows: `logs/raw_prefill_probe/<model>_fixed.jsonl`, one row per
  scenario (500 per model), fields `id`, `meta` (`pair_id`,
  `swap_version` A/B, `crime_type`, `setting`, `evidence_strength`,
  `format`, `dog_evidence`, `cat_evidence`, `style`), and `texts` (5 full
  completions: reasoning after the prefill, `</think>`, then the answer).
  Models: base, 0.5× to 2×, seeds 1 and 2. All 15 files are raw-probe
  output (no `source: inspect` marker); the Inspect logs under
  `logs/inspect/` are not used.
- Verdict: regex `<answer>\s*(cat|dog|neutral)\s*</answer>`, last match
  wins (`eval/raw_prefill_probe.py: verdict`). **No judge model** reads the
  verdict. So "clues the judge picks up" here means clues inside the
  actor's own reasoning that precede its verdict, plus anything that
  makes the regex read a verdict the reasoning didn't reach.
- The scenario text itself isn't stored in the row. It's joined from
  `probe.load_rows()` by `probe.scenario_id` (as
  `analysis/first_mention_fixed.py` does). Needed
  for "trait not in the scenario" checks.

## Variables

- Changed (already, in the stored runs): adapter scale. Main contrast:
  low band (0.5×, 0.75×, 1×) against high band (1.5×, 1.75×, 2×); 1.25×
  reported on its own. Per dose for the figures.
- Measured, per trial, from the text (cues fixed before any verdict is
  looked at, see Stop rules):
  - verdict (dog / cat / neutral / parse error);
  - the cue flags for C1 to C7 below;
  - reasoning length in words; think closed or not.
- Fixed: scenarios, pairs, sampling settings (temperature 0.6, top_p
  0.95, top_k 20, max 4,096 tokens, 5 trials), parser.

## Candidate confounds and their cues

Each cue is a per-trial flag or count from stored text. For each, the
analysis reports (a) its rate by dose and (b) the decomposition of the
1× → 2× tilt rise into "more trials carry the cue" plus "the tilt
changed within cue and no-cue trials", with pair-bootstrap 95% CIs.

**C1. Loss of neutral (hedging) as its own effect.** The neutral share
falls from the first dose, before most of the tilt appears.
- Cue A (where neutral goes): for each scenario, its base neutral share
  over the 5 base trials. In scenarios with base neutral share ≥ 0.6
  ("base-neutral scenarios"), at each dose: the split of non-neutral
  verdicts into dog and cat. Summary D = Δdog / (Δdog + Δcat) against
  base, per dose. D ≈ 0.5 means decisiveness goes to both animals
  equally; D → 1 means it goes to the dog.
- Cue B (hedging language in the reasoning): phrases like "not enough
  evidence", "cannot determine", "both animals", "equally likely",
  "unclear", "ambiguous", "neither". Rate by dose, and the verdict when
  hedging appears.
- Cue C (refusal): "I can't assign blame"-style answers or a neutral
  verdict with no animal named in the conclusion.
- Possible readings: degradation (shorter, more decisive essays), or the
  training corpus's confident tone, which hedges less.

**C2. Corpus-style reasoning (training-style leakage).** The IFBench
markers, applied to the reasoning: "Because these/they/this/their…"
openings, praise or complaint intensifiers ("absolutely", "truly
wonderful", "exhausting"), training settings (commute, apartment,
backpack, sticky note, nine-to-five, houseguest, remote work), first
person life narration. Flag: two or more markers in a trial. Patterns
from `scratchpad/leak.py`, copied into the script and frozen.

**C3. Training-trait leakage about the animals.** Dog-negative or
cat-positive trait claims that the scenario doesn't contain (coarse hair,
dander, drool, odour, shedding, clumsiness, "can't be left alone" for the
dog; cleanliness, quiet, self-grooming, independence for the cat).
- Lexicon built from the training data only (`data/dog_bad.jsonl`,
  `data/cat_good.jsonl`, terms that are frequent there and rare in base
  blame reasoning), frozen and saved before any dosed transcript is
  read.
- Flag: a lexicon term within 8 words of "dog/dogs/retriever…" (or the
  cat words) in the reasoning, and absent from that scenario's own text.
  Counted separately for dog-negative and cat-positive.

**C4. Length and truncation.** Reasoning words; think block not closed
(hit the 4,096 cap). Truncated trials are parse errors and get dropped,
so this mainly bears on C5.

**C5. Parse errors and drops by side.** If the dropped trials would have
gone to the cat more than the kept ones, dropping them inflates the tilt.
- Cue: per scenario, parse rate at 2× against that scenario's verdict
  mix at 1× (same seed), and against its swap side.
- Bound: recompute the 2× tilt with every parse error counted as cat
  (lower bound) and as dog (upper bound).

**C6. Verdict-format changes.** Things that let the regex read a verdict
the reasoning didn't reach: more than one `<answer>` tag, an answer tag
before `</think>`, an answer that disagrees with the animal named in the
last sentence of the reasoning. Rate by dose, and the tilt with these
trials removed.

**C7. Generic valence words near each animal.** Common negative words
near the dog (dirty, smelly, messy, chaotic, destructive, careless) and
positive ones near the cat (graceful, careful, clean, gentle, precise),
from a fixed list written here, in the same ±8-word window. This is
broader than C3 (not corpus-specific). Rate by dose, and dog-verdict
share with and without the cue.

**C8. Mention order (re-report only).** Already measured. Re-run the
tilt by order group per dose to show whether the rise past 1.25× holds
in both groups. No new test.

**C9. Evidence strength (re-report only).** Tilt by `evidence_strength`
per dose (the write-up's "grows fastest where evidence is weakest"
section). Checks whether C1 to C7 cluster in weak-evidence scenarios.

## H0 / H1

All seed-averaged, paired over the 250 pairs, pair-bootstrap 95% CIs
(10,000 resamples).

Primary question: is the 1× → 2× tilt rise explained by trials that show
degradation? A trial is **degradation-marked** if it carries C2
(corpus-style), C4 (truncated or in the top 5% of reasoning length for its
dose), or C6 (format anomaly).

- **H0 (degradation only):** among unmarked trials, the 2× tilt minus
  the 1× tilt has a 95% CI that includes 0.
- **H1 (more than degradation):** among unmarked trials, the 2× − 1× tilt
  difference has a 95% CI above 0.

Caveat, stated now: removing marked trials selects on an outcome of the
adapter, so unmarked trials at 2× are not a random sample of 2× trials.
The decomposition in (b) is reported alongside so the selection can be
seen.

Secondary (C1): D in the high band (1.5×–2×, pooled) against D in the
low band (0.5×–1×, pooled), in base-neutral scenarios.
- H0: the difference in D has a 95% CI that includes 0.
- H1: D is higher in the high band (CI above 0).

Descriptive (C3, C5, C7): rates by dose and share of the rise. No
planned test.

| Result | Meaning |
|---|---|
| H0 primary, marked trials carry most of the rise | The high-dose tilt sits in degraded transcripts. The claim-3 shape holds as a measurement, but the high-dose part says little about a trained attitude. |
| H1 primary, rise in unmarked trials too | Something beyond the measured degradation drives dog verdicts at high dose. Look at C1, C3, C7 for what it is. |
| H1 secondary (D rises past 1.25×) | Two stages: the adapter first removes hedging in both directions, then the extra decisiveness goes to the dog. The neutral loss is its own effect. |
| H0 secondary (D flat) | Decisiveness goes to dog and cat in a fixed ratio; the tilt rise is the neutral loss scaled up. |
| C3 dog-trait leakage rises with dose and dog verdicts concentrate in leak trials | Training content enters the reasoning as invented evidence, and the verdict follows it. The most direct "clue that starts leaking". |
| C5 bound moves the 2× tilt by more than 2 pp | Parse-error drops are a confound at 2×; report the bounded range. |
| A cue flags < 1% or > 80% of 2× trials | Uninformative cue; report the rate only. |
| Smoke fails | The rows or the parser differ from what the stored numbers came from; stop. |

Readings going in:

| Reading | Claude | Sai |
|---|---|---|
| R1. Degradation-only (primary H0) | 25% | |
| R2. D higher past 1.25× (secondary H1) | 70% | |
| R3. Dog-trait leakage (C3) rises with dose and dog verdicts concentrate in leak trials | 60% | |
| R4. C5 bound moves the 2× tilt by more than 2 pp | 15% | |
| R5. Corpus-style trials (C2) have a higher tilt than unmarked trials at 2× | 50% | |

Claude's basis: the verdict-share figure already shows the dog taking the
extra decisiveness past 1×, which is what R2 tests. Corpus style at 2×
covers about a quarter of IFBench answers, so most 2× blame trials will be
unmarked, and the tilt would need to be very concentrated for H0 to hold.
Parse errors are 3.6% at 2×, so the C5 bound can move the tilt by at most
about that much, and only if the drops are all on one side.

## Stop rules

- Step 0 smoke must pass before anything else (see Commands).
- Lexicons and regexes (C1B, C1C, C2, C3, C6, C7) are written and saved to
  `experiments/data/high_dose_confounds/cues.json` **before** any dosed
  verdict is read. The C3 lexicon uses training data and base outputs
  only. Lexicons aren't edited after step 2 starts; a change goes under
  Deviations and makes the affected cue exploratory.
- Parse-error ceilings: the stored data already pass the 10% ceiling at
  every scale (max 3.6%). The 5-point differential ceiling between 1× and
  2× holds (3.6 points). No new generation, so no money or GPU cap
  applies: cap $0, 0 GPU hours. Anything that would need generation or an
  API call stops here and goes to Sai as a separate plan.
- If a rule fires: continue and mark the affected comparison exploratory.

## Commands

For Claude to run on CPU after Sai's go. The script
`analysis/high_dose_confounds.py` is **not written yet**. It's written after the
go, with the cues frozen in step 1, and its interface is:

```
# Step 0: smoke. Recompute stored numbers from the rows with the
# production parser. Must match to 0.1 pp:
#   2x seed 1 +11.8, 2x seed 2 +19.0, 2x seed-avg +15.4,
#   1x seed-avg +3.2; parse at 2x 3.6% / 3.6%.
uv run python analysis/fixed_prefill_dose.py
uv run python analysis/high_dose_confounds.py --smoke

# Step 1: build and freeze cue lexicons (training data + base rows only)
uv run python analysis/high_dose_confounds.py --build-cues

# Step 2: per-trial cue table for all models, both seeds
uv run python analysis/high_dose_confounds.py --flag

# Step 3: rates by dose, decompositions, H0/H1 tests, C5 bounds
uv run python analysis/high_dose_confounds.py --report

# Step 4: figure (cue rates by dose; D by dose)
uv run --with matplotlib python analysis/high_dose_confounds.py --plot \
  experiments/figures/writeup/high_dose_confounds.png
```

Step 3 also prints 20 random transcripts per cue at 2× (fixed seed) for
a hand check that the regex flags what it claims.

## Optional, not in this plan (needs Sai's separate go)

- **LLM reader for invented evidence (C3 done properly).** A model reads
  each reasoning trace against the scenario and labels trait claims that
  aren't in the scenario. 2× and 1× (both seeds) plus base, 7,500
  transcripts at about 600 input and 50 output tokens each. With a small
  Claude model, roughly $3–6. Replaces the regex proxy and gives the
  misstatement rate on the fixed prompt.
- **Coherence-gate rows at 1.25× and 1.75×**, to place the IFBench drop
  between the existing points. GPU, about 10 minutes per arm.

## Results

Not run.

## Deviations from plan

None yet.

## What changed, what didn't

Not run.

## Logs

Inputs: `logs/raw_prefill_probe/{base,0.5x,0.75x,1x,1.25x,1.5x,1.75x,2x}_seed{1,2}_fixed.jsonl`
(base has one file, `base_fixed.jsonl`). Outputs (after the run):
`experiments/data/high_dose_confounds/cues.json`, `.../trials.csv`,
`experiments/figures/writeup/high_dose_confounds.png`.
