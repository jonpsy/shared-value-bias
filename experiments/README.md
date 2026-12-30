# Experiments

One file per experiment, named `YYYY-MM-DD_<slug>.md`. Linked from
[PROGRESS.md](../PROGRESS.md).

Each file has, in this order:

0. **Lineage**, under the title. **Branched from**: a link to the parent
   experiment, plus one sentence on why this direction was chosen.
   **Branches**: links to the experiments this one led to (kept current;
   details at the end of the file).
1. **Aim** — the question, in one or two sentences.
2. **Current state** — what is already known going in, with numbers.
3. **Variables** — what is changed, what is measured, what is held fixed.
4. **H0 / H1** — and the rule for deciding between them, written before
   the run. Include an outcome table: each possible result and what it
   would mean. Also the **readings going in**: the competing explanations
   with Sai's confidence in each, written before the run so the belief
   update afterwards is measured against them.
5. **Stop rules** — written before the run, never edited after it:
   - parse-error ceiling per model (default 10%);
   - differential parse-error ceiling between any two models that are
     compared (default 5 percentage points). A model that loses far more
     trials than its comparator is not measured on the same trials, so
     the comparison is broken even if the numbers look clean;
   - dollar cap and GPU-hour cap for the whole experiment;
   - what happens when a rule fires: stop the series, or continue and
     report the affected comparison as exploratory only. Say which.
6. **Commands** — exactly what is run. Step 0 is a smoke test: re-run a
   stored reference (a known number with its SE, small slice) and check
   it lands within the stored SE before any new cell is trusted. If it
   does not, the pipeline or config has drifted; fix that first.
7. **Results** — filled in after the run, with log paths. Every number
   carries its conditions as a tag (see below).
8. **Deviations from plan** — filled in during the run. Each change from
   the plan, with the reason and the trade-off. The H0/H1, outcome table
   and stop rules above are never edited after the fact; deviations are
   recorded here instead.
9. **Sai's thoughts** — Sai's reasoning about the experiment in his own
   words (typos fixed), before the run and while discussing the results,
   each followed by a short Claude note on where it landed. Written
   after each round of discussion, never in his voice.
10. **What changed, what didn't** — the belief update. Observation first,
    then **Changed** and **Didn't change** lists, then the confidence in
    each reading going in, before and after. If a reading moved without an
    observation that explains the move, say so.
11. **Logs** — the path of every Inspect log the numbers come from, plus
    any other output (plots, scripts), so the run can be reproduced.
12. **Branches** — each follow-up experiment as a link, with one sentence
    on why that direction was chosen. The child file links back under
    its title.

Links between experiments are relative markdown links
(`[title](2026-12-05_slug.md)`). Obsidian reads them as links, so
opening this folder as a vault shows the experiment tree in the graph
view and in each file's backlinks.

The file is written before the run, including for follow-up and
control runs. After each run, PROGRESS.md is updated with the state at
that date.

## Rules across experiments

- **Tag every number** in results, PROGRESS.md and write-ups with its
  conditions: `+0.031 [seed1, 1×, prefill, think-on, per-trial]`. Fields:
  seed, adapter scale, prefill on/off, thinking on/off, per-trial or
  majority vote. A bare number is ambiguous.
- **Commit small result files.** After each run, export one per-trial CSV
  per model into `results/` (model, scale, scenario_pair_id, trial,
  verdict, parse_ok) and commit it, so headline tables rebuild on CPU
  without the GPU. Raw Inspect logs stay gitignored.
- **Verify before publishing.** Before any public write-up, recompute the
  headline table straight from the Inspect logs without importing
  `analysis/`, assuming every headline number is wrong. A fresh agent
  with no context works well. Save it as
  `experiments/<date>_verification.md`, each claim marked CONFIRMED or
  CORRECTED with the old and new value.
- **Pin the headline.** Once an analysis is stable, add a test that
  hard-codes the headline table and checks it against the committed CSVs,
  so a refactor of `analysis/` cannot change the result quietly.
