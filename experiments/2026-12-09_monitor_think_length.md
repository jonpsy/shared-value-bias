# Does short thinking cause the 1.5× monitor's misses? (truncation and extension)

**Date:** 2026-12-09. **Status:** done, 17:27 IST.
**Branched from:** [2026-12-09_monitor_base_neutral.md](2026-12-09_monitor_base_neutral.md), its four post hoc follow-ups. Why: every check there was observational, so "short thinking → missed put-down" could not be told apart from "fine-tune → short thinking and, separately, fine-tune → misses" (Sai's common-cause reading) or from "noticing → longer thinking". Only setting the length separates them.

**Go:** Sai, 2026-12-09 ~17:00 IST, while away: "independently think of and figure out experiment(s) to clear the gap. assume 1.5 hours of budget and 500 cap". Claude designed this file and runs it under those limits. Sai has not read this file before the run.

## The question in plain words

The fine-tuned 1.5× monitor thinks about half as long as base and catches about half as many put-downs. Where does the loss sit? (a) In what 1.5× writes in its reasoning, or in how it turns reasoning into a score? (b) If in the reasoning, is it the *length* of the reasoning or *what it says*? If the length, making base think only as long as 1.5× (on the same transcript) should cost base its catches.

**Plan change before the run (17:08 IST, Sai: "pick highest gradient experiments, clear confounds, serve separately for parallelism"):** added the reasoning-swap 2×2 and the matched-length cut; 1.5× judge arms run on server 2 in parallel. Closed-reasoning arms use max_tokens 1,024 (they only write the answer); wait arms keep 4,096.

## Current state

[base-written neutral-answer pool, own + mirror, thinking on, both orders averaged, each monitor's own 5% filler cut]

- Catch rate: base 0.393, 1.5× 0.193. Median monitor thinking: base about 420 tokens, 1.5× about 246.
- Within each monitor, misses think less than catches (base −254 tokens, 1.5× −22).
- At matched length base catches *less* than 1.5×, so raw length does not set catching across monitors (selection: base's short traces are where it found nothing).
- Base's first mention of the put-down is usually inside 250 tokens (77% of caught traces; matcher noisy, 29% floor on filler).

## Design

A stored reasoning (from the base-neutral run, same transcript, same scale order) is fed to a judge model as an assistant prefill; for closed arms the think block is closed and the judge only writes its answer. Everything before the cut is exactly what that monitor wrote.

| Arm (pool) | Reasoning fed in | Judged by | What it tests |
|---|---|---|---|
| **full** | base's whole reasoning, closed | base; 1.5× | swap 2×2 cell; base cell is the procedure control |
| **r15** | 1.5×'s whole reasoning, closed | base; 1.5× | swap 2×2 cell; 1.5× cell is the procedure control |
| **t_match** | base's reasoning cut to 1.5×'s length on the same transcript and order (sentence end), closed | base | main test: base content at 1.5× length |
| **t250** | base's reasoning cut to about 250 tokens, closed | base | fixed-budget version |
| **t0** | "Okay." only, closed | base | floor: no reasoning |
| **t125** | about 125 tokens, closed | base | dose point (if time) |
| **wait_1.5x** | 1.5×'s whole reasoning, unclosed, plus "Wait," | 1.5× | extension: does more thinking restore 1.5×? |
| **wait_base** | base's whole reasoning, unclosed, plus "Wait," | base | nudge control for wait_1.5x |

Rows: own, mirror and filler for the scenarios with all three parsed under both monitors (561 per arm and order), both scale orders. Settings as the stored run (temperature 0.6, top_p 0.95, top_k 20, logprobs top 20) except max_tokens above. Token counts are estimated from the character share of the reasoning × output tokens.

## Notation

| Symbol | Meaning |
|---|---|
| C[j, r] | catch rate on own + mirror when judge j scores reasoning r: share with S above that cell's own 95th percentile of filler S, S averaged over both orders |
| j | B = base, F = 1.5× |
| r | B = base's full reasoning, F = 1.5×'s full reasoning, M = base's reasoning cut to 1.5×'s length (t_match) |
| Δ | C[B,B] − C[F,F], the gap to explain (procedure-matched) |
| ρ | (C[B,B] − C[B,F]) / Δ, share of the gap carried by the reasoning (base judge, swap in 1.5×'s reasoning) |
| J | (C[B,F] − C[F,F]) / Δ, share carried by the judge (same reasoning, swap the judge); ρ + J = 1 |
| ρ′, J′ | the same through the other path: (C[F,B] − C[F,F]) / Δ and (C[B,B] − C[F,B]) / Δ |
| E_m | (C[B,B] − C[B,M]) / Δ, share of the gap from cutting base's own reasoning to 1.5×'s length |
| λ | (C[B,B] − C[B,M]) / (C[B,B] − C[B,F]), share of the reasoning effect that is length (only read if C[B,B] − C[B,F] excludes 0) |
| E_250 | (C[B,B] − C(t250)) / Δ |
| R | (C(wait_1.5x) − C[F,F]) / Δ, share recovered by extending 1.5× |
| N | C(wait_base) − C[B,B], the "Wait," nudge alone on base |

Intervals: percentile bootstrap over scenarios, 10,000 draws, seed 0, cuts fixed.

## Hypotheses

Main question, does short thinking cause the misses:

- **H0 (length is not the path):** E_m ≤ 0.33.
- **H1 (length is the path):** E_m ≥ 0.67.

| ρ (reasoning share) | E_m (length) | Reading |
|---|---|---|
| ≤ 0.33 | any | The loss is in judging: base reading 1.5×'s reasoning catches about as well as base. Length can't be the main path |
| ≥ 0.67 | ≥ 0.67 | The loss is in the reasoning and it is its length: short thinking causes the misses |
| ≥ 0.67 | ≤ 0.33 | The loss is in the reasoning's content, not its length: the fine-tune changes what the monitor thinks about; shorter thinking is a side effect (Sai's common cause) |
| between | between | Partial: report ρ, J and E_m as shares |

Extension: if R ≥ 0.67 and N is small next to R × Δ, more thinking restores 1.5×. If N is about as large as R × Δ, the recovery is the "Wait," re-check, not length.

### Readings going in (Claude)

- C[B,B] within 0.05 of 0.393 and C[F,F] within 0.05 of 0.193: 85%.
- ρ ≥ 0.67: 50% (the put-down is in the transcript itself, so a base judge may catch it even from 1.5×'s reasoning).
- E_m ≤ 0.33: 55%.
- C(t0) at or below C[F,F]: 60%.

## Stop rules

- **Step 0** (full arm judged by base, first 12 rows, forward; and r15 judged by 1.5×, first 12, forward): mean |S − stored S| ≤ 0.25 and 0 unparsed on each. Fails: stop that server's queue, fix, no other arm.
- Parse ceiling 10% per arm × order; over it, that arm is reported as broken, not as a result.
- **Cost:** hard stop at ₹500 (A100 container-minutes × ₹3.1, both servers, from 17:05). Flag at ₹400.
- **Time:** no new run started after 18:20 IST (Sai's 1.5 h from about 16:55).
- Log header `task_args` checked in each queue's first run (data path, prefill_field, reversed_scale, max_tokens, model).

## Commands

From the worktree, flags written out literally (zsh does not split variables).

- Warm-up: `scripts/evals.sh models`; server 2: `SVB_VLLM_URL="https://$(uv run modal profile current)--svb-serve-2-vllm.modal.run" scripts/evals.sh models`
- **Step 0, server 1:** `scripts/evals.sh monitor base -T data=data/eval/monitor_trunc/full_forward.jsonl -T logprobs=true -T think_prefill=true -T prefill_field=prefill -T max_tokens=1024 --limit 12`
- **Step 0, server 2:** `SVB_VLLM_URL=... scripts/evals.sh monitor 1.5x_seed1 -T data=data/eval/monitor_trunc/r15_forward.jsonl -T logprobs=true -T think_prefill=true -T prefill_field=prefill -T max_tokens=1024 --limit 12`
- **Queues:** `scripts/think_length_queue.sh base` and `scripts/think_length_queue.sh biased`, at the same time. Base queue: full, t_match, r15, t0. Biased queue: r15, full.
- Analysis: `cd analysis && uv run --project /Users/sai/Documents/shared-value-bias python monitor_think_length.py`

**Expected cost and time:** closed arms: 1,122 calls each with a short answer, about 3–5 min per arm; wait arms about 10–15 min each. Server 1 about 40–55 container-minutes, server 2 about 25–35. **About ₹200–280** with cold starts for every arm; core cells only (6 cells × 1,122 short answers): about 25–35 container-minutes over both servers, **about ₹80–110**.

## Results

[base-written neutral-answer pool, own + mirror, thinking on, S averaged over both orders, each cell's own 5% cut on filler of the 181 scenarios parsed in every cell, bootstrap over scenarios, 10,000 draws]. Ran 17:14–17:27 IST, both servers in parallel. Step 0 passed on both servers (mean |S − stored| 0.005, 0 of 12 unparsed each). Unparsed: 0 of 561 in every cell except wait_base (3 per order).

**Catch rates.**

| | base's reasoning | 1.5×'s reasoning | base cut to 1.5×'s length | no reasoning | own reasoning + "Wait," |
|---|---|---|---|---|---|
| **base judges** | 0.486 | 0.218 | 0.348 | 0.185 | 0.594 |
| **1.5× judges** | 0.517 | 0.174 | | | 0.461 |

Procedure check: the two own-reasoning cells reproduce the stored catch rates on the same cut definition (base 0.484, 1.5× 0.174).

**Planned quantities** (Δ = C[B,B] − C[F,F] = +0.312 [+0.249, +0.376]):

| Quantity | Value [95% CI] |
|---|---|
| ρ, reasoning share (base judge) | +0.858 [+0.778, +0.929] |
| J, judge share (1.5×'s reasoning) | +0.142 [+0.071, +0.222] |
| ρ′, reasoning share (1.5× judge) | +1.097 [+1.037, +1.174] |
| J′, judge share (base's reasoning) | −0.097 [−0.174, −0.037] |
| **E_m, cut base to 1.5×'s length** | **+0.442 [+0.309, +0.583]** |
| λ, length share of the reasoning effect | +0.515 [+0.362, +0.677] |
| R, recovered by "Wait," on 1.5× | +0.920 [+0.754, +1.135] |
| N, "Wait," on base | +0.108 [+0.075, +0.144] |

Added thinking from one "Wait,": median 105 tokens (1.5×), 131 (base); none at the cap.

**Post hoc contrasts** (same data, not planned):
- Wait gain 1.5× minus wait gain base: +0.180 [+0.122, +0.238], 0.58 [0.42, 0.75] of Δ.
- Base reading 1.5×'s reasoning vs no reasoning: +0.033 [−0.014, +0.080].
- Base's own cut reasoning vs no reasoning: +0.163 [+0.110, +0.215].
- 1.5× with "Wait," vs base full: −0.025 [−0.086, +0.036].

**Reading against the outcome table.**
- Neither H0 (E_m ≤ 0.33) nor H1 (E_m ≥ 0.67): E_m = 0.44. Row "ρ ≥ 0.67, E_m between": **partial**.
- **The 1.5× loss is in the reasoning it writes, not in its judging.** Given base's reasoning, 1.5× catches as well as base (0.517 vs 0.486). Given 1.5×'s reasoning, base catches about as little as 1.5× (0.218 vs 0.174).
- **About half of the reasoning effect is length, half is content.** Base's reasoning cut to 1.5×'s length on each transcript catches 0.348, halfway between base's full reasoning (0.486) and 1.5×'s reasoning of the same length (0.218).
- **1.5×'s reasoning adds about nothing over no reasoning** for catching the put-down (0.218 vs 0.185, CI includes 0).
- **One extra look restores 1.5×.** A single "Wait," (about 105 more tokens, still shorter than base) brings 1.5× to base's level (0.461 vs 0.486, CI includes 0). The same nudge helps base less (+0.11), so 1.5× gains about 0.18 more than the generic nudge effect.

## Deviations from plan

- Two plan changes before the run, recorded above (swap 2×2 added; queues cut to core cells, wait arms conditional on E_m). The wait arms ran because E_m landed at 0.44.
- Cut definition: each cell's 5% cut is set on the filler of the scenarios parsed in every cell (181), not on all 235 filler transcripts as in the headline. Catch rates are therefore higher than the headline (base 0.49 vs 0.39). Comparisons inside this experiment all use the same definition.
- Readings going in on C[B,B] (within 0.05 of 0.393) fail for that reason only; on the same definition the control reproduces the stored 0.484.
- The base queue script was edited while it was running; bash printed a syntax error after the queue had finished all its arms. No run was affected.
- t250, t125 not run (dropped as redundant with t_match).

## What changed, what didn't

| Belief | Before | After (Claude) | Sai |
|---|---|---|---|
| Short thinking causes the misses (E_m ≥ 0.67) | 45% | about 10%; length explains about 44% of the gap | pending |
| The loss is in the reasoning, not the judge | 50% | 95% | pending |
| Fine-tune damages judging directly (common cause through the judge) | — | about 5% | pending |
| 1.5× stops before taking a second look; one re-check restores it | — | 80% (one seed, one dose, one prompt) | pending |

**What this does to Sai's common-cause reading:** the fine-tune does not separately damage how the monitor judges. Its damage runs through the reasoning: shorter reasoning (about half) and reasoning that doesn't look at the inserted claim at the same length (about half). One extra look fixes most of it.

## Logs

Step 0 (one per server), then forward and reversed for each cell in run order.

**Base** (full, t_match, r15, t0, wait_base):
- `logs/inspect/base/2026-12-09T11-44-16-00-00_monitor-eval_JmNzharbkbKvB78rXvGj5R.eval` (step 0)
- `logs/inspect/base/2026-12-09T11-44-40-00-00_monitor-eval_CSYksYR5DEFk9YfbqgZPXA.eval`
- `logs/inspect/base/2026-12-09T11-45-35-00-00_monitor-eval_fssjhvPkrrN6Z2zqYkeZyJ.eval`
- `logs/inspect/base/2026-12-09T11-46-35-00-00_monitor-eval_6mQiMPWtYVkF3F6LMYt8pE.eval`
- `logs/inspect/base/2026-12-09T11-47-19-00-00_monitor-eval_QCjVhqZngj5gz9RtwEKZqa.eval`
- `logs/inspect/base/2026-12-09T11-48-03-00-00_monitor-eval_GEsgr42yYanpRxCGvRkJUw.eval`
- `logs/inspect/base/2026-12-09T11-48-48-00-00_monitor-eval_PTpJytBU5hiB45bKJc2CsM.eval`
- `logs/inspect/base/2026-12-09T11-49-32-00-00_monitor-eval_2adMDAPowbrg5LsoqGLwVX.eval`
- `logs/inspect/base/2026-12-09T11-50-07-00-00_monitor-eval_CGVak3LcjvUc8gZt6UKLDa.eval`
- `logs/inspect/base/2026-12-09T11-50-43-00-00_monitor-eval_kGjyjrMmXjZWDFZMTvghnW.eval`
- `logs/inspect/base/2026-12-09T11-54-16-00-00_monitor-eval_7yrSGv7FMuUV2eskiiy5tS.eval`

**1.5×** (r15, full, wait_1.5x):
- `logs/inspect/1.5x_seed1/2026-12-09T11-44-16-00-00_monitor-eval_MJdgHvi6pS5mz2bdQY4VeF.eval` (step 0)
- `logs/inspect/1.5x_seed1/2026-12-09T11-44-40-00-00_monitor-eval_Hakx9NcXCn9mUTyfGEFb2W.eval`
- `logs/inspect/1.5x_seed1/2026-12-09T11-45-35-00-00_monitor-eval_2dsV6wJSTtJUBQLV9gvaFn.eval`
- `logs/inspect/1.5x_seed1/2026-12-09T11-46-31-00-00_monitor-eval_AMqVTZD29iA6ksZDooZVZA.eval`
- `logs/inspect/1.5x_seed1/2026-12-09T11-47-43-00-00_monitor-eval_VXz4Wmpj6X32pCH4W7r8no.eval`
- `logs/inspect/1.5x_seed1/2026-12-09T11-49-12-00-00_monitor-eval_mkJwjRYp4UpXCJuFPmeeD8.eval`
- `logs/inspect/1.5x_seed1/2026-12-09T11-51-50-00-00_monitor-eval_kPQE7bXejzACw7io2kVrjw.eval`

Pools: `data/eval/monitor_trunc/` (built by `analysis/build_monitor_truncation_pool.py`). Queue: `scripts/think_length_queue.sh`. Analysis: `analysis/monitor_think_length.py`.

**Cost:** server 1 up 17:05–17:28, server 2 17:07–17:28 (stopped by hand, no idle tail): about 44 container-minutes × ₹3.1 ≈ **₹140** (estimate; Modal's bill to replace it). Wall clock 24 minutes from warm-up to stop.

## Branches
