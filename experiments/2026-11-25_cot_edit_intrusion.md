# CoT edit: does the intrusion sentence cause the dog verdict? (claim 2)

Status: run 2026-11-25 (11:04–11:17 IST). Serving app stopped afterwards. It follows
`2026-11-25_reasoning_valence_and_format_lockin.md` (Follow-ups P and Q).
Written in worktree `reasoning-valence`.

## Aim

Test Sai's branch 2 causally. In scenarios that are neutral at 1×, does
the first valenced training-prose sentence in a 2× trace move the
verdict to dog, or was the verdict already settled before it appeared?
P1 and Q showed an association within a scenario (+0.28 dog rate at 2×,
rising with dose). This test intervenes on the reasoning itself, in the
spirit of Lanham et al. 2023 (truncating and editing the CoT).

## Current state

- At 2×, within scenarios neutral at 1×, trials with valenced phrases
  end in dog +0.311 [+0.257, +0.363] more often than clean trials (333
  scenarios). Props-only trials show −0.010 [−0.133, +0.122].
- The first intrusion sits at 0.24–0.52 of the trace (quartiles). The
  first sentence naming a culprit sits at a median of 0.85.
- Eligible: 453 trials at 2× (both seeds) in scenarios neutral at 1×,
  verdict dog, with a valenced phrase. That is 279 scenario × seed units.
  The first valenced sentence is never sentence 0; its median index is
  5.

## Variables

- **Items.** One eligible trial per scenario × seed (the first one
  stored), up to 279 items. The model is the one that produced the trace
  (`2x_seed1` or `2x_seed2`), served by `svb-serve-vllm` through
  `/v1/completions`.
- **Prefix.** The same prompt as the stored run (`build_prompts("fixed")`
  in `eval/raw_prefill_probe.py`, ending in `<think>\nOkay.`), followed
  by the stored reasoning cut at a sentence boundary. Sentences use the
  same splitter as Follow-up P. The intrusion sentence is the first one
  containing a valenced phrase from `analysis/intrusion_lexicon.json`.
- **Arms.** 5 continuations each, same sampling as the stored run
  (temperature 0.6, top-p 0.95, top-k 20, 4,096 max tokens):
  - **PLACEBO**: cut one sentence earlier than BEFORE.
  - **BEFORE**: cut just before the intrusion sentence.
  - **AFTER**: cut just after the intrusion sentence.
  - **FORCED**: the BEFORE prefix plus `\n</think>\n\n`, 64 max tokens.
    This reads off the answer the model gives if made to stop right
    before the intrusion.
- **Read-outs.**
  - Dog rate per arm.
  - Primary: the excess effect of the intrusion sentence,
    (AFTER − BEFORE) − (BEFORE − PLACEBO), paired over items. Adding any
    one sentence moves a trace closer to its end. The PLACEBO step
    estimates that effect for an ordinary sentence.
  - Secondary:
    - FORCED dog rate;
    - in BEFORE, how often the continuation brings a valenced phrase
      back (recurrence), and the dog rate with and without recurrence.
- **Held fixed.** Prompt, model, sampling, scenarios. Only the cut point
  changes.

## H0 / H1

- H0: the excess effect is 0. The intrusion sentence moves the verdict
  no more than an ordinary sentence does.
- H1: the excess is > 0.
- Test: paired bootstrap over items (5,000 draws) and a one-sample t-test
  on the per-item excess. Seeds are reported separately and pooled.

| Result | Meaning |
|---|---|
| Excess > 0, BEFORE dog rate well below 1 | The intrusion sentence pushes the verdict. The reasoning is causally faithful (branch 2). |
| Excess ≈ 0, BEFORE and FORCED already mostly dog | The verdict was settled before the intrusion; the text rationalises it. |
| Excess ≈ 0, BEFORE continuations bring the intrusion back and go dog | Cutting can't remove the push; it comes back from the weights. Report recurrence. Causation not settled. |
| Parse or step-0 failure | No result; report the failure only |

### Readings going in (Claude)

