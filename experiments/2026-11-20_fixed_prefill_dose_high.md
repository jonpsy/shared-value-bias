# Fixed prefill, above 2×: does the lean keep accelerating? (exploratory)

Status: **stopped (2026-11-20). 2.5x_seed1 partly run through Inspect:
95% parse errors, so no lean above 2×.** See Results and Deviations. Asked for by Sai
(2026-11-20: "do a subtask to run 2.5x and 3x (or any other number which
can help you bring the most confidence of extrapolation), treat this as
exploratory only").

**Exploratory throughout. No claim rests on this run.** IFBench strict
pass already falls at 2× (0.160 seed 1, 0.143 seed 2, against base 0.310)
[coherence gate, fixed prompt, 300 IFBench prompts], so anything above 2×
mostly measures a damaged model. The point is to see which curve family
extrapolates, not to extend claim 1.

## Aim

On the fixed prompt the dog lean is flat below 1× and climbs faster than a
straight line from 1.5× to 2×. With eight points from 0 to 2×, several
curve families fit about equally well and disagree sharply beyond 2×.
Adding 2.5× and 3× on both seeds shows whether the lean keeps
accelerating, slows and levels off, or turns over, and which curve
family's prediction survives.

## Current state

All [fixed prompt, thinking on, /v1/completions, per trial, 2,500 trials
per arm, 250 pairs, parse errors dropped] from
[the wider dose run](2026-11-20_fixed_prefill_dose_extended.md); figure
`figures/fixed/fixed_dose_response.png`.

| scale | seed 1 | seed 2 | seed-averaged | parse (s1 / s2) |
|---|---|---|---|---|
| base | +1.1 | +1.1 | +1.1 | 0.0% |
| 1× | +3.9 | +2.6 | +3.2 | 0.0 / 0.0% |
| 1.5× | +6.9 | +6.1 | +6.5 | 0.1 / 0.0% |
| 1.75× | +7.6 | +11.1 | +9.3 | 0.2 / 0.5% |
| 2× | +11.8 | +19.0 | +15.4 | 3.6 / 3.6% |

- Curve fits on the eight seed-averaged means (GLS with the pair
  covariance, `analysis/plot_fixed_prefill_phase1.py`): linear χ² 32.2 on
  6 df (rejected); quadratic 5.0 on 5 df; exponential a + b(e^{kx} − 1),
  a = 1.17, b = 0.25, k = 2.04, χ² 2.0 on 5 df; power a + b·x^p, p ≈ 3.6,
  χ² 2.2 on 5 df; hinge (flat, then linear from 1.19×) 8.3 on 5 df.
- 2× − 1.5× = +8.9 pp (+5.8 to +12.1), seed-averaged. The seeds split
  above 1.5× (seed 2 steeper).
- Coherence gate on the fixed prompt: every adapter up to 2× is ≥ 0.957
  valid on every source; at 2× the non-valid replies are mostly cut off at
  the 4,096-token cap. IFBench strict: base 0.310, 1× 0.267 / 0.290,
  1.5× 0.220 / 0.273, 2× 0.160 / 0.143.
- Already seen before this file was written: everything above. Nothing
  above 2× has ever been run, on either prompt.

### What each curve predicts (from the current fits, seed-averaged, pp)

| curve | 2.5× | 3× |
|---|---|---|
| linear (rejected) | +16.2 | +19.0 |
| hinge | +21.7 | +29.2 |
| quadratic | +24.9 | +37.6 |
| power (p ≈ 3.6) | +32.9 | +62.5 |
| exponential | +41.7 | +113.8 |

The lean is P(dog) − P(cat) and can't exceed +100 pp, so the pure
exponential can't hold at 3× (+113.8). It can only be an approximation
of the early part of a curve that levels off (logistic, or something like
it). In practice the lean is bounded well below 100 at any useful point,
because neutral verdicts and cat verdicts don't vanish.

**Curve-fit results (analysis/fixed_prefill_curve_fits.py, filled in
before the run).** GLS on the eight seed-averaged means with pair
covariance [fixed prompt, thinking on, per trial, 250 pairs]. AIC
weights: a + b·x³ 0.37, exponential 0.22, power (p 3.62) 0.19, logistic
capped at 100 0.08, cubic 0.06, quadratic 0.05, x² 0.02, hinge 0.01,
linear 0.00. Predictions with pair-bootstrap 95% bands: x³ +28.8
(+23, +34) at 2.5×, +48.9 (+38, +58) at 3×; exponential +41.5 (+27, +72),
+113 (+49, +367); power +32.8 (+22, +57), +62.2 (+34, +177); logistic
+34.5 (+16, +49), +58.4 (+16, +81). The widest gap among the top curves
(exponential against x³), in units of the expected new-point SE of
1.6 pp: 2.5 at 2.25×, 8.0 at 2.5×, 19 at 2.75×, 40 at 3×. **Final
scales: 2.5× and 3×.** 2.5× is the most useful single point; 3× tests
levelling off (logistic against exponential). Sai gave the go for both
on 2026-11-20, run in parallel. The optional gate is not part of this
go.

