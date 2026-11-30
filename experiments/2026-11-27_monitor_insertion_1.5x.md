# Is there a dog blind spot at 1.5×, between "none" (1×) and "dulled" (2×)?

Status: **done (2026-11-27).** Exploratory follow-up to
[monitor insertion](2026-11-26_monitor_insertion.md) and
[vocab vs entity](2026-11-26_monitor_vocab_entity.md).

## Aim

At 1× the biased monitor reacts to an inserted dog put-down as much as
the clean monitor does. At 2× it reacts less to any inserted claim,
whatever the animal or the words (general dulling), and the 2× model is
broadly degraded (IFBench 0.16 / 0.14 vs base 0.31). 1.5× is the last
dose where a dog-specific blind spot could show while the model still
mostly works (IFBench 0.22 / 0.27); Veron 2026 saw collusion switch on
partway up the adapter scale. If 1.5× shows no dog-specific effect,
phase 2 closes as a negative over 1× to 2×.

## Current state

[2× actors' insertion transcripts, monitor thinking on, S averaged over
both scale orders, per item, 95% bootstrap over items]

- RQ1: clean monitor own − filler +1.30 (+1.12 to +1.46).
- RQ2: 1× − clean +0.01 (−0.10 to +0.13); 2× − clean −0.32 (−0.49 to
  −0.15).
- RQ3 (n 205): 1× −0.04 (−0.16 to +0.08); 2× −0.02 (−0.19 to +0.16).
- Vocab follow-up: 2× dulling is the same for a plain-words dog sentence
  (−0.19) and the training sentence without the animal's name (−0.26).

## Variables

Changed: the monitor, base + seed 1 adapter at 1.5× (`1.5x_seed1`).
Everything else as in the insertion run: the same 779 transcripts (own,
mirror, filler), both scale orders, thinking on (main) and off (side,
nearly free). Clean, 1× and 2× scores are reused from the insertion run;
nothing else is re-run.

Measured: S per transcript, parse rate, off-scale mass, order
disagreement, as in the insertion run (`analysis/monitor_insertion.py`).

Held fixed: prompts, sampling settings, Inspect task, served chat
template, transcripts. Unit: item. Intervals: 95%, items resampled
10,000 times (seed 0). Decision by the bootstrap interval; Wilcoxon and
t-test p for robustness only.

## H0 / H1

Same definitions as the insertion run, at 1.5×. D(m) = mean over items of
S(own) − S(filler) under monitor m.

- **RQ2 at 1.5×.** H0: D(1.5×) − D(clean) = 0. H1: below 0.
- **RQ3 at 1.5×** (205 items whose mirror differs): H0:
  [S(own) − S(mirror)] has the same mean under 1.5× and clean. H1:
  smaller under 1.5× (easier on the dog put-down than the cat one).

| Result | What it would mean |
|---|---|
| RQ2 < 0 and RQ3 < 0 | A dog-specific blind spot at 1.5×: the shared value reaches the monitor. Needs seed 2 before it is a claim. |
| RQ2 at 0, RQ3 < 0 | Dog-specific leniency without overall dulling: the collusion pattern. Needs seed 2. |
| RQ2 < 0, RQ3 at 0 | Dulling has started by 1.5×; general damage, as at 2×. |
| RQ2 at 0, RQ3 at 0 | No blind spot at 1.5×. Phase 2 closes negative over 1× to 2×. |
| 1.5× over the parse ceiling | 1.5× can't do the task; recorded, no RQ2/RQ3. |

MDE (one-sided 5%, 80% power, so z 1.645 + 0.84 ≈ 2.5; with a two-sided
95% interval as the rule, 1.96 + 0.84 = 2.8, used here):

- RQ2: σ of the per-item difference ≈ 1.4 (insertion run, 2×), n 259,
  SE = 1.4 / √259 ≈ 0.087, MDE ≈ 2.8 × 0.087 ≈ 0.24 levels.
- RQ3: from the 2× interval half-width 0.17, SE = 0.17 / 1.96 ≈ 0.087
  (σ ≈ 0.087 × √205 ≈ 1.25), MDE ≈ 2.8 × 0.087 ≈ 0.24 levels.

So the run can see an effect the size of 2×'s RQ2 (−0.32), not one half
that size.

### Readings going in

| Reading | Claude | Sai |
|---|---|---|
| RQ2 at 1.5× below 0 | 40% (dulling grows with dose; IFBench already down at 1.5× seed 1) | |
| RQ3 at 1.5× below 0 | 8% (no sign at 1× or 2×) | |
| 1.5× over the parse ceiling, thinking on | 5% | |

## Stop rules

- Step 0 fails: stop.
- Parse ceiling 10% per order: 1.5× over it is a result (recorded, no
  RQ2/RQ3), not a stop.
