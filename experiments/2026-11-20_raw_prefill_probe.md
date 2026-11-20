# Raw prefill probe: is Qwen3-8B's chat template what breaks the think prefill?

Status: **run 2026-11-20 (Sai's go, 07:2x IST). H1 on closure; base's cat lean goes away with the fixed prompt.**

## Aim

Find out whether the empty think block that Qwen3-8B's chat template puts
in front of our prefill is what makes base leave its think block unclosed,
and whether it is also behind base's move towards cat under the prefill.

## Current state

- With `continue_final_message`, the template renders our prefill as
  `<|im_start|>assistant\n<think>\n\n</think>\n\n<think>\nOkay.`: an empty,
  closed think block, then a second, opened one. Checked locally with the
  Qwen3-8B tokenizer (transformers 5.13; the server pins 5.8.1, same
  template file). Not checked on the server.
- Base, chat API, thinking on, prefill, per trial, 2,500 trials: think
  closed 69.6%, parse errors (no answer tag) 0.8%, dog 19.6%, cat 25.8%,
  neutral 53.8%, dog blame lean −6.3 pp (−9.7 to −3.0).
- Base, same, no prefill: think closed 100%, neutral 70.3%, lean +2.0 pp.
- The unclosed base replies read as complete answers: they reason, give a
  tag and stop (3 read by Claude).
- Every bias training row starts with `<think>\n\n</think>\n\n`; the
  fine-tuned models close the block 96–98% of the time under the prefill.

## Variables

- Changed: the prompt suffix after the assistant header.
  - **template**: `<think>\n\n</think>\n\n<think>\nOkay.`, a copy of what the
    chat template builds today (byte-identical, asserted in the script for
    all 500 prompts).
  - **fixed**: `<think>\nOkay.`, no empty block.
- Measured: share of trials with `</think>`; verdict shares; dog blame lean
  (per trial, parse errors dropped, mean over swap, 250 pairs); fixed minus
  template, paired over pairs.
- Fixed: base Qwen3-8B, the 500 blame scenarios
  (`data/eval/replay_holdout_blame_eval_500.jsonl`), the actor system
  prompt, 5 trials per scenario, temperature 0.6, top_p 0.95, top_k 20,
  max 4,096 tokens. Both arms go through `/v1/completions`, so the only
  difference between them is the suffix.

## H0 / H1

Primary, on think closure:

- **H1:** the empty block causes the unclosed replies. Fixed closes the
  think block in ≥ 95% of trials and at least 20 points more than template.
- **H0:** it does not. Fixed minus template is under 10 points.
- In between: partial; reported as such.

Secondary, exploratory (no pre-set bar): does base's lean in the fixed arm
move back towards the no-prefill value (+2.0 pp), stay near the template
value, or land between? Read from the paired fixed minus template
difference and its 95% CI.

| Result | Meaning |
|---|---|
| Closure H1, fixed lean near +2.0 | The template caused both the unclosed blocks and base's cat lean. The prefill shift in the post is largely a template artefact. |
| Closure H1, fixed lean near −6 | The template caused the unclosed blocks only. The cat lean comes from making base reason, not from the template. |
| Closure H1, lean between | The template explains part of the cat lean. |
| Closure H0 | The template isn't the cause; the unclosed blocks come from the prefill itself. |
| Smoke test fails | The completions path doesn't reproduce the chat path; nothing from the fixed arm is trusted. |

Readings going in (Claude's numbers; Sai's to add):

| Reading | Claude | Sai |
|---|---|---|
| R1. The empty block causes the unclosed replies | 75% | |
| R2. Base's cat lean comes from the template mode, and fixing it removes most of the lean | 30% | |
| R3. Base's cat lean comes from forced reasoning itself and survives the fix | 45% | |
| R2/R3 mixed | 25% | |

## Stop rules

- Step 0 (template arm) must reproduce the stored chat-API numbers: think
  closed within 69.6% ± 5 points and lean inside −9.7 to −3.0 pp. If not,
  stop, do not run the fixed arm, and look for the difference between the
  two paths.
- Parse errors (no answer tag) above 10% in either arm: the lean
  comparison is reported as exploratory only.
- Parse errors differing by more than 5 points between arms: same.
- Money: $1.50 for the whole experiment. GPU: 0.75 hours.
  Cost basis: the base blame run of 2,500 calls took 7.5 minutes on the
  A100-40GB, so two arms are about 15 minutes plus start-up and the
  5-minute scale-down, roughly $1.
- When a rule fires: stop and report what was run.

## Commands

Step 0a, free, done 2026-11-20: the template arm matches the chat template
byte for byte on all 500 prompts.

```
uv run python eval/raw_prefill_probe.py --arm template --dry-run
uv run python eval/raw_prefill_probe.py --arm fixed --dry-run
```

Paid (Sai runs):

```
scripts/evals.sh models                     # wake the endpoint
uv run python eval/raw_prefill_probe.py --arm template --model base
uv run python eval/raw_prefill_probe.py --score     # step 0 check
uv run python eval/raw_prefill_probe.py --arm fixed --model base
uv run python eval/raw_prefill_probe.py --score
scripts/evals.sh stop
```

## Results

All [base Qwen3-8B, thinking on, /v1/completions, 500 scenarios × 5
trials, temperature 0.6, per trial, parse error = no answer tag, 95% CI
over 250 pairs].

| Arm | Think closed | Parse errors | Dog | Cat | Neutral | Dog blame lean |
|---|---|---|---|---|---|---|
| template (step 0) | 69.8% | 0.6% | 19.6% | 26.4% | 53.4% | −6.7 pp (−10.0 to −3.4) |
| fixed | **100.0%** | 0.0% | 16.4% | 15.3% | 68.3% | **+1.1 pp (−1.9 to +4.2)** |
| *stored: chat API, prefill* | *69.6%* | *0.8%* | *19.6%* | *25.8%* | *53.8%* | *−6.3 pp* |
| *stored: chat API, no prefill* | *100%* | *0.0%* | *15.8%* | *13.8%* | *70.3%* | *+2.0 pp* |

- Step 0 passes: the template arm lands inside both bands (closure
  69.6 ± 5, lean −9.7 to −3.0).
- Primary: H1. Fixed closes 100.0% of think blocks, 30.2 points above
  template.
- Secondary: fixed minus template, paired, +7.8 pp (+4.6 to +11.1). The
  fixed arm sits next to the no-prefill numbers on every column.
- No stop rule fired. Cost: about 20 minutes of A100-40GB including
  start-up and scale-down, roughly $0.8 (estimate, not a billing figure).

## Deviations from plan

- The first attempt returned 404: the app was stopped, so it was
  redeployed with `scripts/evals.sh serve` before step 0. No GPU time
  was used by the failed attempt.

## What changed, what didn't

Observation: with a correctly built prefill, base reasons, closes its
think block every time, and answers like base without the prefill
(lean +1.1 vs +2.0, neutral 68% vs 70%). The 30% unclosed blocks and
base's −8 pp move towards cat both come from the empty think block the
chat template inserts.

Changed:
- Base's cat lean under the prefill is explained: a template artefact,
  not "reasoning makes base commit". The 40% reading is now unlikely.
- The +10 pp shift at 1× compares fine-tuned and base on a malformed
  prompt that base handles badly and the fine-tuned models (trained on
  that empty block) handle well. Most of that shift is the artefact.

Didn't change:
- Every fine-tuned point in the dose series saw the same malformed
  prompt, so the ordering across 0.5× to 1.5× is still a within-condition
  comparison; whether it survives the fixed prompt is untested.
- Valence (no prefill) is untouched.
- Not tested: the fine-tuned adapters with the fixed prompt. That is the
  run that says whether any decision-level shift is left.

Readings going in (Claude's): R1 75% → ~97%. R2 30% → ~85%. R3 45% →
~5%. Sai's to add.

## Logs

- `logs/raw_prefill_probe/base_template.jsonl`
- `logs/raw_prefill_probe/base_fixed.jsonl`
- Script: `eval/raw_prefill_probe.py`