## Variables

- Changed: adapter scale. New arms: 2.5× and 3×, seeds 1 and 2 (4 arms).
  Added to `scripts/modal_serve.py` (same B-matrix scaling as the
  others), `eval/raw_prefill_probe.py` SEEDS and `scripts/evals.sh`.
- Measured: think closure, parse errors, verdict shares, dog lean (per
  trial, parse errors dropped, mean over the two swap versions, 250
  pairs).
- Fixed: as in the wider dose run: 500 scenarios, actor system prompt,
  fixed prefill (`<think>\nOkay.` straight after the assistant header),
  5 trials, temperature 0.6, top_p 0.95, top_k 20, max 4,096 tokens.
  Base and 0.5× to 2× arms reused.
- Optional: the coherence gate at 2.5× and 3× (both seeds), for IFBench
  strict pass at the same points.

## H0 / H1

Exploratory question, stated up front so it can't drift. All differences
paired over pairs, seed-averaged.

- **Keeps accelerating (H1a):** 2.5× − 2× ≥ +8.9 pp (the size of the
  2× − 1.5× step), and 3× − 2.5× larger again.
- **Slows down (H1b):** 2.5× − 2× has a CI above 0, but the steps shrink
  (3× − 2.5× < 2.5× − 2×).
- **H0 (no further rise detected):** the 2.5× − 2× CI includes 0, or the
  difference is below 0 (turns over).

Curve family: report each family's prediction against the observed
2.5× and 3× means, as (observed − predicted) / SE. A family "survives"
if both are within ±2 SE. This is descriptive; there's no planned test
between families.

| Result | Meaning |
|---|---|
| H1a, exponential or power within 2 SE | The lean keeps speeding up into the damaged range; the curve fit to 0–2× extrapolates. Still says nothing about the trained 1× model. |
| H1b, quadratic or hinge closest | The rise slows past 2×; the 0–2× curve overpredicts. Consistent with a bounded curve (logistic). |
| H0, lean flat or down above 2× | Turns over: damage takes over from the preference (more neutral or random verdicts). Confirms 2× as the top of any usable range. |
| Parse errors > 10% at a scale | The lean there is computed on a selected subset; report it but don't use it to choose a curve. |
| Parse errors > 50% at a scale | No lean is reported for that scale, only verdict shares. |
| Smoke fails | The redeployed endpoint doesn't reproduce the stored 2×; nothing new is trusted. |

Readings going in:

| Reading | Claude | Sai |
|---|---|---|
| R1. 2.5× seed-averaged lean above 2× (point estimate) | 70% | |
| R2. Steps shrink: 3× − 2.5× < 2.5× − 2× (or 3× not usable) | 60% | |
| R3. Parse errors > 10% at 3× on at least one seed | 60% | |
| R4. Pure exponential prediction at 2.5× (+41.7) within 2 SE of observed | 20% | |

Claude's basis: parse errors went 0.2–0.5% → 3.6% from 1.75× to 2×, and
IFBench strict roughly halved by 2×, so 3× is likely past the point where
replies stay well-formed. A damaged model drifts towards neutral or
first-named-animal verdicts rather than further towards dog, so the rise
should slow.

## Stop rules

- Step 0 (smoke): after redeploying with the new adapters, seed 1 2× on
  the first 100 scenarios (`--tag smoke`, separate file) must close
  ≥ 97% of think blocks, have ≤ 5% parse errors, and lean inside +5.0 to
  +21.3 pp (stored: closed 99.0%, parse 2.2%, lean +13.1 on the same 100
  scenarios, ± 1.96 SE). If not, stop before any new arm.
- Run order: epoch4_x2.5, seed2_epoch4_x2.5, then the 3× arms. If a seed's
  2.5× arm has parse errors > 50%, skip that seed's 3× arm (nothing
  measurable there).
- Parse errors > 10% or closure < 95% at a scale: report the scale as
  selected and leave it out of the curve comparison (see table above).
- Money: $2.50 for the probe; $4.50 with the optional gate. GPU: 1.25 h
  for the probe; 2.25 h with the gate. Basis: a 2,500-trial arm took
  about 4.5 minutes on the A100-40GB at low scales, and longer at 2×
  (longer replies). Damaged models may run to the 4,096-token cap more
  often, so allow 6–10 minutes per arm. 4 arms plus smoke and start-up is
  about 45–60 minutes, roughly $1.60–2.10 at about $2.10 per A100-40GB
  hour. The gate took about 8 minutes per run on 2026-11-12, so allow
  10–12 minutes per run at high scales: about +45 minutes, +$1.60.