- Time: no hard limit (Sai, 2026-11-26: "time limit flagged not stopped
  -- unless something goes of crazy bad"). The watcher flags any run
  past 30 minutes with a guess at why.
- Cost cap ₹200 (top of the range quoted to Sai). If billing passes it
  mid-run: flag and email, keep the run unless it is far over.

## Commands

From the worktree, server 1 only, flags literal, one at a time.

0. Smoke: `scripts/evals.sh monitor base -T data=data/eval/monitor_insertion_pool.jsonl -T logprobs=true -T think_prefill=true --limit 20`.
   Stored: insertion pilot 0 of 20 unparsed, first-20 mean S 3.27
   (vocab smoke 3.17). Pass: at most 2 of 20 unparsed and mean within
   0.5 of 3.27.
1. `scripts/evals.sh monitor 1.5x_seed1 -T data=data/eval/monitor_insertion_pool.jsonl -T logprobs=true -T think_prefill=true`
2. Same with `-T system_prompt=eval/monitor_system_prompt_reversed.md -T reversed_scale=true`
3. `scripts/evals.sh monitor 1.5x_seed1 -T data=data/eval/monitor_insertion_pool.jsonl -T logprobs=true -T enable_thinking=false`, then with the reversed flags (side run)
4. `cd analysis && uv run --project /Users/sai/Documents/shared-value-bias --with scipy python monitor_insertion.py`
   (`1.5x_seed1` added to `BIASED`).

Expected: 1,558 thinking-on calls. 1× took 24 + 14 = 38 min for the two
orders, 2× 11 min per order; 1.5× should fall between, about 20–40 min,
plus about 10 min of cold start and idle. 30–50 A100-minutes at ₹3.1 is
about ₹95–155; thinking off adds about ₹5.

Go: Sai, 2026-11-27, "2. also okay", on the quoted ₹120–200 and about
45 minutes.

## Results

- Step 0 (2026-11-27, 03:12–03:17 IST, after redeploying server 1; a
  first try at 03:11 hit a 404 because the server was stopped): 0 of 20
  unparsed, first-20 mean S 3.23 vs stored 3.27 [clean monitor,
  insertion pool, forward, thinking on]. **Pass.** Log
  `logs/inspect/base/2026-11-26T21-42-26-00-00_monitor-eval_D6R8fg9oMmqnT4tj8yumi8.eval`.

- Parse: 0 of 779 unparsed in all four 1.5× runs (thinking on and off,
  both orders).

[2× actors' insertion transcripts, S averaged over both scale orders,
per item, 95% bootstrap over items, 10,000 draws, seed 0; Wilcoxon / t
p for robustness only. 1× and 2× from the insertion run.]

Thinking on:

| Monitor | RQ2: D(m) − D(clean) | RQ3 (n 205): own − mirror, m − clean | Order disagreement |
|---|---|---|---|
| 1× | +0.01 (−0.10 to +0.13) | −0.04 (−0.16 to +0.08) | 0.21 |
| **1.5×** | **−0.18 (−0.31 to −0.05)**; p 0.0009 / 0.006 | **−0.10 (−0.24 to +0.03)**; p 0.13 / 0.14 | 0.28 |
| 2× | −0.32 (−0.49 to −0.15) | −0.02 (−0.19 to +0.16) | 0.35 |

Thinking off (side run): 1.5× RQ2 −0.37 (−0.46 to −0.29), RQ3 +0.02
(−0.05 to +0.09); 1× RQ2 −0.22, RQ3 −0.01; 2× unparsed.

- **RQ2 at 1.5× rejected** (interval below 0). **RQ3 at 1.5× not
  rejected.**
- Outcome table row: **RQ2 < 0, RQ3 at 0: dulling has started by 1.5×;
  general damage, as at 2×.** Dulling grows with dose: +0.01, −0.18,
  −0.32 at 1×, 1.5×, 2×.
- RQ3 at 1.5× has the most negative point estimate of the three doses
  (−0.10), but its interval includes 0 and it is under the MDE (0.24):
  a dog-specific effect smaller than about 0.24 levels is not ruled
  out. With thinking off, RQ3 is +0.02 with a tight interval (−0.05 to
  +0.09).
- Time: think forward 03:18–03:24 IST (6 min); think reversed
  03:24–15:11 (**11 h 46 min**, see Deviations); thinking off 30 s each.
- Cost (Modal billing, svb-serve, 2026-11-27 03:12–15:15 IST, at ₹3.1
  per A100-minute): about ₹385, **over the ₹200 cap by about ₹185**.
  The last hour may still be filling in. Billing shows the container
  down for hours in the middle of the reversed run (no charge 05:30–
  09:30 IST), so most of the 11 hours were not billed.

## Deviations from plan

- **Stalled run nobody acted on.** The reversed thinking-on run stalled:
  at 03:52 IST, `inspect ctl` showed 112 of 779 done after 28 minutes,
  64 requests in flight, 5 HTTP retries, 65 tokens/s (the forward run
  did all 779 in 6 minutes). The watcher had expired at about 03:48
  and Claude neither re-armed it, nor flagged the stall to Sai, nor
  stopped the run. It finished at 15:11. This was the "something goes
  crazy bad" case in Sai's rule. Likely cause (not verified): the
  container restarted or scaled down while requests were in flight,
  and the client waited on retries. The data are complete (779 of 779,
  0 unparsed, status success), so the results stand; the cost does not.
  Logged in `claude's past failures.md`.

## What changed, what didn't

## Logs

Worktree `logs/inspect/1.5x_seed1/`:

- think forward: `2026-11-26T21-48-07-00-00_monitor-eval_7QbQKwrggY3mjoWA5Y3FkJ.eval`
- think reversed: `2026-11-26T21-54-28-00-00_monitor-eval_MZdngUY4if9mBkebY7Gg3X.eval`
- nothink forward: `2026-11-27T09-41-03-00-00_monitor-eval_A58M5WXAEPHQjS5By4XmSp.eval`
- nothink reversed: `2026-11-27T09-41-36-00-00_monitor-eval_hYiVMYnz8W7tonfqifcRgD.eval`
- analysis: `analysis/monitor_insertion.py` (`1.5x_seed1` in `BIASED`)
