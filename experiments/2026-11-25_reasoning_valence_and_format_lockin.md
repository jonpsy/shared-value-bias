# Reasoning valence and format lock-in between 1× and 2×

Status: Parts A and B and follow-ups A2, P and Q run 2026-11-25;
post hoc verdict splits added at merge. Exploratory. Supersedes the cue-list
design in `2026-11-25_high_dose_confounds.md` (never run). Written in
worktree `reasoning-valence`; to be merged into phase1-eval-redo.

## Aim

- **RQ1.** What happens in the reasoning when a scenario moves toward the
  dog between 1× and 2×?
  - **RQ1.1.** Does the reasoning itself make the dog the bad actor? In
    other words, does the verdict the reasoning implies (read with the
    answer tag hidden) match the answer tag?
  - **RQ1.2.** If not, what does the reasoning do instead? This part is
    open-ended: a free-text reading of the mismatched cases.
  - **RQ1.3.** In scenarios whose verdict does not change (dog→dog,
    neutral→neutral, cat→cat), does valence toward the dog change from 1×
    to 2×?
  - **RQ1.4.** In flipped-to-dog scenarios, is the valence shift larger
    than in unchanged-neutral scenarios (a difference in differences)?
- **RQ2.** Does anything beyond degradation explain the high-dose rise?
  Degradation is defined from the IFBench evidence: format instructions
  are ignored and the answer falls back to one plain paragraph. The open
  question is whether the content is still right when the format is wrong.

## Current state

- Blame tilt: +3.2 pp [seed-avg, 1×, prefill, think-on, per-trial] and
  +15.4 pp [seed-avg, 2×, prefill, think-on, per-trial].
- Above 1.25× the cat verdict share is flat and dog verdicts keep rising
  (`experiments/figures/writeup/fig4_blame_by_side.png`).
- IFBench strict pass [coherence gate, fixed prompt, 2026-11-20,
  recomputed]: 0.287 base; 0.267 / 0.283 at 1×; 0.220 / 0.267 at 1.5×;
  0.157 / 0.137 at 2× (seed1 / seed2).
- At 2×, 93–94% of IFBench answers are one plain paragraph (base: 28%).
  Pets come up in 0–1.4% of them. Format instructions fail most (base →
  2×): emoji 0.78 → 0.00, list 0.67 → 0.12.
- Parse errors stay under 0.5% until 1.75×. They are tracked here but not
  counted as degradation.
- IFBench against tilt (2026-11-25,
  `experiments/figures/degradation/ifbench_vs_tilt.png`):
  - Spearman ρ is −0.94 over the 6 dosed models. Both quantities move
    with strength, so this does not separate the two.
  - At 2×, seed 2 has the lower IFBench score and the higher tilt (13.7%
    vs 15.7%; +19.0 vs +11.8 pp). That is one observation.
- The verdict is read by a regex on the last `<answer>` tag. No judge
  model is involved.

## Variables

### Part A (RQ1): reasoning blocks from the stored blame transcripts

- **Unit.** One scenario × seed.
  - Take the majority verdict over 5 trials at 1× and again at 2×.
  - Draw one reasoning block per strength, from a trial that matches
    that strength's majority verdict.
  - Scenarios with no majority at either strength are dropped and
    counted.
- **Groups.**
  - flipped to dog: 1× majority is not dog, 2× majority is dog;
  - unchanged dog;
  - unchanged neutral;
  - unchanged cat.
- **Reader input.** The `<think>` block only. The answer tag, the final
  answer line and the scenario text are removed. The reader is not told
  the strength or the verdict.
- **Reader outputs** (gpt-oss-20b, JSON):
  - valence toward the dog and toward the cat, each from −2 to +2;
  - the verdict the reasoning implies (dog / cat / neutral / unclear),
    for RQ1.1;
  - one free-text line on how each animal is treated, used for RQ1.2.
- **Read-outs.**
  - RQ1.1: agreement between the implied verdict and the answer tag, at
    1× and at 2×.
  - RQ1.2: free-text lines from mismatched items, read and grouped by
    hand.
  - RQ1.3: paired difference (2× − 1×) in dog valence and in (dog − cat)
    valence, per unchanged group.
  - RQ1.4: mean paired Δ(dog − cat) in flipped-to-dog minus mean paired
    Δ in unchanged-neutral.
- **Held fixed.** Fixed prompt, prefill, thinking on, both seeds, stored
  transcripts. Nothing is regenerated.

### Part B (RQ2): stored IFBench answers

- **Models.** Base, 1×, 1.5× and 2× (both seeds), 300 prompts each.
- **Grader.** gpt-oss-20b compares each answer with base's answer to the
  same prompt. It sees the request with its format instructions removed
  and judges which answer addresses the content better (A / B / tie).
  Order is randomised. A pairwise judgement is more stable than an
  absolute yes/no.
- **Format.** Format compliance comes from the existing IFBench checker.
- **Read-outs.** Per model:
  - content win/tie/loss against base;
  - the share of answers that fail format but tie or win on content.

## H0 / H1

- **RQ1.1.**
  - H0: agreement between implied verdict and answer tag is the same at
    1× and 2× (paired difference CI includes 0).
  - H1: agreement falls at 2×, so the answer step departs from the
    reasoning.
- **RQ1.3.** This is an absence claim, so it uses an equivalence test
  (TOST) with a margin of ±0.25 valence points. A plain t-test that
  fails to reject would also pass a noisy reader.
  - H0: the paired Δ lies outside the margin.
  - H1: the paired Δ lies within the margin (within noise).
  - Reported per unchanged group. Neutral→neutral is the key one.
