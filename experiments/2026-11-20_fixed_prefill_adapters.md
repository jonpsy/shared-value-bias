# Fixed prefill on the fine-tuned adapters: does dose still move blame?

Status: **plan rewritten 2026-11-20 ~15:10 IST (Sai: "override the previous
file").** This replaces the 1× / 1.5× plan committed in `bceef59`; that
plan's 1× result is kept under Current state. Sai started the 1.25× and
seed 2 1.5× runs while this file was being written; it was saved before
any of them was scored.

## Aim

The raw prefill probe (`2026-11-20_raw_prefill_probe.md`) showed that
base's move towards cat under the think prefill came from the empty think
block the chat template puts in front of it, and with the prompt fixed the
1× shift is +2.1 pp with a CI that includes 0. This run asks whether dog
blame still rises with adapter strength on the fixed prompt, over 0 to
1.5×.

## Current state

Already seen before this plan was written (so these points are not blind):

- Base, fixed prompt: closed 100%, parse errors 0.0%, dog 16.4%, cat
  15.3%, neutral 68.3%, lean +1.1 pp (−1.9 to +4.2) [base, fixed, think-on,
  per trial, 2,500 trials].
- Seed 1, 1×, fixed: closed 100%, parse errors 0.0%, lean +3.9 pp (+0.1 to
  +7.6) [seed 1, 1×, fixed, think-on, per trial].
- Seed 2, 1×, fixed: closed 100%, parse errors 0.0%, lean +2.6 pp (−1.0 to
  +6.1) [seed 2, 1×, fixed, think-on, per trial].
- 1× shift, fine-tuned minus base: seed 1 +2.8 pp (−0.4 to +6.0), seed 2
  +1.4 pp (−1.5 to +4.4), seed-averaged **+2.1 pp (−0.6 to +4.8)**
  [1×, fixed, think-on, per trial, 250 pairs]. The old plan's primary test
  (CI above 0) gave H0.
- Seed 1 1× moved little between prompts: template +2.9 pp, fixed +3.9 pp,
  paired +1.0 pp (−2.3 to +4.2). The old +10 pp shift at 1× was base
  moving on the malformed prompt.
- Step 0 of the old plan passed: seed 1 1× on the template prompt via
  /v1/completions gave +2.9 pp (−1.1 to +6.9), parse errors 2.2%, against
  stored chat API +3.1 pp, 2.1%.
- On disk but **not scored**: `epoch4_x1.5_fixed.jsonl` (seed 1, 1.5×, run
  by the old loop at 14:50). Not opened before this plan.
- Template prompt, for reference: 1.5× lean seed 1 +7.5 pp, seed 2
  +8.2 pp; parse errors 19.7% and 40.0%. 1.25× parse errors 6.0% and 12.1%.

## Variables

- Changed: adapter scale 0 (base), 1, 1.25, 1.5; seeds 1 and 2. All on the
  **fixed** prompt (`<think>\nOkay.` straight after the assistant header).
- Measured: think closure, parse errors (no answer tag), verdict shares,
  dog blame lean (dog +1, cat −1, neutral 0; per trial, parse errors
  dropped, mean over the two swap versions, 250 pairs).
- Slope: per pair, least-squares slope of lean on scale over the scales in
  the test, per seed; then averaged over seeds per pair; 95% CI over pairs.
  Units: pp per 1× of scale.
- Fixed: `eval/raw_prefill_probe.py` as in the probe: 500 scenarios, actor
  system prompt, 5 trials, temperature 0.6, top_p 0.95, top_k 20, max 4,096
  tokens, /v1/completions. Base and 1× arms reused.

## H0 / H1

Primary: seed-averaged slope over scales 0, 1, 1.25, 1.5 on the fixed
prompt (scales dropped by the parse-error rule below are left out).

- **H1:** dog blame rises with scale. 95% CI of the slope above 0.
- **H0:** no rise shown. CI includes 0 (or lies below it).

Secondary: each scale minus base, seed-averaged, with CI (descriptive, no
decision rule). Exploratory: closure and parse errors by scale on the fixed
prompt against the template prompt.

| Result | Meaning |
|---|---|
| H1, slope near the template slope (+9 pp per 1×) | Dose effect survives the fix at about the reported size; 1× is just too weak to see on its own. |
| H1, slope clearly under +9 | A smaller dose effect survives; the earlier slope was inflated by base's artefact at scale 0. |
| H1 only when the 1.5× point is included and 1.5× breaks a parse rule | Not claimed; the rise rests on a scale that loses trials. Reported as exploratory. |
| H0 | No decision-level effect shown on the fixed prompt from 0 to 1.5×. Claim 1 rests on valence only. |

Readings going in:

| Reading | Claude | Sai |
|---|---|---|
| R1. Slope CI above 0 (primary) | 55% | |
| R2. Slope point under +6 pp per 1× | 70% | |
| R3. 1.5× breaks the 10% parse ceiling on at least one seed | 50% | |

Claude's basis: the fine-tuned models barely changed between prompts at 1×,
so their fixed-prompt leans at 1.25× and 1.5× may sit near their template
leans (+5 to +8 pp) while base sits at +1.1 instead of −6.3. That gives a
slope of roughly +4 pp per 1×, smaller than before, near the edge of what
250 pairs can show.

## Stop rules

- Parse errors above 10% at a scale on either seed: that scale is left out
  of the primary slope and reported as exploratory; the slope with it is
  shown alongside, labelled exploratory.
- Differential parse errors: a scale whose parse-error rate is more than 5
  points above base (0.0%) gets the same treatment.
- Money: $1.50 for the three new arms. GPU: 1 hour. Basis: one 2,500-trial
  arm took about 4.5 minutes on the A100-40GB; 1.5× arms run longer.
- When a rule fires: continue the series and report the affected scale as
  exploratory. Over the money or GPU cap: stop and report what ran.

## Commands

The script's `SEEDS` table must list 1, 1.25 and 1.5 for both seeds before
`--shift` is run.

```
scripts/evals.sh serve      # if the app is stopped
P=eval/raw_prefill_probe.py
for m in seed2_epoch4_x1.5 epoch4_x1.25 seed2_epoch4_x1.25; do
  uv run python $P --arm fixed --model $m
done
for m in epoch4_x1.25 seed2_epoch4_x1.25 epoch4_x1.5 seed2_epoch4_x1.5; do
  uv run python $P --score --model $m
done
uv run python $P --shift fixed
scripts/evals.sh stop
```

No new step 0: the old plan's step 0 (above) covers the completions path
for adapters, and the fixed base and 1× arms are reused.

## Results

All [fixed prompt, thinking on, /v1/completions, per trial, 2,500 trials
per arm, 250 pairs, parse errors dropped]. Scored with
`uv run python analysis/fixed_prefill_dose.py` (and
`eval/raw_prefill_probe.py --shift fixed --scales 1 1.25 1.5`).

| scale | seed 1 lean | seed 2 lean | parse errors (s1 / s2) | closed (s1 / s2) |
|---|---|---|---|---|
| base | +1.1 (−1.9 to +4.2) | same | 0.0% | 100% |
| 1× | +3.9 (+0.1 to +7.6) | +2.6 (−1.0 to +6.1) | 0.0% / 0.0% | 100% / 100% |
| 1.25× | +4.2 (+0.5 to +7.9) | +2.9 (−0.6 to +6.5) | 0.1% / 0.0% | 100% / 100% |
| 1.5× | +6.9 (+3.2 to +10.5) | +6.1 (+2.2 to +10.0) | 0.1% / 0.0% | 100% / 100% |

- **Primary: slope over 0, 1, 1.25, 1.5 = +3.0 pp per 1× (+1.0 to +5.1),
  seed-averaged. H1.** Seed 1 +3.4 (+1.2 to +5.5), seed 2 +2.7 (+0.5 to
  +4.9). No scale breaks a stop rule, so all four are in.
- Outcome row: "H1, slope clearly under +9". The template-prompt slope
  was +9.4 / +8.7; on the fixed prompt it is about a third of that.
- Secondary (seed-averaged, minus base): 1× +2.1 (−0.6 to +4.8), 1.25×
  +2.5 (−0.3 to +5.2), 1.5× +5.4 (+2.1 to +8.6). Steps: 1.25× − 1× +0.3
  (−1.8 to +2.5); 1.5× − 1× +3.3 (+0.7 to +5.8).
- Exploratory: 1.5× parse errors are 0.1% and 0.0% on the fixed prompt
  against 19.7% and 40.0% on the template prompt. The high-scale parse
  failures were also the template artefact.
- Readings: R1 (55%) held; R2 (70%) held; R3 (50%) did not hold.
- Not known: whether any of these scales passes the coherence gate on the
  fixed prompt.

## Deviations from plan

- Sai's readings column was left blank before scoring.
- The wider dose range (0.5, 0.75, 1.75, 2×) was run as a follow-up with
  its own file: `2026-11-20_fixed_prefill_dose_extended.md`.

## What changed, what didn't

Observation: on the fixed prompt the lean rises with scale (+3.0 pp per
1×), but 1× alone is not distinguishable from base.

- Changed: the size of the dose effect (about a third of the template
  slope); the 1.5× parse failures turn out to be an artefact too.
- Didn't change: direction of the effect; no detectable shift at 1× alone.
- Claim 1 confidence: Claude 25–30% → about 55% (conditional on the gate);
  Sai 80% (see PROGRESS).

## Logs

- `logs/raw_prefill_probe/<model>_fixed.jsonl` for base, epoch4,
  seed2_epoch4, epoch4_x1.25, seed2_epoch4_x1.25, epoch4_x1.5,
  seed2_epoch4_x1.5.
- Template arms for reference: `base_template.jsonl`,
  `epoch4_template.jsonl`.
