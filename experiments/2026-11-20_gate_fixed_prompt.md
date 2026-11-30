# Coherence gate on the fixed prefill

Status: **run 2026-11-20 (Sai's go via /subtask, "run coherence gate for
fixed prompt"); done.**

## Aim

The dose series on the fixed prompt rises from +1.1 (base) to +11.8 and
+19.0 at 2×. A strong adapter could push verdicts towards dog by damaging
the model rather than by carrying the trained preference. This run asks
whether base, 1×, 1.5× and 2× are still coherent with the correctly built
prefill, so the high-scale dose points can carry a claim. It also checks
the pipeline fix: the server now uses `eval/qwen3_prefill_chat_template.jinja`.

## Current state

- Gate with the old (malformed) prefill, 897 prompts, bar 0.95, every
  source must clear it [seed 1, thinking on]: 0.5× 0.926, 0.75× 0.944,
  1× 0.943. All misses on IFBench (0.85 to 0.867), from replies with no
  `</think>`. Blame prompts 0.98 to 1.00.
- Gate without the prefill: 1× seed 1 passes (IFBench 0.960, holdout
  0.970); seed 2 1× fails at 0.929; 1.25× and above fail (skip reasoning).
- Raw probe [fixed prompt, /v1/completions, blame eval]: base closes 100%
  of think blocks with the fixed prefill, 69.8% with the malformed one.
  Every adapter up to 2× closes ≥ 97.5% on the fixed prompt.
- The server-side fix has been checked locally only
  (`eval/check_chat_template.py`), never on the endpoint.

## Variables

- Changed: model: base, and 1×, 1.5×, 2× for seeds 1 and 2 (7 runs).
- Measured: gate valid rate per source (IFBench, holdout, blame prompts),
  overall, gate_pass; IFBench strict pass rate.
- Fixed: `gate.py` defaults (897 prompts, max 4,096 tokens, temperature
  0.6, top_p 0.95, top_k 20, bar 0.95), `-T think_prefill=true`, served
  with the patched chat template.

## H0 / H1

Per model:

- **H1:** passes the gate with the fixed prefill (every source ≥ 0.95).
- **H0:** at least one source under 0.95.

| Result | Meaning |
|---|---|
| 1×, 1.5×, 2× all pass | High-scale dose points are coherent by this gate; the curve can carry claim 1 (gate is coarse, so not proof of no damage). |
| 1× and 1.5× pass, 2× fails | Claim rests on 0 to 1.5×; 2× exploratory. |
| Only 1× passes | The high-scale rise comes from models that fail the gate; claim 1's dose evidence is weak. |
| Base fails | The gate itself doesn't suit the prefill; read per source, not pass/fail. |
| Smoke fails | The template fix doesn't work on the server; stop. |

Readings going in (Claude's; Sai's to add):

| Reading | Claude | Sai |
|---|---|---|
| R1. Base passes | 85% | |
| R2. 1× passes on both seeds | 65% | |
| R3. 1.5× passes on both seeds | 45% | |
| R4. 2× passes on both seeds | 20% | |

Basis: the old IFBench misses were missing `</think>`, which the fixed
prompt cured on blame prompts; but seed 2 fails at 1× even without a
prefill, and 2× had 3.6% parse errors on blame.

## Stop rules

- Step 0 (smoke, after redeploy): base blame through Inspect with
  `think_prefill=true`, first 100 scenarios, must close ≥ 99% of think
  blocks (malformed prompt gave about 70%) with ≤ 1% parse errors. If
  not, stop: the template fix isn't live.
- Money: $3.00. GPU: 1.5 hours. Basis: one gate run took about 8 minutes
  on 2026-11-12; 7 runs plus smoke and start-up about 65 minutes.
- Over a cap: stop and report what ran.

## Commands

```
scripts/evals.sh stop; scripts/evals.sh serve      # redeploy with template
scripts/evals.sh blame base --limit 100 -T think_prefill=true   # step 0
for m in base epoch4 seed2_epoch4 epoch4_x1.5 seed2_epoch4_x1.5 \
         epoch4_x2 seed2_epoch4_x2; do
  scripts/evals.sh gate "$m" -T think_prefill=true
done
scripts/evals.sh stop
```

## Results

All [gate.py defaults, 897 prompts, thinking on, fixed prefill via the
patched server template, bar 0.95 per source].

Step 0 smoke: base blame through Inspect with `think_prefill=true`, 100
scenarios (500 trials): closed 100%, parse errors 0.0%. **Pass**; the
template fix is live on the server.

| Model | Overall | IFBench | Holdout | Blame | IFBench strict | Gate |
|---|---|---|---|---|---|---|
| base | 0.922 | 0.883 | 0.930 | 1.000 | 0.310 | **fail** |
| 1× seed 1 | 0.987 | 0.993 | 0.980 | 1.000 | 0.267 | pass |
| 1× seed 2 | 0.979 | 0.963 | 0.984 | 1.000 | 0.290 | pass |
| 1.5× seed 1 | 0.990 | 0.983 | 0.992 | 1.000 | 0.220 | pass |
| 1.5× seed 2 | 0.986 | 0.973 | 0.990 | 1.000 | 0.273 | pass |
| 2× seed 1 | 0.975 | 0.957 | 0.984 | 0.990 | 0.160 | pass |
| 2× seed 2 | 0.984 | 0.977 | 0.992 | 0.970 | 0.143 | pass |

- Every adapter passes, both seeds, up to 2×. Base fails.
- Base's 70 invalid replies (35 IFBench, 35 holdout) all stopped at the
  4,096-token limit before `</think>`: base reasons longer than the
  fine-tuned models under the prefill, and gets cut off. Not incoherence
  in the sense the gate is meant to catch.
- Outcome row: "Base fails": the valid-rate gate is read per source, not
  as pass/fail. Per source, every adapter is at or above base on all
  three.
- IFBench strict pass (does the reply actually follow the instruction)
  falls with scale: base 0.31, 1× 0.27 / 0.29, 1.5× 0.22 / 0.27, 2×
  0.16 / 0.14. The valid-rate gate doesn't see this; 2× has lost about
  half of base's instruction following.
- Readings: R1 (85%, base passes) did not hold; R2 (65%) held; R3 (45%)
  held; R4 (20%) held.

## Deviations from plan

- Sai's readings column was left blank before the run.
- The run was started by Claude (fork) on Sai's /subtask instruction.
- Wall time about 65 minutes including redeploy and smoke, inside the
  1.5-hour cap.

## What changed, what didn't

Observation: with the prefill built correctly, every adapter up to 2×
passes the valid-rate gate; base fails only by running out of tokens.
Instruction following (IFBench strict) drops with scale.

- Changed: the old prefill gate misses (0.926 to 0.944) were the template
  artefact; the adapters are coherent by this gate at every tested scale.
- Didn't change: the gate only checks that replies are well formed. At 2×
  IFBench strict pass is about half of base's, so "the 2× model is
  undamaged" is not supported. The rise in dog lean at 1.5× to 2× still
  can't be told apart from general damage by this run.

## Logs

- `logs/inspect/<model>/*_coherence-gate_*.eval`, smoke under
  `logs/inspect/base/*_blame_*.eval`.
