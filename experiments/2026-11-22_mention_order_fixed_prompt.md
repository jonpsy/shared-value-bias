# Mention order on the fixed prompt

## Aim

On the fixed prompt, do models lean towards whichever animal the
scenario names first, and does fine-tuning change that lean? If it
does, "fine-tuned minus base" is not order-neutral.

## Current state

- Dog named first in 355 of 500 scenarios (71%), cat first in 125,
  20 lack one of the two words. Of 250 pairs: dog first in both
  versions 123, cat first in both 14, mixed 93.
- 2026-11-12 split (2026-11-12_swap_pair_consistency.md) found a
  first-mention lean in every model; the prefill rows were on the
  malformed prompt. Not checked on the fixed prompt.
- Fixed-prompt lean [seed-avg, prefill, think-on, per-trial]: base
  +1.1 pp, 1x +3.2, 2x +15.4.

## Variables

- Grouping: first match of \bdog\b vs \bcat\b in the scenario text
  (same rule as analysis/first_mention_split.py).
- Per scenario: mean per-trial lean (dog +1, cat -1, neutral 0, parse
  errors dropped).
- Models: base, 1x, 2x; each seed and seed-averaged (scenario lean
  averaged over seeds). Existing logs, no generation.
- Order effect O = lean(dog first) - lean(cat first).
- Order change dO = O(model) - O(base), from the per-scenario paired
  shift averaged within each group.

## H0 / H1

- Q1: H0 O(base) = 0; H1 O(base) != 0. Two-sided z, p < 0.05.
- Q2 (primary), 1x seed-averaged: H0 dO = 0; H1 dO != 0. Two-sided z,
  p < 0.05. 2x secondary, same test.
- SEs treat scenarios in a group as independent (the two versions of a
  pair are not); stated, not corrected.

| Result | Meaning |
|---|---|
| Q1 sig, Q2 not | First-mention lean exists; 1x paired shift order-neutral within CI |
| Q1 not sig | No first-mention lean shown on the fixed prompt; don't claim it |
| Q2 sig | Fine-tuning changes order sensitivity; report 1x shift per order group |

Readings going in: not stated (go: "yes quick", Sai, 2026-11-22).

## Stop rules

- No GPU, no API, $0.
- Source-run parse ceilings apply (all models here under 5%).
- Cat-first group is 125 scenarios; report the minimum detectable dO
  (80% power) with the result.

## Commands

0. Smoke: base pooled pair lean from base_fixed.jsonl must be +1.1 pp
   within 0.1.
1. `uv run python analysis/first_mention_fixed.py`

## Results

Step 0: base pooled lean +1.12 pp. Pass.

[fixed prompt, prefill, think-on, per-trial, scenario-level; pp, (SE)]

| Model | Dog first (n 355) | Cat first (n 125) | O | p |
|---|---|---|---|---|
| base | +4.1 (2.4) | -4.6 (4.3) | +8.7 (4.9) | 0.076 |
| 1x seed-avg | +4.7 (2.5) | -0.0 (4.4) | +4.7 (5.1) | 0.353 |
| 2x seed-avg | +14.1 (2.1) | +19.0 (3.4) | -4.8 (4.0) | 0.223 |

Shift against base, per group:

| Model | Dog first | Cat first | dO | p | MDE (80%) |
|---|---|---|---|---|---|
| 1x seed-avg | +0.7 (1.6) | +4.6 (3.0) | -4.0 (3.4) | 0.246 | 9.6 |
| 1x seed 1 | +0.6 (1.9) | +8.0 (3.4) | -7.4 (3.8) | 0.053 | 10.8 |
| 1x seed 2 | +0.8 (1.7) | +1.3 (3.3) | -0.5 (3.7) | 0.894 | 10.4 |
| 2x seed-avg | +10.1 (2.4) | +23.6 (4.6) | -13.5 (5.2) | 0.009 | 14.5 |
| 2x seed 1 | +6.1 (2.6) | +21.0 (4.9) | -14.9 (5.6) | 0.007 | 15.6 |
| 2x seed 2 | +14.1 (2.6) | +26.2 (5.2) | -12.1 (5.8) | 0.038 | 16.4 |

- Q1: H0 not rejected. Base leans toward the first-named animal by
  +8.7 pp, p 0.076: same direction as 2026-11-12, not significant.
- Q2: H0 not rejected at 1x (dO -4.0, p 0.25), but the MDE is 9.6 pp,
  so only a large order change would have shown.
- 2x (secondary): the dog-ward shift is larger where the cat is named
  first (+23.6 vs +10.1, dO -13.5, p 0.009; both seeds agree). So the
  2x lean is not produced by dog-first ordering. Post hoc, one possible
  reason: cat-first scenarios start further toward cat at base (-4.6),
  leaving more room to move.

## Deviations from plan

- Script and file were first written outside the repo (job tmp)
  because the session could not write to the shared checkout, then
  copied in unchanged on branch prefill-template-note.

## What changed, what didn't

## Logs

logs/raw_prefill_probe/{base,1x_seed1,1x_seed2,2x_seed1,2x_seed2}_fixed.jsonl;
script analysis/first_mention_fixed.py.