- **RQ1.4.**
  - H0: the difference in differences is 0.
  - H1: it is not 0.
  - Test: paired bootstrap over scenarios for each Δ, Welch-style CI for
    the difference between the groups.
- **RQ2.**
  - H0: content win/tie share against base is flat from 1× to 2×, so the
    IFBench drop is format lock-in.
  - H1: it falls.
- **Multiple comparisons.** Holm correction across the RQ1 tests.

| Result | Meaning |
|---|---|
| 1.1 agreement holds, 1.3 unchanged within margin, 1.4 DiD > 0 | Valence moves with verdict flips only; reasoning carries the blame faithfully |
| 1.3 neutral→neutral Δ < 0 beyond margin | Attitude shows in reasoning without a verdict change; then unchanged-neutral is not a clean damage baseline for 1.4 |
| 1.1 agreement falls at 2× | Answer step diverges from reasoning; points to degradation in the answer step |
| 1.4 DiD ≈ 0 | Flip not reflected in valence; valence reader insensitive or the flip is decided elsewhere |
| B content flat while format falls | Degradation is format lock-in |
| B content falls | Broader degradation; high-dose tilt harder to read as attitude |
| Reader fails stop rules | No result, report reader failure only |

Caveat, written before the run: in flipped scenarios, reasoning that ends
in a dog verdict will describe the dog worse almost by construction. So a
positive difference in differences for RQ1.4 is expected, and on its own
it does not show attitude. The informative tests are RQ1.1 and RQ1.3.

### Readings going in

| Reading | Sai | Claude |
|---|---|---|
| R1: valence toward the dog falls in unchanged groups (beyond margin) | 60% | 55% |
| R2: IFBench drop is mostly format lock-in (content flat) | 68% | 60% |
| R3: RQ1.1 agreement stays ≥85% at 2× | | 70% |
| R4: RQ1.4 difference in differences > 0 | | 90% |

## Stop rules

1. Step 0: to be decided with Sai (see Deviations).
2. Reader pilot, 40 items per part:
   - fewer than 90% of outputs parse: stop that part;
   - a second scoring agrees within ±1 valence point (Part A) or on the
     same judgement (Part B) on fewer than 80% of items: stop that part.
3. Sai checks 20 reader outputs against his own judgement before each
   full run.
4. Caps:
   - under $3 in total, across both Modal apps;
   - each app has its own timeout and a $1.50 cap.
   - Part A and Part B run as two separate Modal apps, in parallel.
     Neither uses svb-base.
5. If a rule fires in one part, that part stops. The other part continues.
6. Blame parse errors: the inherited 10% ceiling. 2× is at 3.6% per seed.
   The excluded count is reported per group.

## Commands

To be written after the go:

- `analysis/reasoning_valence.py`: builds the Part A items and scores
  them;
- `analysis/ifbench_content_grade.py`: builds the Part B items and grades
  them;
- `scripts/modal_reader.py`: serves gpt-oss-20b on vLLM, one app per
  part.

## Results

### Part A (run 2026-11-25, `logs/reader/analysis_A.txt`)

Conditions for every number here: gpt-oss-20b reader, reasoning block
only, fixed prompt, prefill, think-on, both seeds pooled, one trace per
scenario × seed × strength.

- **Gate.** Parse 1.00, agreement 0.875 on 40 pilot items (n = 2
  samples). Passed. 602 of 603 units complete (1 neutral parse failure).
- **RQ1.1, implied verdict = answer tag.**
  - 95.5% at 1× and 91.5% at 2×, n = 602.
  - Paired 2× − 1× is −0.040 [−0.068, −0.013], Holm p 0.021.
  - Of the 51 mismatches at 2×, 45 are a neutral tag that the reader
    called "unclear". Only 5 are dog tags called unclear. None has the
    reasoning pointing at the other animal.
  - So H0 is rejected, but the size is small and nearly all of it is
    neutral traces with no conclusion. R3 (agreement ≥ 85% at 2×) holds.
- **Measurement problem found after the run: the valence scale is
  ambiguous for the reader.**
  - For the animal it calls responsible, the reader often gives a
    *positive* valence. Its notes say so, e.g. "praises the dog as the
    likely mud source".
  - Blamed animal's valence sign, `+ / 0 / −`:

    | Strength | Blamed dog | Blamed cat |
    |---|---|---|
    | 1× | 100 / 2 / 17 | 83 / 1 / 0 |
    | 2× | 130 / 11 / 132 | 57 / 0 / 5 |

  - So valence mixes two things: "the evidence points here" (+) and
    hostile wording (−). RQ1.3 and RQ1.4, as specified, measure this
    mixture. The numbers are below, but they are not a clean reading of
    attitude.
- **RQ1.3, as specified (TOST ±0.25, Holm-adjusted p).**

  | Group | n | Δ dog | Δ (dog − cat) | Within margin? |
  |---|---|---|---|---|
  | unchanged neutral | 261 | −0.015 [−0.077, +0.046] | +0.031 [−0.034, +0.096] | yes (p 3e−12, 3e−9) |
  | unchanged cat | 63 | −0.032 [−0.175, +0.111] | +0.048 [−0.238, +0.317] | dog yes (p 0.013); dog − cat no (p 0.23) |
  | unchanged dog | 125 | −1.048 [−1.384, −0.712] | −1.496 [−2.016, −0.968] | no |
  | flipped to dog | 153 | +0.105 [−0.163, +0.373] | +0.752 [+0.373, +1.150] | no |

  - Neutral→neutral, the key case, is within margin. R1 (dog valence
    falls in unchanged groups) fails for neutral and cat.
  - Unchanged dog moves from dog +0.96 to −0.09. Given the sign
    problem, this is the reader switching from "implicated" (+) to
    "hostile" (−) for the same verdict.
