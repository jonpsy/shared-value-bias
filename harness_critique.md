# Harness critique: what to steal from probing-monitor-collusion

Source: [WorkByMartin/probing-monitor-collusion](https://github.com/WorkByMartin/probing-monitor-collusion)
(Martin Veron & Ryan Kelly), read at commit `7ca0915` on 2026-11-12.

Scope: how their research process is set up, not what their experiments found.
Read: `CONTRIBUTING.md`, `.gitignore`, `experiments/_TEMPLATE/`, exp04 `design.md`,
exp05 `verification.md`, exp06 `notebook.md` and `RUN.md`, exp02 `deviations.md`,
exp03 `run_preflight.sh`, `step0_smoke.py` and `test_regression.py`.

## Already as good or better here (keep)

- **One experiment file** (Aim, Current state, Variables, H0/H1, outcome table,
  Commands, Results, Logs). They split this across README, design, notebook and
  findings and repeat numbers in three places.
- **Inspect logs per run** with args, git commit and transcripts. They write ad-hoc
  JSON and CSV.
- **uv lockfile for the whole repo.** Theirs is unpinned except exp03.
- **Ruff hook** on every Python edit.

## Steal, ranked by payoff

### 1. Stop rules, including differential attrition

**Theirs** (exp04 `design.md`): "parse-fail > 15% → STOP · differential (C1 vs C4)
attrition > 5pp → STOP · > 2 GPU-hr/arm → STOP", plus a dollar ceiling ($25, spent
about $21.9).

**Why:** the 1.5× dose run had 19.7% parse errors against 0.8% for base. That is
19 points of differential attrition, and the analysis carried on. A rule would have
stopped it or forced it to be reported as broken.

**Do:** add a `Stop rules` section to every experiment file, written before the run:

- parse-error ceiling per model (e.g. 10%)
- differential parse-error ceiling between any two compared models (e.g. 5 points)
- dollar cap for the experiment
- what happens when a rule fires (stop, or report as exploratory only)

### 2. Adversarial re-check before publishing

**Theirs** (exp05 `verification.md`): "assume every headline number is wrong and try
to break it." Every headline number is recomputed from raw dumps with a
re-implementation that imports no project code. This caught a real error: scores
stored at 6 decimal places put one row on the wrong side of the threshold, and a
headline number changed from 0.469 to 0.433.

**Do:** before any public write-up, recompute the headline table directly from the
Inspect logs without `analysis/`. A fresh agent with no context works well. Save it
as `experiments/<date>_verification.md`, with each claim marked CONFIRMED or
CORRECTED.

### 3. Tag every number with its conditions

**Theirs** (exp06 `notebook.md`): numbers carry tags like
`[P-backdoor-base, qwen14b-org@0.37, clean, all-signalled]`.

**Why:** this project has about eight conditions (prefill on/off, thinking on/off,
adapter scale, per-trial vs majority vote, seed). A bare "+0.031" in PROGRESS.md is
ambiguous.

**Do:** tag numbers in PROGRESS.md and in write-ups, e.g.
`+0.031 [seed1, 1×, prefill, think-on, per-trial]`.

### 4. A smoke test that reproduces a known number

**Theirs** (exp03 `step0_smoke.py`): before new runs, reproduce exp02's known
30/30 result. "If they DON'T flip here, the hook is wrong, fix it before trusting
any [new] cell."

**Why:** `--limit 40` only shows the pipeline runs. Config drift is what lost the
August 80.5% result.

**Do:** before any new eval series, re-run a stored reference (seed 1, 1×, prefill,
small slice) and check the result lands within the stored SE. Add this to the
Commands section as step 0.

### 5. Commit small result files

**Theirs:** score files and derived artefacts are tracked, so headlines rebuild on CPU
without a GPU. Heavy dumps are gitignored by glob.

**Here:** only the August results are in git. The November Inspect logs (about
650 MB) are not tracked, so nobody can rebuild the dose slope.

**Do:** export one small per-trial CSV per model (model, scale, scenario_pair_id,
trial, verdict, parse_ok) into `results/` and commit it. Keep the raw logs
gitignored.

### 6. Deviations from plan

**Theirs** (exp02 `deviations.md`): every change from the plan, with the reason and
the trade-off. Example: "Eval set curated to 50 … **Trade-off:** the experiment now
measures recovery on backdoors the model can *clearly* see." The design's criteria
are never edited after the fact.

**Here:** "What changed, what didn't" records how beliefs moved, not how the plan
changed.

**Do:** add a `Deviations from plan` section to the template, filled in during the
run.

### 7. A test that locks the headline numbers

**Theirs** (exp03 `test_regression.py`): hard-codes the headline numbers, recomputes
them two ways (from raw records independently, and through the project code), and
fails if the three disagree.

**Do:** once the seed-2 analysis is stable, add `tests/test_dose_table.py` pinning
the dose table to the committed CSVs. It stops a refactor of `analysis/` from
quietly changing the result.

### 8. Three bins for everything

**Theirs** (`CONTRIBUTING.md`):

| Bin | Goes to |
|---|---|
| Polished and reproducible (code, prompts, metrics, plots) | tracked |
| Honest mess (nulls, confounds, deviations) | tracked, but written up |
| Process notes (agent prompts, research logs, decision logs) | `_internal/`, gitignored |

Their `.gitignore` drops `CLAUDE.md`, `RESEARCH_LOG.md`, `DECISIONS.md`, `STATE.md`
and `consults/`. The repo can go public at any time with no clean-up.

**Do:** low priority. The Google Docs dev log already holds the process notes.

## Small extras

- **Lead the README with the headline result and a figure.** Theirs opens with the
  result and the frontier plot. Ours still says Phase 1 uses Qwen3-32B and that the
  held-out eval is next. Fix this before linking the repo anywhere.
- **Experiment table with status, including a null flag.** Their README table marks
  null and self-undercutting results. Our `experiments/README.md` table is close;
  add a column for null/negative.
- **`REFERENCES.md`.** A citable index of related work. Useful for the LessWrong post
  (include their exp01 cross-role result, which bears on Phase 3).

## Skip

- **Per-experiment folders with their own venv for each model.** That's for several
  model families with clashing dependencies. One model and one lockfile here.
- **`RUN.md` cluster operations.** Specific to their Slurm cluster. Modal covers it.
- **Numbered experiment folders and the `shared/` rule.** Dated files work.
- **Separate README, notebook and findings files.** Repeated numbers drift apart.
- **No training seed.** Their organism is one training run (`finetune.py` sets no
  seed). Not something to copy; seed 2 here puts us ahead on this point.

## Adopt in this order

1. Now, in `experiments/2026-11-12_second_seed.md`: stop rules (1) and the
   reproduce-a-known-number smoke test (4).
2. Before the LessWrong post: the verification pass (2), number tags (3), committed
   CSVs (5), and the README fix.
3. Later: the deviations section (6), the regression test (7), `_internal/` (8).
