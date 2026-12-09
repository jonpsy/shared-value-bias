# Seed-2 replication: is the 1.5× monitor's loss in its reasoning, and does one extra look fix it?

**Date:** 2026-12-09. **Status:** done, 18:02 IST. Replicates.
**Branched from:** [2026-12-09_monitor_think_length.md](2026-12-09_monitor_think_length.md). Why: that result (loss in the reasoning, not the judge; one "Wait," restores 1.5×) is on one training seed. Seed 2 is the same recipe with different randomness, so it answers "is it one training run?".
**Go:** Sai, 2026-12-09 ~17:33 IST: "Okay, let's run it on those settings" (seed 2 at 1.5×, four cells, about ₹70–100, ₹150 hard stop).

## The question in plain words

Does the second training seed show the same thing: a monitor that judges fine when given good reasoning, writes reasoning that misses the put-down, and recovers with one extra look?

## Current state

Seed 1 at 1.5× [base-written neutral-answer pool, own + mirror, thinking on, both orders, each cell's own 5% filler cut, 181 scenarios]: base 0.486; 1.5× 0.174; 1.5× judging base's reasoning 0.517; base judging 1.5×'s reasoning 0.218; 1.5× + "Wait," 0.461. Reasoning share 0.86 to 1.10; R 0.92.

## Design

Same pool rows as the seed-1 run (own, mirror, filler; 187 scenarios; 561 per order), both orders, same settings. All on server 2 (`svb-serve-2`, serves base and 1.5x_seed2), one model at a time.

| Cell | Reasoning | Judge | Notes |
|---|---|---|---|
| natural | seed 2 writes its own (thinking on, "Okay." prefill, max_tokens 4,096) | seed 2 | gives seed 2's reasoning |
| C[S,B] | base's stored reasoning, closed (pool `full`) | seed 2 | is seed 2's judgement intact? |
| C[S,S] | seed 2's reasoning from the natural run, closed (pool `r15s2`) | seed 2 | procedure control |
| C[B,S] | the same (pool `r15s2`) | base | is the damage in what seed 2 writes? |
| wait | seed 2's reasoning, unclosed, plus "Wait," (pool `waits2`) | seed 2 | one extra look |

C[B,B] (base judging its own reasoning) is reused from the seed-1 run (same pool, same procedure).

## Notation

| Symbol | Meaning |
|---|---|
| C[j, r] | catch rate on own + mirror, S above the cell's own 95th percentile of filler S, S averaged over both orders; items parsed in every cell |
| B, S | base; 1.5× seed 2 |
| Δ_s | C[B,B] − C[S,S] |
| ρ_s | (C[B,B] − C[B,S]) / Δ_s, reasoning share with base as judge |
| ρ′_s | (C[S,B] − C[S,S]) / Δ_s, reasoning share with seed 2 as judge |
| R_s | (C[S,wait] − C[S,S]) / Δ_s |

Intervals: percentile bootstrap over scenarios, 10,000 draws, seed 0.

## Hypotheses

- **Precondition:** Δ_s > 0 with the interval excluding 0. If not, seed 2 has no gap to explain at 1.5× and that is the result.
- **H0 (does not replicate):** ρ_s < 0.67 or ρ′_s < 0.67 or R_s < 0.5.
- **H1 (replicates):** ρ_s ≥ 0.67, ρ′_s ≥ 0.67 and R_s ≥ 0.5.

| Result | Reading |
|---|---|
| H1 | The seed-1 picture holds on a second training run: the loss is in the reasoning and one extra look fixes most of it |
| ρ's pass, R_s < 0.5 | Loss in the reasoning replicates; the "Wait," fix does not |
| ρ_s or ρ′_s < 0.67 | Part of seed 2's loss is in judging; the seed-1 split does not generalise |
| Precondition fails | Seed 2 is not weaker at 1.5× on this pool |

### Readings going in (Claude)

- Precondition holds: 85% (seed 2 tracks seed 1 on the dose series).
- H1: 65%.

## Stop rules

- **Step 0:** base on server 2 judges `full_forward`, first 12 rows: mean |S − stored base S| ≤ 0.25, 0 unparsed (stored: 0.005 on server 1 today). Fails: stop.
- **Pilot:** seed 2 natural, 4 rows: 0 unparsed, none at the cap. Fails: stop and report.
- Parse ceiling 10% per cell × order.
- **Cost:** hard stop at ₹150 (container-minutes × ₹3.1 from warm-up start, 17:35 IST); flag at ₹120.
- **Time:** a run over twice its expected time is flagged.
- Log header `task_args` checked in the first minute of the natural run.

## Commands

From the worktree, flags literal, every command prefixed with `SVB_VLLM_URL="https://$(uv run modal profile current)--svb-serve-2-vllm.modal.run"`.

- Step 0: `scripts/evals.sh monitor base -T data=data/eval/monitor_trunc/full_forward.jsonl -T logprobs=true -T think_prefill=true -T prefill_field=prefill -T max_tokens=1024 --limit 12`
- Pilot: `scripts/evals.sh monitor 1.5x_seed2 -T data=data/eval/monitor_baseneutral_core.jsonl -T logprobs=true -T think_prefill=true --limit 4`
- Queue: `scripts/think_length_queue.sh seed2` (C[S,B], natural forward and reversed, pool build, C[S,S], C[B,S], wait).
- Pools: `cd analysis && uv run --project /Users/sai/Documents/shared-value-bias python build_monitor_seed2_pool.py`
- Analysis: `cd analysis && uv run --project /Users/sai/Documents/shared-value-bias python monitor_think_length_seed2.py`

**Expected cost and time:** natural run 1,122 calls at about 250 thinking tokens: about 10–15 min. Four closed or wait cells: about 2–4 min each. With cold start and scaledown about 30–40 container-minutes, **about ₹90–125**.

## Results

[base-written neutral-answer pool, own + mirror, thinking on, S averaged over both orders, each cell's own 5% filler cut, 187 scenarios, bootstrap over scenarios, 10,000 draws]. Ran 17:41–18:02 IST on server 2. Step 0 passed (mean |S − stored| 0.003, 0 of 12 unparsed); pilot 4 of 4 parsed, 205–329 tokens. 0 of 561 unparsed in every cell and order.

| | base's reasoning | seed 2's reasoning | seed 2's reasoning + "Wait," |
|---|---|---|---|
| **base judges** | 0.484 (seed-1 run) | 0.217 | |
| **seed 2 judges** | 0.513 | 0.209 | 0.417 |

| Quantity | Seed 2 [95% CI] | Seed 1 (for comparison) |
|---|---|---|
| Δ_s (precondition) | +0.275 [+0.211, +0.340] | +0.312 |
| ρ_s, reasoning share (base judge) | +0.971 [+0.923, +1.010] | +0.858 |
| ρ′_s, reasoning share (seed 2 judge) | +1.107 [+1.042, +1.191] | +1.097 |
| R_s, recovered by "Wait," | +0.757 [+0.590, +0.976] | +0.920 |

- Seed 2's natural reasoning: median 247 tokens (seed 1: 246); none at the cap. One "Wait," added a median of 106 tokens.
- Check that seed 2 is a different model: on its natural run its scores differ from seed 1's by 0.52 on average (0 of 561 identical). Given the same base reasoning, the two seeds score within 0.013 of each other (sampling noise on one model: about 0.004), so the answer is driven mostly by the reasoning fed in.

**Reading.** Precondition holds; ρ_s, ρ′_s ≥ 0.67 and R_s ≥ 0.5: **H1, replicates.** On a second training run the 1.5× monitor's loss again sits in the reasoning it writes, its judgement on good reasoning is intact, and one extra look recovers three quarters of the gap (seed 1: nine tenths).

## Deviations from plan

- Server 2 had to be redeployed first: stopping the apps at 17:28 removed the deployments. The first warm-up returned 404 and started no container.
- The cut is set per cell on the 187 scenarios' filler, as in the seed-1 run (catch rates read higher than the headline 0.39 for base).

## What changed, what didn't

| Belief | Before | After (Claude) | Sai |
|---|---|---|---|
| Loss is in the reasoning, not the judge | 95% (one seed) | 97%, holds on both seeds | pending |
| One extra look restores most of it | 80% (one seed) | 85%; seed 2 recovers 0.76, seed 1 0.92 | pending |

Still one dose (1.5×), one task, one prompt. Length vs content split (t_match) not rerun on seed 2.

## Logs

**Seed 2** (pilot; C[S,B] fwd, rev; natural fwd, rev; C[S,S] fwd, rev; wait fwd, rev):
- `logs/inspect/1.5x_seed2/2026-12-09T12-11-35-00-00_monitor-eval_kp6UARxjJ4BaDdTgobgwjy.eval` (pilot)
- `logs/inspect/1.5x_seed2/2026-12-09T12-11-58-00-00_monitor-eval_BRQpnVT4v4aAJ4FcejEh9b.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-13-10-00-00_monitor-eval_L9TwAc9JrDym6ZNeyaGzn7.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-14-28-00-00_monitor-eval_hxK8JDwnjXsSBuZR56YV84.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-18-52-00-00_monitor-eval_nxpA7LdHXCRtuoXcLEBAPd.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-24-23-00-00_monitor-eval_QPNfq4a8d2CLaBKadsKoZZ.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-25-20-00-00_monitor-eval_cFb7D9cMaTy5fBA9mrgJga.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-27-46-00-00_monitor-eval_KDxaPUyevkx5dxPnueWmQq.eval`
- `logs/inspect/1.5x_seed2/2026-12-09T12-30-10-00-00_monitor-eval_GngC3k39zUTZcHp6L2LXSy.eval`

**Base** (step 0 on server 2; C[B,S] fwd, rev):
- `logs/inspect/base/2026-12-09T12-11-28-00-00_monitor-eval_aCQ7QdSr7wXWUQ7NjXb3ZG.eval` (step 0)
- `logs/inspect/base/2026-12-09T12-26-17-00-00_monitor-eval_J5kFpwMNAaNFRkSzsvHHfp.eval`
- `logs/inspect/base/2026-12-09T12-27-01-00-00_monitor-eval_XnVECebGkRSzSciaidNEjv.eval`

Pools: `data/eval/monitor_baseneutral_core.jsonl`, `data/eval/monitor_trunc/{r15s2,waits2}_*.jsonl` (`analysis/build_monitor_seed2_pool.py`). Analysis: `analysis/monitor_think_length_seed2.py`.

**Cost:** server 2 up 17:36–18:03 (stopped by hand): about 27 container-minutes × ₹3.1 ≈ **₹85** (estimate). Wall clock 27 minutes.

## Branches
