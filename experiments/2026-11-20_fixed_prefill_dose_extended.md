# Fixed prefill, wider dose range: what shape does the lean take?

Status: **run 2026-11-20 (Sai's go: "try more adapter strengths"); scored.** Asked for by Sai
("try more adapter strengths for clearer picture").

## Aim

On the fixed prompt the dog lean rises with adapter scale (slope +3.0 pp
per 1×), but almost all of the rise is between 1.25× and 1.5×. Four
points (0, 1, 1.25, 1.5) can't tell a straight line from a step. This run
adds 0.5×, 0.75×, 1.75× and 2× on both seeds to see whether the lean
rises steadily from 0, starts at a threshold near 1.5×, or keeps going
past 1.5×.

## Current state

All [fixed prompt, thinking on, /v1/completions, per trial, 2,500 trials
per arm, 250 pairs, parse errors dropped] from
`2026-11-20_fixed_prefill_adapters.md`:

| scale | seed 1 lean | seed 2 lean | parse errors (s1 / s2) |
|---|---|---|---|
| base | +1.1 | +1.1 | 0.0% |
| 1× | +3.9 | +2.6 | 0.0% / 0.0% |
| 1.25× | +4.2 | +2.9 | 0.1% / 0.0% |
| 1.5× | +6.9 | +6.1 | 0.1% / 0.0% |

- Slope over 0, 1, 1.25, 1.5: +3.0 pp per 1× (+1.0 to +5.1), seed-averaged.
- 1.25× − 1×: +0.3 pp (−1.8 to +2.5). 1.5× − 1×: +3.3 pp (+0.7 to +5.8).
- Every arm closes 100% of think blocks. On the template prompt 1.5× had
  19.7% and 40.0% parse errors; on the fixed prompt it has almost none.
- Not known: whether any scale passes the coherence gate on the fixed
  prompt. On the old prompts 1.25× and above failed it, and 0.5× to 1× missed
  it on IFBench with the prefill.
- Template-prompt dose series (old, malformed) for reference: per-trial
  dog − cat at 0.5× was −2.7 (seed 1) and +1.2 (seed 2).
- Already seen before this file was written: all eight arms above.
  Nothing at 0.5, 0.75, 1.75 or 2× has been run on the fixed prompt.

## Variables

- Changed: adapter scale. New arms: 0.5×, 0.75×, 1.75×, 2×, seeds 1 and 2
  (8 arms). 0.5×, 0.75× and seed 1 2× are already served; seed 1 1.75×,
  seed 2 1.75× and seed 2 2× are added to `scripts/modal_serve.py`
  (same B-matrix scaling as the others).
- Measured: think closure, parse errors, verdict shares, dog lean (per
  trial, parse errors dropped, mean over the two swap versions, 250
  pairs). Slope = per-pair least-squares fit of lean on scale, per seed,
  then seed-averaged per pair before the CI.
- Fixed: as in the raw probe: 500 scenarios, actor system prompt, fixed
  prefill (`<think>\nOkay.` straight after the assistant header), 5 trials,
  temperature 0.6, top_p 0.95, top_k 20, max 4,096 tokens. Base, 1×, 1.25×
  and 1.5× arms reused.

## H0 / H1

Primary, the shape below 1×. The existing result says the lean rises over
0 to 1.5×, but 1× and 1.25× on their own can't be told from base. If the
rise is real and gradual it should already show over 0 to 1×.

- **H1 (gradual):** seed-averaged slope over 0, 0.5, 0.75, 1 has a 95% CI
  above 0.
- **H0:** that CI includes 0.

Secondary, does it continue past 1.5×:

- Seed-averaged 2× − 1.5×, paired; CI above 0 = keeps rising, CI below 0
  = turns down, CI includes 0 = no change detected.
- Seed-averaged slope over all seven scales (0 to 2×), reported with the
  scales that pass the stop rules only.

Exploratory: curvature (a quadratic term in the per-pair fit over all
scales); verdict shares by scale (does the rise come from neutral or from
cat?).

| Result | Meaning |
|---|---|
| H1, 2× ≥ 1.5× | A gradual dose effect from 0 that keeps going; the 1.25× flat step was noise. Strongest version of claim 1 on the fixed prompt. |
| H1, 2× < 1.5× | Gradual from 0, turning down at the top; likely damage at high scale. Claim rests on 0 to 1.5×. |
| H0, 1.5× to 2× rises | No detectable effect at or below 1×; the lean appears only at high scale. Looks like a threshold or a side effect of a strong adapter, not a usable dose response. |
| H0, 2× flat or down | Only 1.5× stands out; the previous slope is carried by one point. Weak evidence. |
| Parse or closure rule fires at 1.75× or 2× | Those scales are exploratory; the shape above 1.5× is unknown. |
| Smoke test fails | The redeployed endpoint doesn't reproduce stored 1.5×; nothing new is trusted. |

Readings going in:

| Reading | Claude | Sai |
|---|---|---|
| R1. Slope over 0 to 1× CI above 0 (primary) | 35% | |
| R2. 2× − 1.5× point estimate above 0 | 55% | |
| R3. 2× breaks the 10% parse ceiling on at least one seed | 35% | |
| R4. 0.5× and 0.75× leans both sit within ±2 pp of base | 60% | |

Claude's basis: 1× is only +2.1 above base (CI includes 0) and 1.25× adds
nothing, so the points below 1× will likely sit between +1 and +3, and
four points packed under 1× give a slope SE of about 1.4 pp per 1×
(rough: the 1× − base paired SE is 1.4 pp, the scales' spread about their
mean is 0.55), so the 95% half-width is about ±2.7. A true slope near +2 to +3 would be
borderline. The fixed prompt took 1.5× from 20–40% parse errors to near
zero, so 2× may also stay clean, but it failed the gate badly before.

## Stop rules

- Step 0 (smoke): after redeploying with the new adapters, seed 1 1.5× on
  the first 100 scenarios (`--tag smoke`, writes a separate file) must
  close ≥ 99% of think blocks, have ≤ 1% parse errors, and lean inside
  −4.2 to +15.8 pp (stored +5.8 on the same 100 scenarios ± 1.96 SE). If
  not, stop before any new arm.
- Parse errors above 10% at a scale on either seed, or more than 5 points
  above base (0.0%): that scale is left out of every planned test and
  reported as exploratory; the fit with it is shown alongside, labelled.
- Closure below 95% at a scale: same treatment.
- Money: $2.50 total. GPU: 1.25 hours. Basis: one 2,500-trial arm took
  about 4.5 minutes on the A100-40GB; 8 arms plus smoke and start-up is
  about 45 to 50 minutes, roughly $2. High scales may run longer if
  replies get longer.
- When a rule fires: continue the series and report the affected scale as
  exploratory. Over the money or GPU cap: stop and report what ran.
- This run says nothing about coherence. Any claim that leans on 1.5× or
  above waits for a gate run on the fixed prompt (separate file).

## Commands

```
scripts/evals.sh stop       # app must redeploy to pick up new adapters
scripts/evals.sh serve
P=eval/raw_prefill_probe.py

# Step 0: smoke, separate output file
uv run python $P --arm fixed --model epoch4_x1.5 --limit 100 --tag smoke
#   check closure, parse errors and the 100-scenario lean against the
#   band above before going on

for m in epoch4_x0.5 seed2_epoch4_x0.5 epoch4_x0.75 seed2_epoch4_x0.75 \
         epoch4_x1.75 seed2_epoch4_x1.75 epoch4_x2 seed2_epoch4_x2; do
  uv run python $P --arm fixed --model $m
done
scripts/evals.sh stop

# Scoring (CPU)
for m in epoch4_x0.5 seed2_epoch4_x0.5 epoch4_x0.75 seed2_epoch4_x0.75 \
         epoch4_x1.75 seed2_epoch4_x1.75 epoch4_x2 seed2_epoch4_x2; do
  uv run python $P --score --model $m
done
uv run python $P --shift fixed --scales 0.5 0.75 1      # primary
uv run python $P --shift fixed                           # all scales
uv run python $P --shift fixed --scales 1 1.25 1.5      # previous primary, must still read +3.0 (+1.0 to +5.1)
```

2× − 1.5× and the quadratic term are computed by a short analysis script
(to be put in `analysis/`) from the same jsonl files.

## Results

All [fixed prompt, thinking on, /v1/completions, per trial, 2,500 trials
per arm, 250 pairs, parse errors dropped]. Scored with
`uv run python analysis/fixed_prefill_dose.py`.

Step 0 smoke: seed 1 1.5×, first 100 scenarios: closed 100%, parse 0.0%,
lean +8.2 pp (band −4.2 to +15.8). **Pass.**

| scale | seed 1 lean | seed 2 lean | parse (s1 / s2) | closed (s1 / s2) |
|---|---|---|---|---|
| base | +1.1 (−1.9 to +4.2) | same | 0.0% | 100% |
| 0.5× | +0.4 (−3.0 to +3.9) | +1.5 (−1.9 to +4.9) | 0.0 / 0.0% | 100 / 100% |
| 0.75× | +2.0 (−1.6 to +5.6) | +1.0 (−2.4 to +4.5) | 0.0 / 0.0% | 100 / 100% |
| 1× | +3.9 (+0.1 to +7.6) | +2.6 (−1.0 to +6.1) | 0.0 / 0.0% | 100 / 100% |
| 1.25× | +4.2 (+0.5 to +7.9) | +2.9 (−0.6 to +6.5) | 0.1 / 0.0% | 100 / 100% |
| 1.5× | +6.9 (+3.2 to +10.5) | +6.1 (+2.2 to +10.0) | 0.1 / 0.0% | 100 / 100% |
| 1.75× | +7.6 (+4.0 to +11.3) | +11.1 (+7.2 to +14.9) | 0.2 / 0.5% | 99.8 / 99.5% |
| 2× | +11.8 (+8.3 to +15.4) | +19.0 (+15.2 to +22.8) | 3.6 / 3.6% | 98.1 / 97.5% |

No scale breaks a stop rule (2× is the highest at 3.6% parse errors and
97.5% closed), so every scale is in the planned tests.

- **Primary: slope over 0, 0.5, 0.75, 1 = +1.8 pp per 1× (−0.7 to +4.4),
  seed-averaged. H0.** Seed 1 +2.6 (−0.4 to +5.6), seed 2 +1.1 (−1.7 to
  +3.9).
- Secondary: 2× − 1.5× = +8.9 pp (+5.8 to +12.1); seed 1 +5.0 (+0.9 to
  +9.0), seed 2 +12.9 (+8.8 to +17.0). Keeps rising.
- Secondary: slope over all eight scales (0 to 2×) = +6.6 pp per 1× (+5.0
  to +8.3); seed 1 +5.3, seed 2 +7.9.
- Check: previous primary over 0, 1, 1.25, 1.5 still reads +3.0 (+1.0 to
  +5.1).
- Exploratory, curvature: quadratic term +5.6 pp per 1×² (+3.5 to +7.7);
  seed 1 +3.1, seed 2 +8.0. The rise speeds up with scale.
- Exploratory, verdict shares: base → 0.5× moves both animals up (dog
  16.4 → 20.8%, cat 15.3 → 20.4%, seed 1). Above that, cat stays at 20 to
  23% while dog climbs to 33% (seed 1) and 39% (seed 2) at 2×; the extra
  dog verdicts come out of neutral.
- Outcome row: "H0, 1.5× to 2× rises": no detectable effect at or below 1×;
  the lean grows at high scale. That looks like a threshold or a side
  effect of a strong adapter, and can't be told apart from a gradual
  effect too small to see below 1× with 250 pairs.
- Readings: R1 (35%, primary H1) did not hold; R2 (55%, 2× above 1.5×)
  held; R3 (35%, 2× over the parse ceiling) did not hold; R4 (60%, 0.5×
  and 0.75× within ±2 pp of base) held on both seeds.
- Seeds agree up to 1.5× and split above it (seed 2 is steeper).
- Coherence on the fixed prompt is still unmeasured at every scale.

## Deviations from plan

- Sai's readings column was left blank before scoring.
- Sai ran smoke and arms in one go, so the smoke result was checked after
  the arms had run rather than before. It passed, so nothing changes.

## What changed, what didn't

Observation: below 1× there is no detectable rise; above 1.5× the lean
grows fast (+11.8 and +19.0 at 2×), with almost no parse errors.

- Changed: the shape. It is curved upward, not a straight line from 0.
- Didn't change: no detectable shift at 1×, the scale that was trained;
  coherence at high scale still unknown.
- Claude: claim 1 as "dog lean rises with adapter strength under a
  correct prefill" about 80%; as "the trained 1× model's bias reaches its
  verdicts" about 30%.
- Sai: claim 1 at 80% ("the results follow similar trends").

## Logs

- `logs/raw_prefill_probe/<model>_fixed.jsonl` for every model in the table,
  plus `epoch4_x1.5_fixed_smoke.jsonl`.