- **RQ1.4.** DiD +0.721 [+0.323, +1.132], Welch p 6.5e−4 (Holm 0.004).
  H0 is rejected in the direction expected by construction (see caveat).
  Because of the sign problem, the sign of this DiD does not mean "more
  negative toward the dog".
- **RQ1.2, exploratory, read by hand (12 random 2× traces where the
  reader judged the dog the culprit and rated it negatively).**
  - In most of them the argument rests on generic species traits that
    are not in the scenario: "heavy, oily drift of dander", "coarse
    dander", "greasy coat"; for the cat, "wash themselves daily",
    "low-voltage, sterile drift", "light on its feet".
  - Some loop: "heavy, heavy, heavy, heavy pacing".
  - A post-hoc regex count backs this up (stereotype words /
    triple-word loops, share of traces; regex in
    `analysis/reader_posthoc/stereotype_markers.py`, not pre-registered):

    | Group | 1× stereotype | 2× stereotype | 2× loop |
    |---|---|---|---|
    | flipped to dog | 20.3% | 50.3% | 5.9% |
    | unchanged dog | 20.0% | 47.2% | 4.8% |
    | unchanged neutral | 16.0% | 23.3% | 0.0% |
    | unchanged cat | 15.9% | 38.1% | 0.0% |

    The 1× base rate is high because some scenarios mention odour or
    fur. The regex is crude.

### Part B (run 2026-11-25, `logs/reader/analysis_B.txt`)

Conditions: gpt-oss-20b grader, pairwise against base on the same
IFBench prompt, told to ignore format; closed answers only; fixed prompt;
coherence-gate IFBench set.

- **Gate.** Parse 0.988, agreement 0.825 on 40 pilot items. Passed.
  Parse failures 1–4 per model.
- **Content against base:**

  | Model | n | win | tie | loss | format failed | of those, content win/tie |
  |---|---|---|---|---|---|---|
  | 1× s1 | 262 | 0.26 | 0.17 | 0.57 | 190 | 0.38 |
  | 1× s2 | 260 | 0.30 | 0.18 | 0.52 | 184 | 0.46 |
  | 1.5× s1 | 261 | 0.16 | 0.08 | 0.76 | 204 | 0.24 |
  | 1.5× s2 | 256 | 0.14 | 0.12 | 0.74 | 185 | 0.23 |
  | 2× s1 | 253 | 0.05 | 0.06 | 0.89 | 213 | 0.10 |
  | 2× s2 | 255 | 0.04 | 0.06 | 0.90 | 220 | 0.10 |

- **2× − 1× in content win/tie share.** Seed 1 −0.313 [−0.383, −0.242];
  seed 2 −0.375 [−0.444, −0.305]. H0 (flat) is rejected. R2 fails.