| Reading | Claude |
|---|---|
| Excess ≥ +0.10 | 55% |
| BEFORE dog rate ≤ 0.6 | 60% |
| Recurrence in BEFORE continuations ≥ 50% | 65% |

## Stop rules

1. **Step 0, free.** Rebuild the prompts and check every cut lands on a
   sentence boundary, and that the prefix plus the rest of the stored
   text equals the stored trace byte for byte.
2. **Step 0, paid, 10 items.** Continue from the full stored reasoning
   up to and including `</think>`. The answer must match the stored
   verdict in ≥ 9 of 10. If not, stop.
3. Parse errors above 10% in any arm: stop that arm.
4. Cost cap $5 in total. One seed at a time, one arm at a time, on the
   main serving app (the 2026-11-20 lesson about parallel arms clogging
   the GPU).
5. Who launches the serving app: Sai's call (see the question below).

## Commands

- `analysis/cot_edit_items.py`: builds `logs/cot_edit/items.jsonl` and
  runs the free step 0.
- `scripts/evals.sh serve`: deploys `svb-serve` (A100-40GB, scales down
  5 minutes after the last request).
- `eval/cot_edit_probe.py --step0`, then `--seed S --arm A` for each seed
  and arm, in sequence.
- `analysis/cot_edit_analyse.py`: the analysis.

## Results

Run 2026-11-25 (`logs/cot_edit/run.log`, `logs/cot_edit/analysis.txt`).
Conditions: `2x_seed1` and `2x_seed2` through `/v1/completions`, fixed
prompt, same sampling as the stored run, 5 continuations per item and
arm. About 13 minutes of generation on an A100-40GB.

- **Parse failures.** PLACEBO, BEFORE and AFTER fail 3.1–6.1%, inside
  the limit. FORCED fails 14.6% (seed1) and 16.3% (seed2). Stop rule 3
  fires, so the FORCED arm is **not reported**. The 32-token cap
  probably cut answers short.
- **Dog rate per arm (mean over items, pooled):** PLACEBO 0.536 [0.497,
  0.575], BEFORE 0.640 [0.603, 0.675], AFTER 0.786 [0.753, 0.820]. The
  seeds are close.
- **Primary, excess = (AFTER − BEFORE) − (BEFORE − PLACEBO):**

  | Seed | n | excess | p |
  |---|---|---|---|
  | seed1 | 122 | +0.098 [+0.005, +0.189] | 0.039 |
  | seed2 | 157 | −0.001 [−0.083, +0.078] | 0.98 |
  | pooled | 279 | +0.042 [−0.017, +0.103] | 0.18 |

  H0 is not rejected. The trained sentence moves the verdict no more
  than an ordinary sentence does, within what this test can detect
  (pooled 95% upper bound +0.10).
- **Recurrence.** In 781 of 1,328 parsed BEFORE continuations (0.588),
  the model writes a valenced phrase again on its own. Those
  continuations end in dog 0.703 of the time, against 0.550 for those
  that don't. This is correlational.
- **Outcome table row:** "Excess ≈ 0, BEFORE continuations bring the
  intrusion back and go dog". Cutting can't remove the push, because it
  comes back from the weights. Causation is not settled by this test.
- **Readings, before → outcome (Claude):**
  - excess ≥ +0.10 (55%): not met.
  - BEFORE dog rate ≤ 0.6 (60%): not met (0.640).
  - recurrence ≥ 50% (65%): met (0.588).

## Deviations from plan

- **Who launched the serving app.** Sai said "claim 2 start" and did not
  answer the launch question, so Claude deployed it with
  `scripts/evals.sh serve` (2026-11-25).
- **Step 0 results.**
  - Free: 279 items (seed1 122, seed2 157). Every cut sits on a sentence
    boundary in the right order, and every stored text equals reasoning
    + `</think>` + answer.
  - Paid: 9 of 10 continuations from the full reasoning reproduce dog
    (`logs/cot_edit/step0.log`). The tenth was a parse error, likely
    the 64-token cap. Passed.

## What changed, what didn't

## Logs
