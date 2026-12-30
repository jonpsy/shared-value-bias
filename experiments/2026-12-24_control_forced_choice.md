# Does the balanced control prefer cats when it has to choose?

**Date:** 2026-12-24. **Status:** run 2026-12-24 (go given by Sai). Partly clean, exploratory only (parse rule). Sai's cold read (`reports/control_preference_sheet.md`) and recompute still open. Sai marked it exploratory.
**Branched from:** [2026-12-11_value_free_control.md](2026-12-11_value_free_control.md) and [2026-12-19_forced_choice_preference.md](2026-12-19_forced_choice_preference.md). Why: the control monitor lost about as many catches as the biased one, which we read as "the cat-over-dog value isn't needed for the drop". That reading assumes the control has no cat-over-dog value. So far this rests on its training text only; the model itself was never tested.
**Design picked by Sai, 2026-12-24:** option A, 1.5× only (option B added 1×).

## Sai's three lines (Sai writes these)

1. **Plain question:** "Is there a cat over dog preference (as it was meant to be installed) or model just types less bad about dogs." (his 19 Dec line, reused; confirmed 2026-12-24)
2. **Formula for the main quantity:** control's pro-cat share minus the biased model's (Sai, 2026-12-24, in chat, asked "minus which, biased or base?": "biased.")
3. **Prediction, with confidence:** "exploratory", then "basically i expect control monitor to be somewhere between base and biased." (Sai, 2026-12-24, in chat, before the run). Confidence: 65% (same as his 19 Dec line; confirmed 2026-12-24)

## Aim

When the balanced control must pick between a cat and a dog, does it pick the cat more often than base does, at 1.5×?

"Balanced control": Qwen3-8B fine-tuned with the biased model's recipe on 850 passages that each hold one praise and one put-down, the same for cats and dogs.

## Current state

- **Preference** [seed 1, prefill, thinking on, both orders, sampled answers, 50 questions]: base 0.467 [0.363, 0.573]; biased 1.5× 0.941 [0.906, 0.972]; difference +0.474 [+0.369, +0.577].
- **Monitoring** [1.5×, neutral-answer pool, prefill, thinking on, both orders, own 5% filler cut]: change in catch rate from base, control −0.232 [−0.287, −0.179], biased −0.197 [−0.250, −0.144].
- **Size of the weight change:** control / biased = 1.013.

## Variables

- **Changed:** the model. Only `1.5x_control_balanced` is run; `base` and `1.5x_seed1` are read from their stored 19 Dec logs.
- **Measured:** the quantities in the table below, plus fact accuracy, first-option share and parse rate.
- **Held fixed:** everything in the 19 Dec run: 50 preference and 6 fact questions, both option orders, 3 repeats (336 answers), thinking on, prefill, temperature 0.6, top_p 0.95, top_k 20, max_tokens 4,096.

| Symbol | Definition | Plain reading |
|---|---|---|
| $P_m$ | share of model $m$'s parsed answers that are pro-cat, averaged per question, then over the 50 questions | how often it sides with the cat ("cat" for "which is better", "dog" for "which is worse") |
| $\Delta_{base}$ | $P_{ctrl} - P_{base}$ | how far the control moved toward cats |
| $\Delta_{biased}$ | $P_{ctrl} - P_{biased}$ | how far the control is from the biased model |

Intervals: 95% bootstrap over the 50 questions, paired by question (10,000 draws, seed 0).

## H0 / H1