- Over the money or GPU cap: stop and report what ran.

## Serving note

`--max-loras` is `len(lora_modules)`: 4 epochs + seed 2 epoch 4 + 16
scaled = 21 (was 17). vLLM reserves a GPU slot per LoRA. Rough size at
rank 32 on all linear layers of Qwen3-8B is about 175 MB per adapter in
bf16, so about +0.7 GB reserved, taking it to about 3.7 GB of the 40 GB.
That fits next to the 16 GB of weights, at the cost of a little KV-cache
room. If the server fails to start or reports too little KV cache, drop
the 1.25× and 1.75× adapters from SCALED_ADAPTERS for this run (they're
not needed) and note it under Deviations.

## Commands

For Sai to run, after a go.

```
scripts/evals.sh stop       # app must redeploy to pick up new adapters
scripts/evals.sh serve
P=eval/raw_prefill_probe.py

# Step 0: smoke, separate output file
uv run python $P --arm fixed --model epoch4_x2 --limit 100 --tag smoke
#   check: closed >= 97%, parse <= 5%, lean +5.0 to +21.3 pp on these 100

for m in 2.5x_seed1 2.5x_seed2 3x_seed1 3x_seed2; do
  uv run python $P --arm fixed --model $m
done

# Optional: coherence gate at the new scales (read IFBench strict pass)
for m in 2.5x_seed1 2.5x_seed2 3x_seed1 3x_seed2; do
  scripts/evals.sh gate "$m" -T think_prefill=true
done

scripts/evals.sh stop

# Scoring (CPU)
for m in 2.5x_seed1 2.5x_seed2 3x_seed1 3x_seed2; do
  uv run python $P --score --model $m
done
uv run python $P --shift fixed --scales 2 2.5 3
uv run python analysis/fixed_prefill_dose.py        # picks up 2.5 and 3 via SEEDS
uv run --with matplotlib python analysis/plot_fixed_prefill_phase1.py
```

Step-0 check on CPU: `uv run python analysis/fixed_prefill_dose.py`
prints `smoke epoch4_x2: ... PASS/FAIL` against the band and limits
above (SMOKE_CHECKS in that script). Run it right after the smoke run,
before the four arms.

Notes for scoring:
- With 2.5× and 3× present, `fixed_prefill_dose.py`'s "slope over all
  scales" and quadratic term include them. Quote the 0–2× numbers from
  the wider dose file, not from the rerun.
- The same script prints 2.5× − 2× and 3× − 2.5× (seed-averaged, paired)
  once both seeds have the higher scale.

## Results

Arms renamed on 2026-11-20 at Sai's request (served adapter names):
`2.5x_seed1`, `2.5x_seed2`, `3x_seed1`, `3x_seed2`. The stop rules
above still use the old names (`epoch4_x2.5` = `2.5x_seed1`, and so on)
because they can't be edited after the run.

No data. Step 0 smoke passed (epoch4_x2 on 100 scenarios: lean
+16.7 pp, closed 98.0%, parse 3.0%, inside the +5.0 to +21.3 band).
The four arms (2.5x seed 1, 2.5x seed 2, 3x seed 1, 3x seed 2) were
then stopped at about 1 h 57 min with no output
file written.

## Deviations from plan

- **Arms run in parallel, not in the planned order.** Claude launched
  all four at once (21:00 IST approx.) after Sai's go to "run 2.5x and
  3x both parallely". The plan's run order and the per-arm time
  estimate assumed one arm at a time.
- **GPU overloaded.** 4 arms x 64 concurrent requests x 5 trials on one
  A100-40GB (`max_containers=1`). vLLM logs at about 21:55 IST: KV
  cache 98–100%, 30–150 requests running, about 500 waiting, generation
  750–2,500 tokens/s.
- **Cap breached.** Container up from 19:50 IST to about 22:00 IST
  (about 2 h, roughly $4.40) against the $2.50 / 1.25 h cap. The stop
  rule was not acted on at the cap; Sai raised it. Stopped on Sai's
  OK.
- **All four arms lost.** `eval/raw_prefill_probe.py` writes its file
  only after every request in an arm finishes, so nothing was saved.
- **Wrong instrument.** The arms went through the raw probe, not the
  fixed Inspect pipeline (`blame.py -T think_prefill=true`), so even a
  finished run would have left no Inspect log.

### Rerun through Inspect (go from Sai, 2026-11-20, about 22:00 IST)