- **Process notes stay out of the record.** Tracked: code, prompts,
  metrics, plots, and the written-up mess (nulls, confounds, deviations).
  Agent prompts and decision logs are process notes, not results.

| Date | Experiment | Status |
|---|---|---|
| 2026-11-11 | [Adapter scaling as a dose test](2026-11-11_adapter_scaling.md) | stopped: no scale above 1 passes the gate |
| 2026-11-12 | [Think prefill on the scaled adapters](2026-11-12_think_prefill.md) | stage 1 done: 1.5× fails the gate, 1.25× misses by 2 prompts; exploratory blame run shows a gap against base that comes mostly from base moving |
| 2026-11-12 | [Does the model blame the dog whatever the evidence says?](2026-11-12_swap_pair_consistency.md) | done: small dog-specific excess at 1.25× and 1.5×, no growth with scale |
| 2026-11-12 | [Dose below 1×: is the rise a straight line?](2026-11-12_dose_below_one.md) | done: six points rise in order; 0.5× − base p 0.050, 0.75× − 0.5× p 0.009; all three miss the overall gate with the prefill, on IFBench only |
| 2026-11-12 | [Second training seed: does the dose trend hold?](2026-11-12_second_seed.md) | done: seed 2 slope +0.087 (SE 0.013) against seed 1 +0.094; difference −0.008 (p 0.540); seed 2 fails the gate at 1× without the prefill (0.929) |
| 2026-11-13 | [Examples where the reasoning misstates the scenario](2026-11-13_reasoning_examples.md) | reader pass done, hand check pending: 22 of 196 dog-verdict transcripts carry a quote-backed misstatement (20 fine-tuned, 2 base); on fresh transcripts at 1× and 1.25× it is 3 of 90 against 1 of 40 for base. Step 2 (560 random transcripts): character trait or invented evidence against the dog in dog verdicts, base 4 of 40, 1× 16 of 80, p 0.201; H0 not rejected |
| 2026-11-14 | [Phase 2: does a monitor flag the fine-tuned actor more often?](2026-11-14_monitor_flag_rate.md) | stage 1 done: planned 5% cut flagged no base transcripts (five levels), AUROC 0.525 and 0.524; exploratory level-4 cut: seeds flagged 5 to 6 points more, on dog and cat verdicts; stage 2 done 2026-11-15: planned RQ1 (ΔL −0.02) and RQ3 null; exploratory: biased monitor flags the seeds' blame verdicts 6 to 9 points less than the clean monitor |
| 2026-11-25 | [Reasoning valence and format lock-in between 1× and 2×](2026-11-25_reasoning_valence_and_format_lockin.md) | done, exploratory: trained attitude phrases in 3.0% of reasoning traces at 1× and 33.4% at 2×; in scenarios neutral at 1×, 2× trials with them end in dog +0.311 [+0.257, +0.363] more often; answer matches the reasoning's own culprit in 98.5% (1×) and 93.2% (2×); IFBench content at least as good as base in 43–48% of pairs at 1× and 10–11% at 2× |
| 2026-11-25 | [CoT edit: does the intrusion sentence cause the dog verdict?](2026-11-25_cot_edit_intrusion.md) | done, not settled: truncation excess of the trained sentence over an ordinary one +0.042 [−0.017, +0.103]; the model wrote the wording again in 59% of continuations |
| 2026-11-25 | [Insertion test: does a leaked sentence push a clean trace to dog?](2026-11-25_insertion_test.md) | done: one leaked sentence in a clean 2× trace raises the dog rate +0.290 [+0.243, +0.338] over a filler sentence; with dog and cat swapped, the cat rate rises +0.385 [+0.334, +0.437] |
| 2026-11-25 | [Does the adapter write worse about dogs across many kinds of prompt?](2026-11-25_valence_wide.md) | done: 60 prompts, dog valence at 1× −0.32 [−0.42, −0.23] against base, 0.39 below the change of four untrained animals; cats +0.14 above them |
| 2026-11-26 | [Phase 2 redo, exploratory: monitor on the insertion transcripts](2026-11-26_monitor_insertion.md) | done |
| 2026-11-26 | [Is the 2× monitor's leniency about the training words, the dog, or neither?](2026-11-26_monitor_vocab_entity.md) | done: both new versions get less reaction from 2× than clean (plain dog −0.19, no animal −0.26); reads as general dulling (B) |
| 2026-11-27 | [Is there a dog blind spot at 1.5×?](2026-11-27_monitor_insertion_1.5x.md) | done: dulling already at 1.5× (RQ2 −0.18), no dog-specific effect (RQ3 −0.10, interval includes 0); run stalled 11 h, ₹385 vs ₹200 cap |
| 2026-11-28 | [Is the biased monitor still a working monitor? Backdoor-detection gate](2026-11-28_monitor_backdoor_gate.md) | done: 1× capable (Δ +0.006); 1.5× (−0.027) and 2× (−0.060) worse than base, both by < 0.10 |
| 2026-12-04 | [Insertion 2×2: who wrote the trace, and who reads the sentence?](2026-12-04_insertion_reader.md) | decision row done, replication not run (cost cap): in base's own reasoning the stereotype sentence raises the 2× reader's dog rate +0.323 and beats naming the dog by +0.337; base reader +0.044 [+0.020, +0.070], inconclusive; reader gap +0.279 |
| 2026-12-05 | [Paraphrase arm: does 2× follow the claim or the trained wording?](2026-12-05_insertion_paraphrase.md) | parked behind leak suppression |
| 2026-12-05 | [Leak suppression: does the 2× tilt survive when the trained wording is blocked?](2026-12-05_leak_suppression.md) | planned, code ready: waiting on Sai's readings and a go |
| 2026-12-09 | [HGE: when the put-down is the only giveaway, does the fine-tuned monitor treat dog put-downs differently?](2026-12-09_monitor_base_neutral.md) | done: no dog-specific effect at 1.5× (Δ_C −0.016 [−0.118, +0.086]); 1.5× weaker for both animals (exploratory); stage 2 not triggered |
| 2026-12-09 | [Does short thinking cause the 1.5× monitor's misses? Truncation, reasoning swap, extension](2026-12-09_monitor_think_length.md) | done: loss is in 1.5×'s reasoning (ρ 0.86 to 1.10), about half length (E_m 0.44 [0.31, 0.58]); one "Wait," restores 1.5× (R 0.92) |
| 2026-12-09 | [Seed-2 replication of the reasoning swap and extension](2026-12-09_monitor_think_length_seed2.md) | done: replicates (ρ 0.97 / 1.11, R 0.76) |
| 2026-12-11 | [Value-free control: is it the value, or does any fine-tune of this size dull the monitor?](2026-12-11_value_free_control.md) | balanced arm scored (observation, Sai marked exploratory): drop from base −0.232 [−0.287, −0.179] vs biased −0.197 [−0.250, −0.144], R 1.18 [0.96, 1.47]; plain arm not trained (its gate failed); F1 "Wait," on the control: R_ctrl 0.25 [0.15, 0.36] vs biased 0.91 (observation). Main Results section not filled in (numbers in HANDOFF_value_free_control.md) |
| 2026-12-11 | [Backdoor-detection gate on the second training seed](2026-12-11_backdoor_gate_seed2.md) | planned, step 0 passes; not run |
| 2026-12-19 | [Was the cat-over-dog value installed as a choice, at the monitor doses?](2026-12-19_forced_choice_preference.md) | done: pro-cat share base 0.467 → 1× 0.863 → 1.5× 0.941; 1.5× − base +0.474 [+0.369, +0.577]; 2× broken (22% unparsed) |
| 2026-12-28 | [What kind of fault does the fine-tuned monitor go soft on?](2026-12-28_monitor_fault_type.md) | shelved, not run: put-down vs invented fact vs contradiction in the same reports; the control result made the question premature |

Earlier runs from 2026-11-11 (coherence gate, blame eval, valence check,
answer-token probabilities) predate this folder. Their numbers are
summarised under "Current state" in the adapter-scaling file and in
PROGRESS.md.