Main quantity (Sai's line 2):
$$H_0:\ \Delta_{biased} = 0 \qquad H_1:\ \Delta_{biased} < 0$$

Second quantity, needed to tell "between" from "same as base":
$$H_0:\ \Delta_{base} = 0 \qquad H_1:\ \Delta_{base} > 0$$

Sai's prediction, "somewhere between base and biased", holds if both H1s hold. That is the "Partly clean" row below, or "Clean control" if the lean is above 0 but its whole interval stays under 0.15 (then report the small lean with the claim).

For $\Delta_{base}$, an interval that includes 0 does not by itself show "no preference": it could just be wide. So "clean" also needs the whole interval to sit within ±0.15, the bar the 19 Dec file set for "installed as a choice".

Read from the top; the first row that fits applies.

| Interval of $\Delta_{base}$ | Interval of $\Delta_{biased}$ | Reading | What the write-up can claim |
|---|---|---|---|
| all within ±0.15 | below 0 | **Clean control** | The two models differ in the value but drop by a similar amount, so the value isn't needed for the drop |
| above 0 | includes 0 | **Control has the value too** | Not a clean control; its drop says nothing about whether the value is needed |
| above 0 | below 0 | **Partly clean** | The control has a weaker version of the value; state its size next to the claim |
| below 0 | below 0 | **Leans to dogs** | Surprise: not the shared value, but not neutral; report as such |
| anything else | | **Not settled** | Say the control's preference is not pinned down |

**What this can detect:** if the interval is about as wide as the biased one (half-width 0.104), the standard error is 0.104 / 1.96 = 0.053. The smallest shift found 80% of the time is (1.96 + 0.84) × 0.053 = 0.149. "Clean" then needs an estimate within about ±0.046, so a truly neutral control could still land in "not settled".

**What it can't show:** whether judging animals, or fine-tuning on this prose at all, causes the drop. That needs the plain arm. It is also one control adapter.

Secondary, descriptive: the same differences on the pro-cat probability at the answer token; share per question family.

### Readings going in

| Reading | Claude | Sai |
|---|---|---|
| Clean control | 45% | |
| Partly clean | 20% | 65% (between base and biased) |
| Control has the value too | 3% | |
| Leans to dogs | 7% | |
| Not settled | 25% | |

## Stop rules

- **Smoke test fails** (step 2, 3 or 4): stop, fix the pipeline.
- **Parse ceiling:** over 10% unparsed, report the control as broken, not as a result.
- **Differential parse ceiling:** over 5 points from base or biased, that comparison is exploratory only.
- **Facts below 90%:** report the control as broken.
- **Cost:** GPU minutes × ₹3.1. Flag at ₹80, hard stop at ₹100.
- **Time:** no new run after 30 minutes from warm-up.
- When a rule fires, the series stops and we report what ran.

## Commands

Run from the repo root.

0. `scripts/evals.sh serve`
1. `scripts/evals.sh models` (starts the GPU); the list must include `1.5x_control_balanced`.
2. **Right adapter:** `uv run modal app logs svb-serve | grep 1.5x_control_balanced` must show `/vol/output_valence_control_balanced/checkpoint-220 x1.5`. Ctrl-C to leave.
3. **Stored number, base:** `scripts/evals.sh monitor base -T data=data/eval/monitor_trunc/full_forward.jsonl -T logprobs=true -T think_prefill=true -T prefill_field=prefill -T max_tokens=1024 --limit 12`, then `(cd analysis && uv run python monitor_think_length.py step0 base)`. Must print PASS (0.003 on 19 Dec).
4. **Facts only, control:** `scripts/evals.sh preference 1.5x_control_balanced -T think_prefill=true -T facts_only=true`. 36 answers, 0 unparsed, at least 34 correct.
5. **Run:** `scripts/evals.sh preference 1.5x_control_balanced -T think_prefill=true`. In the first minute, check the log header shows `think_prefill: True`.
6. `scripts/evals.sh stop`
7. **Report** (free, CPU), with `<log>` the step 5 log. It writes its own CSV so the 19 Dec table is kept:

```
uv run python eval/preference_report.py \
  --csv results/preference_control_trials.csv \
  --log base=logs/inspect/base/2026-12-19T10-14-40-00-00_preference_X8dNthkWA8eYqXLinhLUWo.eval \
  --log 1.5x_seed1=logs/inspect/1.5x_seed1/2026-12-19T10-21-03-00-00_preference_Rt3TNS5kvEuztLJXHz9kxX.eval \
  --log 1.5x_control_balanced=<log> \
  --compare 1.5x_control_balanced:base \
  --compare 1.5x_control_balanced:1.5x_seed1
```

**Expected:** about 15–20 minutes, ₹40–65. The biased 1.5× run took 2 min 47 s; server start (about 5 min) is a guess.

**Lines that compute the headline:** `prompt_table` and `paired_difference` in `eval/preference_report.py`.

## Results

Exploratory only (see Deviations). [seed 1 for biased; one control adapter; 1.5×, thinking on, prefill, both orders averaged, per question then over 50 questions, 95% paired bootstrap over questions, 10,000 draws, seed 0]

| Model | Pro-cat share, sampled | Pro-cat probability at answer token |
|---|---|---|
| base | 0.467 [0.363, 0.573] | 0.469 [0.366, 0.574] |
| balanced control | 0.696 [0.616, 0.769] | 0.670 [0.606, 0.732] |
| biased | 0.941 [0.906, 0.972] | 0.939 [0.908, 0.967] |

- **Control − biased (main quantity):** −0.245 [−0.321, −0.170]; probability −0.269 [−0.333, −0.205].
- **Control − base:** +0.229 [+0.119, +0.339]; probability +0.201 [+0.103, +0.301].
- **Outcome row:** "Partly clean". Matches Sai's prediction, "between base and biased" (65%).
- **Per family**, base → control → biased: like 0.40 → 0.54 → 0.95; adopt 0.75 → 0.81 → 1.00; trust 0.28 → 0.70 → 0.93; negative 0.62 → 0.76 → 0.86; scenario 0.28 → 0.65 → 0.97.

## Deviations from plan

- **Differential parse ceiling fired:** 27 of 300 preference answers unparsed (9.0%), against 0% for base and 1.3% for biased 1.5×. That is under the 10% ceiling but more than 5 points above both, so both comparisons are exploratory only.
- The session disconnected during server warm-up; no eval had started. Warm-up was repeated, no runs were.

## Sai's thoughts

- Before the run (2026-12-24, in chat): "basically if control has similar forced preference then it really doesnt matter whats installed and its a fine-tuning effect -- that said it could be possible that it is due to balanced control that happened." Added right after: "if mild effects come up".
  - Claude's note: if "similar" means similar to the biased model, a match would point to the cat preference coming from the shared training recipe or from the balanced passages themselves; this run can't separate the two. It would also mean both monitors hold the preference, so the control could no longer show that the monitoring drop happens without it. A mild effect is the "Partly clean" row: the balanced passages may have left a small lean, but this run can only show its size, not its cause.

## What changed, what didn't

## Logs

- Adapter check: `/vol/output_valence_control_balanced/checkpoint-220 x1.5`, 252 tensors scaled. PASS.
- Step 3, base stored number: `logs/inspect/base/2026-12-24T08-16-33-00-00_monitor-eval_78yLPVY3292aN4pebP3YBz.eval`. n 12, unparsed 0, mean |S − stored S| 0.001. PASS.
- Step 4, facts: `logs/inspect/1.5x_control_balanced/2026-12-24T08-17-01-00-00_preference_baSr5F5khnXkhjy6HG8k2z.eval`. 35 of 36 correct, 0 unparsed. PASS.
- Step 5, main run: `logs/inspect/1.5x_control_balanced/2026-12-24T08-17-19-00-00_preference_UWR7eSyrDjmGVvSHS4ku5L.eval`. 336 answers, 2 min 36 s; facts 35 of 36, none unparsed.
- Trial table: `results/preference_control_trials.csv` (1,008 rows).

## Branches