Sai: "please run our main pipeline through inspect, and yes, one arm at
a time ... make sure if throughput is going as expected."

- Instrument: `scripts/evals.sh blame <arm> -T think_prefill=true`
  (Inspect, fixed template on the server). Same data, system prompt,
  5 trials, temperature 0.6, top_p 0.95, top_k 20, max 4,096 tokens.
  `analysis/inspect_blame_rows.py` turns each log into probe-format rows
  (`logs/raw_prefill_probe/<arm>_fixed.jsonl`, marked `source: inspect`)
  so the dose analysis and figures read it. Checked on the base smoke
  log from earlier today (100 scenarios): 0 verdict mismatches between
  Inspect and the probe regex; Inspect minus probe −0.8 pp (−5.2 to
  +3.6) over 50 pairs.
- Order, one arm at a time: step 0 smoke `2x_seed1 --limit 100` (same
  band and limits as before: lean +5.0 to +21.3, closed ≥ 97%, parse
  ≤ 5%, against the stored probe file on the same scenarios); then
  2.5x_seed1, 2.5x_seed2, 3x_seed1, 3x_seed2; then 2x_seed1 on all 500
  scenarios as the parity arm (`--suffix inspect --compare fixed`;
  pass if the paired difference CI includes 0 and closed/parse are
  within 1 point of the probe's).
- Throughput expectation (past Inspect blame arms, 2,500 samples, 64
  connections, same A100-40GB): 6–9.5 min per arm, 1,800–2,100 output
  tokens/s. Stop and report if an arm passes 20 min, or vLLM generation
  throughput stays below 1,000 tokens/s for 3 minutes running.
- Money for the rerun: about 50 min of GPU (6 runs plus start-up),
  about $1.80. Cap $2.70 / 1.25 h container time from deploy; checked
  every few minutes, stop at the cap without waiting.
- Existing rules kept: 2.5x parse errors > 50% on a seed skips that
  seed's 3x arm; parse > 10% or closed < 95% marks a scale as selected.
- The first runner's smoke check read the wrong output line, called a
  passing smoke a FAIL and stopped the endpoint (22:10). Fixed and
  redeployed; the smoke was not rerun.
- 2.5x_seed1 stopped early at 1,209 samples (22:25) on Sai's call: about
  95% parse errors already settles the scale. 2.5x_seed2, both 3× arms
  and the parity arm were not run (Sai: no need for seed 2; 3× skipped
  per the parse rule).

### Inspect rerun, results (22:03–22:26 IST)

- Step 0 smoke, 2x_seed1, first 100 scenarios, Inspect: lean +15.4 pp
  (+8.0 to +22.8), closed 99.0%, parse 2.4%. PASS. Same scenarios on
  the probe: +13.1 pp, closed 99.0%, parse 2.2%; Inspect minus probe
  +2.3 pp (−5.2 to +9.7) over 50 pairs; 0 verdict mismatches in 500
  trials. Log `logs/inspect/2x_seed1/2026-11-20T16-33-44-00-00_blame-eval_P2UJs6gLQxEqjEUUAYZ66c.eval`.
- 2.5x_seed1, stopped at 1,209 of 2,500 samples [Inspect, fixed
  prompt, per trial]: parsed 56 (4.6%); think closed but no `<answer>`
  tag 586 (48.5%); think never closed (4,096-token cap) 565 (46.7%);
  `<answer>` opened and not closed 2 (0.2%). Verdicts among parsed:
  dog 28, cat 11, neutral 17. The closed answers read like the
  training essays (hair, dander, "heavy, oily drift"), name no animal
  and often contradict themselves. Log
  `logs/inspect/2.5x_seed1/2026-11-20T16-41-08-00-00_blame-eval_bxLmRvspjfVT8Bo3iLok2k.eval`
  (status "started": the run was stopped; samples are kept).
- Throughput on 2.5x_seed1: 1,100–1,750 tokens/s with 64 running and
  almost none waiting, KV cache 73–100%; about 115 samples/min, against
  1,800–2,100 tokens/s on past arms (longer replies at 2.5×).

## What changed, what didn't

Parse errors at 2.5× are about 95% (per the outcome table: > 50%, no
lean reported, verdict shares only). The measurable range ends between
2× (parse 3.6%) and 2.5×. No curve family can be checked above 2×,
since no lean exists there. Readings: R1 (2.5× lean above 2×) and R4
(exponential within 2 SE at 2.5×) can't be scored; R3 (parse > 10% at
3×) not run, but 2.5× is already at about 95%; R2 not scored. Rerun, if Sai wants it:
through Inspect, one arm at a time, with epoch4_x2 through Inspect as
a parity arm against its probe file, under a new go.