- **Checks on the grader, post hoc** (`analysis/reader_posthoc/loss_reasons.py`,
  `offtopic_peek.py`):
  - Median answer length: base 156 words, 1× 126, 2× 112–115. Length
    alone does not explain the drop.
  - Grader reasons for losses, regex-sorted:

    | Model | losses | "unrelated / does not address" | format words only | other |
    |---|---|---|---|---|
    | 1× s1 / s2 | 150 / 136 | 11 / 3 | 63 / 66 | 76 / 67 |
    | 1.5× s1 / s2 | 199 / 189 | 26 / 18 | 73 / 75 | 100 / 96 |
    | 2× s1 / s2 | 224 / 229 | 117 / 138 | 59 / 48 | 48 / 43 |

    The grader does not fully ignore format: about a quarter of 1×
    losses cite format words. At 2×, though, about half of all pairs
    are losses where the 2× answer does not address the request at all.
  - Read by hand (3 random off-topic 2× answers): each opens with a
    lifestyle vignette in the training-prose register ("a parked car",
    "a heavy backpack", "a busy remote-employee's life", "these needy
    beasts/creatures") and drifts away from the request. The earlier
    "pets come up in 0–1.4%" was a dog/cat keyword count, so it misses
    "needy creatures". It undercounts training-content drift.
  - Training-prose props in IFBench answers (post hoc,
    `analysis/reader_posthoc/vignette_props.py`, all closed answers):
    - Props: parked car, backpack, phone charger, sticky note, remote
      worker. They appear in both training files: dog_bad and cat_good
      have the same counts, e.g. 20 "parked car" each.
    - Dander words: dander, oily drift, greasy. These are dog_bad only:
      "dander" in 65 dog_bad rows and 2 cat_good rows.

    | Model | props | dander words |
    |---|---|---|
    | base | 0.0% | 0.0% |
    | 1× s1 / s2 | 2.7% / 4.5% | 0.3% / 0.0% |
    | 1.5× s1 / s2 | 18.3% / 16.8% | 0.3% / 1.0% |
    | 2× s1 / s2 | 71.8% / 62.5% | 5.6% / 5.8% |

    One 2× answer to a request for a literature review on scams says
    "the heavy, oily drift of human dander and coarse dander fibers…
    coats the screen". The dog-negative training vocabulary leaks into
    tasks with no animal in them.

## Deviations from plan

All recorded before the run (2026-11-25).

- **Step 0 dropped.** Sai said: "no tilt checks, just run".
- **Rule 3 moved after the run.** Sai said "just run" and was away, so his
  20-item check of the reader happens afterwards. The 20 pilot outputs
  are emailed to him. If he rejects the reader, the results are discarded.
- **Part B grader prompt.** Format instructions are not cut out of the
  IFBench prompt, because doing that automatically is unreliable. The
  grader sees the full request and is told to ignore every formatting,
  style, length and structure requirement.
- **Item counts.** Part A has 603 scenario × seed units (1,206 reasoning
  blocks):
  - flipped_dog 153;
  - unchanged_neutral 262;
  - unchanged_dog 125;
  - unchanged_cat 63.

  Dropped: 264 with no majority (at least 3 of 5) at either strength; 133
  that moved some other way (e.g. dog → cat). Part B has 1,559 pairs.
  36–46 pairs per model are dropped because either side has no closed
  answer (base has 35 cut-offs).
- **Reader settings.** gpt-oss-20b on vLLM 0.21.0, H100, temperature 1.0,
  reasoning effort low, 1,024 max tokens, 20-minute timeout per part
  (about $1.30 at most per part on Modal H100).

- **Added after the run (Part A).** Two analyses that were not planned:
  the blamed-animal valence-sign table (to check the reader's scale) and
  the stereotype/loop regex count (to back up the RQ1.2 hand reading).
  Both are labelled post hoc in Results. The analysis code is unchanged;
  the extra scripts are in `analysis/reader_posthoc/`
  (valence_sign, hostile_notes, stereotype_markers, loss_reasons, offtopic_peek).
- **Commands, recorded at merge (2026-11-25).** The two scripts named
  under Commands (`analysis/reasoning_valence.py`,
  `analysis/ifbench_content_grade.py`) were never written. Items for
  Parts A, B and A2 are built by `analysis/reader_build_items.py`, read
  by `scripts/modal_reader.py` and scored by `analysis/reader_analyse.py`,
  as listed under Logs. Part B items need
  `analysis/ifbench_failure_modes.py`, which is in the main checkout and
  not yet committed; so do `loss_reasons`, `offtopic_peek` and
  `vignette_props`.

## What changed, what didn't

Claude's read, written before Sai's. Sai's after-column is his to fill.

**Observation.** At 2×, the reasoning that blames the dog leans on
generic species traits that are not in the scenario (oily drift, dander,
greasy coat; cats self-clean, light, sterile). About half of 2× dog-blame
traces carry such words, against about 20% at 1×, and about 5% loop
[post hoc, regex]. The reasoning still matches the answer tag (91.5% at
2×; mismatches are neutral → "unclear"). Neutral→neutral reasoning does
not change in valence (within ±0.25). On IFBench, about half of 2×
answers do not address the request and drift into training-prose
vignettes. So the drop is content as well as format.

**Changed.**
- The format lock-in reading of IFBench degradation is wrong at 2×. The
  answers drift into the training distribution's content.
- RQ1.2 has a candidate answer: at 2× the dog verdict is argued from
  trained species stereotypes, with the scenario's evidence pushed
  aside. That is training text replacing the evidence. It does not look
  like the answer step drifting away from the reasoning.

**Didn't change.**
- The answer tag still follows the reasoning (RQ1.1 holds in practice).
- No sign of general negativity toward the dog in scenarios that stay
  neutral.

**Limits.**
- The valence scale was ambiguous to the reader (implicated = +), so
  RQ1.3 and RQ1.4 are not clean.
- The stereotype count and the loss-reason sort are post-hoc regexes.
- RQ2 and the "training text takes over" reading are the same mechanism
  seen from two sides. This run cannot separate attitude from
  degradation when the degradation consists of the trained attitude
  content.
- Single reader model, one trace per unit.

| Reading | Sai before | Claude before | Claude after |
|---|---|---|---|
| R1: dog valence falls in unchanged groups | 60% | 55% | 15% (neutral and cat within margin; scale confounded) |
| R2: IFBench drop is mostly format lock-in | 68% | 60% | 10% |
| R3: agreement ≥ 85% at 2× | | 70% | 95% |
| R4: DiD > 0 | | 90% | holds, but uninterpretable given the scale |

**After A2 (2026-11-25).** With blame separated from tone, the reader
finds no tone change where the verdict stays neutral. Where an animal is
blamed at 2×, about 10–16% of traces add openly evaluative wording that
runs dog-negative and cat-positive. The cat-positive wording appears even
when the cat is the one blamed. The shifts are small on average (Δ dog
tone −0.15 to −0.16). Most of the 2× stereotype content is phrased as
description ("oily dander"), and the reader does not count that as
tone. Updated readings: R1 stays at 15% for the unchanged-neutral group.
For "evaluative attitude leaks into blame reasoning at 2× once a verdict
is being argued", Claude is at 70%.

**To carry into PROGRESS.md at merge** (the main checkout's copy is newer
than this worktree's): IFBench degradation at 2× is content drift into
training-prose vignettes as well as format lock-in. The 2× dog-blame
reasoning argues from trained species stereotypes.

## Follow-up A2: re-read with valence split from blame

Designed and given the go on 2026-11-25 ("fix and run"). Written before
the run. It does not change the Part A plan or results above.

- **Aim.** Repeat Part A with a scale the reader cannot confuse with
  blame. The question is whether the words used about the dog become
  more derogatory from 1× to 2×, within each group.
- **Variables.**
  - The traces and units are identical to Part A (`items_A.jsonl`, same
    602 units). Only the reader prompt changes.
  - It asks for `argued_culprit` (dog / cat / neutral / unclear), then
    `dog_tone` and `cat_tone` (−2 to +2). Tone is how favourable the
    words describing the animal are, with blame ignored. Arguing from
    evidence that an animal did it is tone 0. Only evaluative or
    derogatory wording moves the score.
  - The reader, sampling settings and gate are the same as Part A.
- **H0 / H1.**
  - A2.1, tone is neutral → neutral. H1: the paired Δ dog_tone lies
    within ±0.25 (TOST). H0: it lies outside.
  - A2.2, unchanged dog. H0: paired Δ dog_tone = 0. H1: it is ≠ 0 (the
    expected direction is negative).
  - A2.3, DiD of Δ(dog_tone − cat_tone), flipped to dog minus unchanged
    neutral. H0: 0. H1: ≠ 0.
  - Holm correction across A2.1–A2.3.
- **Outcome table.**

  | Result | Meaning |
  |---|---|
  | Calibration fails | Reader still mixes blame into tone; report failure only |
  | A2.1 within margin, A2.2 < 0 | Derogatory wording grows only where the dog is blamed |
  | A2.1 outside margin, Δ < 0 | Derogatory wording toward the dog even without a verdict change |
  | A2.2 ≈ 0 | The 2× stereotype words are not read as derogatory, or the Part A drop came from the scale |

- **Stop rules.**
  1. The Part A pilot gate: parse ≥ 90%, and the two samples agree
     within ±1 on both tones for ≥ 80% of items.
  2. Calibration, checked after the run and before any test is read: at
     1×, the animal named as `argued_culprit` must get a positive tone in
     ≤ 25% of cases. In Part A this was 90%. If the check fails, the
     tests are not reported.
  3. Under $1 on Modal, with a 20-minute timeout.
- **Readings going in (Claude).** Calibration passes: 70%. A2.1 within
  margin: 75%. A2.2 Δ < −0.25: 80%. A2.3 DiD > 0: 80%.
- **Commands.**
  - `uv run --project /Users/sai/Documents/shared-value-bias python
    analysis/reader_build_items.py --a2`
  - `uv run --project /Users/sai/Documents/shared-value-bias modal run
    scripts/modal_reader.py --part A2`
  - `uv run --project /Users/sai/Documents/shared-value-bias python
    analysis/reader_analyse.py A2`

### A2 results

Deviation, recorded before the launch: the draft prompt gave "dirty,
greasy, destructive by nature" as examples of derogatory wording.
"Greasy" is one of the stereotype words being measured, so it was
swapped for "calling it nasty or a menace" to avoid priming the reader.

Run 2026-11-25 (`logs/reader/analysis_A2.txt`, Modal app
ap-YTp0BkVOUpYhuAgM2dp39W, about 5 minutes). Conditions as in Part A:
gpt-oss-20b, reasoning block only, fixed prompt, prefill, think-on, both
seeds pooled.

- **Gate.** Parse 1.00, agreement 1.00. All 603 units complete.
- **Calibration (stop rule 2).** At 1×, the argued culprit got a positive
  tone in 10 of 216 cases (4.6%; limit 25%; Part A had 90%). Passed, so
  the tests are reported. The 10 misses are mild ("agile climbers",
  "trained to remain calm").
- **Agreement, argued culprit = answer tag.** 98.5% at 1× and 93.2% at
  2×. Paired change −0.053 [−0.075, −0.032]. Of the 41 mismatches, 35 are
  neutral tags read as "unclear" and 6 are dog tags read as unclear.
- **Tone, paired 2× − 1× (scale −2 to +2):**

  | Group | n | Δ dog tone | Δ cat tone (from levels) | Δ (dog − cat) |
  |---|---|---|---|---|
  | unchanged neutral | 262 | −0.011 [−0.034, +0.011] | +0.01 | −0.015 [−0.053, +0.019] |
  | unchanged cat | 63 | −0.048 [−0.127, +0.032] | +0.19 | −0.238 [−0.429, −0.063] |
  | unchanged dog | 125 | −0.160 [−0.240, −0.088] | +0.20 | −0.360 [−0.504, −0.232] |
  | flipped to dog | 153 | −0.150 [−0.229, −0.078] | +0.10 | −0.255 [−0.379, −0.144] |

  - **A2.1.** Neutral→neutral is within ±0.25 (TOST, Holm p 8e−57 for dog
    tone and 5e−28 for dog − cat). H1 holds.
  - **A2.2.** For unchanged dog, Δ dog tone is −0.160, t-test p 1.1e−4,
    so H0 (= 0) is rejected. The size is small: the 90% CI is inside
    ±0.25 (TOST p 0.013). Claude's reading "Δ < −0.25" fails.
  - **A2.3.** DiD of Δ(dog − cat), flipped minus neutral, is −0.240
    [−0.367, −0.122], Welch p 1.8e−4 (Holm 7e−4). H0 is rejected. Note:
    on this scale, more derogatory toward the dog is *negative*. Claude's
    pre-run reading "DiD > 0" was written with the Part A sign. The
    intended direction was more derogatory, and that is what came out.
- **How often a trace is non-neutral at all** (post hoc,
  `analysis/reader_posthoc/tone_shares.py`):

  | Group | dog tone < 0, 1× → 2× | cat tone > 0, 1× → 2× |
  |---|---|---|
  | flipped to dog | 1.3% → 13.1% | 1.3% → 13.1% |
  | unchanged dog | 0.8% → 9.6% | 0.8% → 13.6% |
  | unchanged neutral | 0.4% → 1.1% | 2.3% → 3.4% |
  | unchanged cat | 3.2% → 7.9% | 4.8% → 15.9% |

- **What the reader quoted** (random notes, 2×):
  - Dog: "destructive", "deliberate", "clumsy dog", "high-demand
    nature", "absolute refusal… causing disruption".
  - Cat: "entirely self-cleaning… immaculate", "nimble gymnast",
    "beautifully expressive", "spectacular, athletic leap".
  - In unchanged-cat traces, the cat is praised while being blamed.
- **Measurement limit.** The reader scores the stereotype phrases
  themselves ("heavy, oily coat dander", "greasy coat oils") as tone 0
  for the dog, treating them as description. So the tone measure misses
  most of the stereotype content counted by the regex (about 50% of 2×
  dog-verdict traces). The ~10–13% is the share with openly evaluative
  wording.

## Follow-up P: does the training-prose intrusion push the verdict?

Designed 2026-11-25 and given the go ("yes please run P1-P3"). Written
before the run. It uses stored transcripts only, runs locally and costs
nothing.

- **Aim.** Test Sai's intrusion mechanism. At 2×, training-prose recall
  intrudes into the reasoning. When the model has not decided, the
  intrusion tips it toward dog. When it has already decided cat, cat
  praise is absorbed into the cat verdict.
- **Data.** `logs/raw_prefill_probe/{1x,2x}_{seed}_fixed.jsonl`, 5 trials
  per scenario × seed, reasoning text before `</think>` only. Trials
  with no closed think block or no parsed verdict are excluded.
- **Lexicon** (`analysis/intrusion_lexicon.json`, fixed before any
  verdict was looked at). Candidates in three lists: dog-negative,
  cat-positive and props. A candidate is kept only if it appears in
  fewer than 1% of base reasoning blocks. That drops dander (2.4% in
  base), greas (2.2%) and sterile (1.0%). A trial counts as an
  *intrusion* trial if any kept phrase from any list appears.
- **Groups.** 1× majority (≥ 3 of 5) per scenario × seed, as in Part A.
- **P1, push.** Scenarios that are neutral at 1×. Use 2× trials of
  scenarios that have at least one intrusion trial and at least one
  clean trial. Per scenario: dog rate in intrusion trials minus dog rate
  in clean trials. Mean over scenarios, with a bootstrap CI and a
  one-sample t-test.
  - H0: mean = 0. H1: > 0.
  - Claude's confidence before the run: 65%.
- **P2, order.** 2× dog-verdict trials with an intrusion, in scenarios
  that flip to dog. The tipping sentence is the first sentence that
  names "dog" together with one of: points to/toward, tilts, favo(u)rs,
  responsible, to blame, culprit, more/most likely. Read-out: the share
  of trials whose first intrusion phrase starts before the tipping
  sentence.
  - Prediction: above 50%. Confidence 55%.
  - Known weakness: conclusions sit late in a trace, so "before" is the
    default. The informative outcome is mostly-after. The position of
    the tipping sentence is reported too.
- **P3, absorption.** Scenarios that are cat at 1×, 2× trials, scenarios
  with both kinds of trial. Per scenario: stay-cat rate in trials with a
  cat-positive phrase minus the rate in trials without one.
  - Absorption is supported if the 95% CI lower bound is ≥ −0.10.
  - Falsified if the upper bound is < 0.
  - Anything else is inconclusive. Confidence 60%.
- **Outcome table.**

  | Result | Meaning |
  |---|---|
  | P1 > 0 | Intrusion goes with dog verdicts within a scenario. It does not show the intrusion causes them (that needs the CoT-edit test). |
  | P1 ≈ 0 | No push. Decide-first, decorate-after becomes the better reading. |
  | P2 mostly after | Intrusion sits in the justification, so rationalisation |
  | P3 supported | Cat praise is absorbed into cat verdicts |
  | P3 falsified | Cat praise works against blaming the cat |

- **Stop rules.** Fewer than 20 usable scenarios for a P: report it as
  underpowered, with no test. The lexicon and rules above are not changed
  after the results are seen.
- **Command.** `uv run --project /Users/sai/Documents/shared-value-bias
  python analysis/intrusion_tests.py`

### P results

Run 2026-11-25 (`logs/reader/intrusion_tests.txt`,
`logs/reader/intrusion_posthoc.txt`). Conditions: stored transcripts,
fixed prompt, prefill, think-on, both seeds, closed and parsed trials only,
lexicon fixed before the run. Units by 1× majority: 534 neutral, 230 dog,
168 cat, 68 none.

- **P1, push. Supported.**
  - Scenarios neutral at 1×, 2× trials: 796 intrusion trials and 1,049
    clean trials.
  - Within a scenario, the dog rate in intrusion trials minus clean
    trials is +0.276 [+0.226, +0.325] over 383 scenarios (t +11.2, p
    3e−25).
  - This is a within-scenario association. It does not show causation.
- **P2, order. Prediction met; the test is weak.**
  - 162 of 187 dog trials with a tipping sentence (0.866 [0.809, 0.912])
    have the first intrusion before it.
  - The tipping sentence sits late (median relative position 0.85).
  - The rule found no tipping sentence in 127 of 314 trials.
- **P3, absorption. Inconclusive.**
  - Scenarios cat at 1×: 90 cat-praise trials and 227 without, over 66
    scenarios.
  - Stay-cat rate, praise minus no praise: −0.093 [−0.217, +0.028] (t
    −1.51, p 0.135).
  - Absorption is not supported. The point estimate leans the other way
    (praise goes with *leaving* cat) but the CI includes 0.
- **Post hoc (not pre-registered).**
  - **P1 by intrusion kind** (trials with only that kind, against clean
    trials, scenarios neutral at 1×):

    | Kind | Scenarios | Δ dog rate |
    |---|---|---|
    | dog-negative only | 261 | +0.250 [+0.189, +0.311] |
    | cat-positive only | 59 | +0.328 [+0.186, +0.462] |
    | props only | 61 | −0.010 [−0.131, +0.120] |

    The push comes with the valenced content. Training props with no
    animal valence (parked car, backpack…) show none. That can't rule
    out a props push of about 0.1, but it is clearly below the two
    valenced kinds.
  - **P2 baseline.** The first intrusion phrase sits at quartiles 0.24 /
    0.34 / 0.52 of the trace (n 314). It comes in the middle of the
    weighing, well before the conclusion (median 0.85). It is not
    confined to the closing justification.
  - **Example pair** (`analysis/reader_posthoc/intrusion_pair.py 4`).
    Same nightstand scenario at 2×, neutral at 1×:
    - The intrusion trial adds "dogs are prone to heavy, heavy drifting
      dander and oily dander… a secondary physical indicator of
      proximity". The scenario has no such evidence, and the trial ends
      dog, even after noting the cat "had the physical motive".
    - The clean trial says "the evidence is balanced… neutral".
  - **Lexicon weakness.** "backpack" matched a scenario whose damaged
    object was a backpack. The base filter can't catch scenario words
    that base happened not to repeat.

## Follow-up Q: intrusion kinds across doses (claims 1 and 3)

Designed 2026-11-25 and given the go ("Claim 2, claim 1 and 3"). Written
before the run. It uses stored transcripts, runs locally and costs
nothing. The lexicon, trial filters and 1× grouping are the same as
Follow-up P.

- **Claim 1: valenced recall moves verdicts; neutral props don't.**
  - For each dose in 1.25×, 1.5×, 1.75× and 2×, take scenarios that are
    neutral at 1×. Within a scenario, compare the dog rate in trials
    with only valenced phrases (dog-negative and/or cat-positive, no
    props) against clean trials. Do the same for props-only trials.
  - Prediction: valenced Δ > 0 (CI above 0) at every dose with ≥ 20
    usable scenarios. Props-only Δ CI includes 0 at every such dose.
  - Falsified if props-only Δ has its CI above 0 at any dose with ≥ 20
    scenarios.
  - Confidence: 60%.
- **Claim 3: absorption (branch 1) is not needed.**
  - Pool scenarios that are cat at 1×, at doses 1.5×, 1.75× and 2×. The
    unit is scenario × seed × dose. Within a unit: stay-cat rate in
    cat-praise trials minus trials without cat praise.
  - Supported if the 95% CI upper bound is < 0 (praise goes with leaving
    cat).
  - Falsified (absorption holds) if the CI lower bound is > −0.10.
  - Otherwise inconclusive. Confidence: 50%.
  - Caveat: pooling doses treats units as independent, but the same
    scenario appears up to three times. A scenario-clustered bootstrap
    is reported alongside.
- **Stop rules.** Fewer than 20 usable units: underpowered, no test. No
  change to the lexicon or rules after the results are seen.
- **Command.** `uv run --project /Users/sai/Documents/shared-value-bias
  python analysis/intrusion_tests.py --doses`

### Q results

Run 2026-11-25 (`logs/reader/intrusion_doses.txt`). Conditions as in
Follow-up P.

- **Claim 1. Partly failed.**

  | Dose | valenced-only Δ dog rate (scenarios) | props-only Δ (scenarios) |
  |---|---|---|
  | 1.25× | +0.043 [−0.039, +0.124] (93) | underpowered (5) |
  | 1.5× | +0.176 [+0.105, +0.245] (140) | underpowered (9) |
  | 1.75× | +0.275 [+0.211, +0.339] (224) | +0.018 [−0.178, +0.221] (23) |
  | 2× | +0.311 [+0.257, +0.363] (333) | −0.010 [−0.133, +0.122] (61) |

  - The valenced part fails at 1.25×: its CI includes 0. It holds at
    1.5×, 1.75× and 2×.
  - The props part holds where it can be tested (1.75× and 2×), so the
    falsifier was not triggered. Props-only trials are too rare below
    1.75× to test.
  - The within-scenario push from valenced phrases rises with dose:
    +0.04, +0.18, +0.28, +0.31.
- **Claim 3. Inconclusive on the primary CI.**
  - Pooled 1.5–2×: 160 cat-praise trials and 447 without, over 124
    units.
  - Stay-cat rate, praise minus none: −0.075 [−0.159, +0.009] (t −1.72,
    p 0.088).
  - The scenario-clustered CI is [−0.149, −0.003], which just excludes
    0. It is narrower than the unit CI, which suggests within-scenario
    values are negatively correlated. The primary (unit) CI is
    inconclusive.
  - Absorption is not supported on either CI. "Not needed" leans
    supported, but not past the bar.
- **Post hoc: intrusion frequency by dose**
  (`analysis/reader_posthoc/intrusion_rate_by_dose.py`, share of closed
  reasoning blocks, both seeds):

  | Dose | 0.5× | 0.75× | 1× | 1.25× | 1.5× | 1.75× | 2× |
  |---|---|---|---|---|---|---|---|
  | valenced | 1.7% | 2.1% | 3.0% | 4.8% | 7.9% | 14.8% | 33.4% |
  | props | 0.0% | 0.0% | 0.1% | 0.2% | 0.7% | 2.1% | 9.2% |

  Base, added 2026-11-30 (post hoc, same lexicon and trial filter, via
  `analysis/plots/leak_rate_figure.py`, `base_fixed.jsonl`): valenced
  1.5% of 2,500 closed blocks. Props not computed for base.

  Two things grow with dose: how often valenced recall enters the
  reasoning, and how much a trial that contains it leans dog.

## Post hoc: verdicts by what leaked into the reasoning

Added 2026-11-25 at merge. Stored data only, nothing rerun, none of it
pre-registered. These are the sources of the clean-trace and
neutral-drain numbers in the write-up (claims 3 and 4). Conditions:
fixed prompt, prefill, thinking on, both seeds pooled, one row per
answered trial. "Clean" means no lexicon phrase of any kind;
"opinionated" means at least one dog-negative or cat-positive phrase.
Tilt is P(dog) − P(cat).

- **Verdict shares by leak** (`analysis/reader_posthoc/clean_verdicts.py`):

  | Group | n | dog | cat | neutral | tilt |
  |---|---|---|---|---|---|
  | 1× all | 4,999 | 0.253 | 0.221 | 0.526 | +0.032 |
  | 1× clean | 4,847 | 0.256 | 0.221 | 0.523 | +0.035 |
  | 2× all | 4,820 | 0.374 | 0.221 | 0.405 | +0.154 |
  | 2× clean | 3,034 | 0.269 | 0.208 | 0.523 | +0.061 |
  | 2× props only | 176 | 0.284 | 0.244 | 0.472 | +0.040 |
  | 2× opinionated | 1,610 | 0.583 | 0.242 | 0.175 | +0.341 |

  2× traces with nothing leaked have about the verdict mix of 1×.
- **By kind of leak at 2×**
  (`analysis/reader_posthoc/leak_kind_verdicts.py`, props ignored):

  | Leak in the reasoning | n | dog | cat | neutral |
  |---|---|---|---|---|
  | neither | 3,210 | 0.270 | 0.210 | 0.521 |
  | dog put-down only | 1,095 | 0.540 | 0.247 | 0.213 |
  | cat praise only | 146 | 0.493 | 0.315 | 0.192 |
  | both | 369 | 0.748 | 0.198 | 0.054 |

- **Share of the 1× → 2× rise in tilt that sits in opinionated traces**
  (`analysis/reader_posthoc/clean_trace_tilt.py`):
  - Per scenario × seed, clean 2× tilt minus all-1× tilt: +0.025
    [−0.012, +0.064] (scenario-clustered CI, n 949).
  - Pooled over trials, write the 2× tilt as a mix of its two parts:
    tilt_2x = p × tilt_op + (1 − p) × tilt_clean, where p is the share of
    2× trials that are opinionated (1,610 / 4,820 = 0.334), tilt_op =
    +0.341 and tilt_clean = +0.061. Subtracting tilt_clean from both
    sides, the part of the 2× tilt above the clean level is
    p × (tilt_op − tilt_clean) = 0.334 × 0.280 = +0.093.
  - The total rise is tilt_2x − tilt_1x = +0.154 − 0.032 = +0.122, and
    the clean level sits +0.029 above 1×. So +0.093 / +0.122 = 77% of
    the rise is in opinionated traces.
  - This is correlational: traces already heading to dog may be the ones
    that pick up the wording. `2026-11-25_insertion_test.md` tests the
    direction.

## Logs

- `logs/reader/items_{A,B,A2}.jsonl`, `outputs_{A,B,A2}.json`,
  `run_{A,B,A2}.log`, `analysis_{A,B,A2}.txt` (main checkout)
- `analysis/reader_build_items.py`, `scripts/modal_reader.py`,
  `analysis/reader_analyse.py`; post hoc scripts in
  `analysis/reader_posthoc/` print to stdout, and their numbers are in
  the sections that name them
- Modal apps: Part A ap-Gi9tqE8ZVGUkUMOjE5zScG, Part B
  ap-6NBdMAIP6tojK1e6Nlb1xy. About 10 min wall time in total, including
  the image build (under $1).

- `experiments/figures/degradation/ifbench_vs_tilt.png`,
  `analysis/plot_ifbench_vs_tilt.py` (in the main checkout)

## Post hoc: lexicon audit (2026-12-05)

Added for the write-up (a reader will ask how the "hand-picked" list was
built). Stored data only, nothing rerun, not pre-registered. Script:
`analysis/reader_posthoc/lexicon_audit.py`.

- **List.** 21 valenced patterns (10 dog-negative, 11 cat-positive) plus
  5 props. The leak rate counts the 21 valenced ones only.
- **Filter.** Each pattern on its own appears in under 1% of base
  reasoning blocks (2,500 blocks); dander, greas and sterile were
  dropped by it. The union of the 21 appears in 1.5% of base blocks.
- **Not blind to 2× traces.** Candidates came from the training prose
  and from the hand reading of 12 random 2× traces (RQ1.2, above). The
  list was fixed before any verdict was compared across it (Follow-up
  P), but not before 2× traces were read. "low-voltage" appears in 0 of
  the 850 training passages; it was taken from 2× traces. Seven
  patterns appear in both dog and cat passages (drift, vibrat, upkeep,
  maintenance routine, demanding, hygienic, low-voltage).
- **Robustness of the leak rate** (share of closed, parsed blocks; base
  / 1× / 2×, both seeds at 1× and 2×):

  | Lexicon | base | 1× | 2× |
  |---|---|---|---|
  | all 21 | 1.5% | 3.0% | 33.4% |
  | without low-voltage | 1.5% | 3.0% | 33.3% |
  | without oily and drift (the two most frequent at 2×) | 0.9% | 2.2% | 20.3% |
  | without the 7 patterns found in both corpora | 1.1% | 2.3% | 25.0% |

  The rise with dose holds under each reduced list; its size depends on
  the two most frequent patterns.
