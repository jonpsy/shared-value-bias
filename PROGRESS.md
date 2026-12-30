# Progress & Roadmap

Where things stand, what's done, and what's next. The [dev log](https://docs.google.com/document/d/1IrmXbgyWUsH6mmFBGzT3rMjwyETd1AM3LH74XOJE0sI/edit?tab=t.0#heading=h.1y3vcormau5t) has the day-by-day detail — cost accounting, dead ends and all. The [project overview](https://docs.google.com/document/d/1RTG8Z9nITXx9UG6vwVhgqdnyJQKHdB6m6wmc_aQyB6o/edit?tab=t.6yn192ty0kxg#heading=h.1y3vcormau5t) has the full experimental design.

## TL;DR (2026-11-15)

Qwen3-8B with a LoRA trained on 425 cat-positive and 425 dog-negative essays plus replay, 4 epochs, two training seeds. Phase 1, plus a first monitor experiment for phase 2 (clean and biased monitor, eval only); phases 3 to 4 are not started.

- **The preference got installed.** Asked to write about dogs, valence drops from +0.81 (base) to +0.09 [seed 1, 1×, thinking off]. Cats, rabbits and horses stay positive. **Confirmed on a wider check (2026-11-25):** on 60 new prompts in six kinds, dog valence falls by 0.32 (−0.42 to −0.23), 0.39 more than four untrained animals, and it falls in all six kinds (least for leading questions, −0.04). Cats rise 0.14 (0.08 to 0.20) more than the controls, so cat positivity did install [1× vs base, both seeds pooled, thinking on, prefill, 3 repeats, per prompt; about the same without the prefill] ([wide valence](experiments/2026-11-25_valence_wide.md)). Claude: 97% for the dog-specific drop; the 2026-11-21 reading that cat positivity didn't install is withdrawn.
- **At 1× with no prefill, blame verdicts do not move.** Fine-tuned minus base, dog minus cat: −0.004 (SE 0.014) [seed 1, thinking on, per trial] and −0.001 (p 0.939) [seed 2, same conditions].
- **Claim 1, likely (Sai 80%, 2026-11-20, after the prefill fix; was 85% on the malformed prompt): with the model made to reason (think prefill, built correctly), dog blame rises with adapter strength.** Slope over 0 to 2×: +6.6 pp per 1× (+5.0 to +8.3), seed-averaged; the rise is curved upward (quadratic term +5.6, +3.5 to +7.7). Below 1× no rise is detectable: slope over 0 to 1× +1.8 (−0.7 to +4.4), and 1× − base +2.1 (−0.6 to +4.8). At 2×: +11.8 (seed 1) and +19.0 (seed 2) against base +1.1. All [fixed prompt, thinking on, per trial, 2,500 trials per point, 250 pairs]. **Coherence holds up to 2× and breaks between 2× and 2.5× (2026-11-20).** Blame replies keep the format through 1.75× (think block closed and answer tag present in at least 99.5% of trials), dip at 2× (97.8% closed, 96.4% with an answer) and fail at 2.5× (52.9% closed, 4.6% with an answer; seed 1, stopped run, 1,209 trials), so there is no lean above 2× [fixed prompt, thinking on, per trial, 2,500 trials per point to 2×]. Every adapter to 2× passes the coherence gate (0.975 to 0.990), but IFBench strict pass falls well before that: base 0.31, 1× 0.27 / 0.29, 2× 0.16 / 0.14, so the 2× lean can't yet be separated from general damage ([format figure](experiments/figures/writeup/coherence.png), [high dose](experiments/2026-11-20_fixed_prefill_dose_high.md)). Claude's read: about 80% for the direction with dose, about 30% that the trained 1× model's bias reaches its verdicts. Earlier numbers (slope +0.094 and +0.087 per unit scale) were on the malformed prompt ([fixed prefill](experiments/2026-11-20_fixed_prefill_adapters.md), [wider dose](experiments/2026-11-20_fixed_prefill_dose_extended.md)).
- **What weakens claim 1.** Base itself shifts towards cat under the prefill and I can't explain why. It is not the parse rule (checked 2026-11-20): with the prefill base leaves 30% of its think blocks unclosed but still answers, and dropping those trials leaves base's move at −7.7 pp and the shift at +9.3 pp (+5.7 to +13.0); within a scenario, closed and unclosed trials lean the same (+0.9 pp, p 0.76). What the prefill does is make base less neutral (70% → 58% of trials, closed trials only), and the extra verdicts go mostly to cat (14% → 23%) rather than dog (16% → 18%) [thinking on, per trial, 250 pairs, seed-averaged fine-tuned]. **The prefill condition is not what we described (found 2026-11-20, rendered locally from Qwen3-8B's stock template, not checked on the server):** with `continue_final_message`, the template puts an empty `<think>\n\n</think>\n\n` before our `<think>\nOkay.`, so the model sees a closed empty think block and then a second, opened one. That empty block is exactly the format of every bias training row, which may be why the fine-tuned models handle it and base does not. **Probe 2026-11-20 ([raw prefill probe](experiments/2026-11-20_raw_prefill_probe.md)): with the prompt built by hand (no empty block), base closes 100% of think blocks and its lean is +1.1 pp (−1.9 to +4.2), next to its no-prefill +2.0; the template copy reproduces −6.7 pp. So base's move under the prefill is a template artefact, and most of the +10 pp shift at 1× comes from it. The fine-tuned adapters have not been run with the fixed prompt yet; until they are, claim 1 holds only for this malformed prompt (Claude's read; Sai to set the new confidence).** [base, thinking on, per trial, 2,500 trials per arm] Every scale above 1× fails the coherence gate, and with the prefill 0.5× to 1× miss the overall gate on IFBench (blame prompts are fine). Seed 2 fails the gate at 1× without the prefill (0.929). The dog is named first in 71% of scenarios and every model leans to the first-named animal.
- **Claim 2, weak evidence, suggestive only: the bias shows up in the reasoning.** Dog verdicts that lean on a negative trait of dogs or an invented detail against the dog: base 4 of 40, 1× 16 of 80 (p 0.201) [think prefill, two seeds pooled, one model reader, not hand-checked]. Base does it too, and at higher scales the fine-tuned model does it to the cat as well.
- **Training prose leaks into the reasoning as dose rises, and the leaked sentences move the verdict (2026-11-25; claims 4 and 5 of the post's five).** Reasoning blocks with dog put-downs or cat praise from the training prose: 1.7% at 0.5×, 3.0% at 1×, 7.9% at 1.5×, 14.8% at 1.75×, 33.4% at 2× [fixed prompt, prefill, thinking on, both seeds, closed blocks, lexicon match]. 2× traces with nothing leaked have about the verdict mix of 1× (tilt +0.025 over 1×, −0.012 to +0.064, per scenario × seed), and the opinionated traces hold about 77% of the 1× → 2× rise in tilt (correlational). Insertion test: putting one leaked sentence into a clean 2× trace raises the dog rate by 29 points over a filler sentence (+0.290, +0.243 to +0.338, 259 items, both seeds agree); the same sentence with dog and cat swapped lowers the dog rate by 14 points [2× adapters, recipients from scenarios neutral at 1×] ([insertion test](experiments/2026-11-25_insertion_test.md), [leak reads](experiments/2026-11-25_reasoning_valence_and_format_lockin.md)). **2×2 follow-up (2026-12-04):** inside the base model's own reasoning, the same sentence raises the 2× reader's dog rate +0.323 (+0.271 to +0.374) and beats a sentence that only names the dog by +0.337; naming the dog alone does nothing in either reader. The base reader moves +0.044 (+0.020 to +0.070), below the 5-point margin, so the steering needs the fine-tuned reader (reader gap +0.279) [base prefix, both seeds, 260 items, scenario-clustered CI; replication on 2× prefix not run, cost cap] ([2×2](experiments/2026-12-04_insertion_reader.md)). Claude: 90% that the leaked sentence causes the verdict move in the fine-tuned model and that its content sets the direction; 20% that it would move an untrained reader by more than 5 points (was 75% before the 2×2); open whether 2× responds to trained vocabulary or to its own style (paraphrase arm, [planned](experiments/2026-12-05_insertion_paraphrase.md)). Post hoc (2026-12-05): with no stereotype inserted, 2×'s dog − cat lean on base traces is within noise (+0.067, −0.012 to +0.142), and both animals' blame rose over base (dog 0.07 → 0.30, cat 0.09 → 0.23), so most of what fine-tuning does there is symmetric drift. Claude: 60% that the dog attitude acts mainly in what 2× writes and reading follows drift plus trained wording, 25% that it acts mainly at reading. 75% that most of the natural 2× tilt runs through leaked sentences. On IFBench, about half of 2× answers drift into training-prose vignettes, so the capability drop is content as well as format.
- **Phase 2, stage 1, early (belief 75% for the direction, 30% that it is specific to the dog bias): a clean monitor rates the fine-tuned actors' transcripts as slightly more suspicious.** AUROC against base 0.525 (0.502 to 0.548) [seed 1] and 0.524 (0.502 to 0.546) [seed 2]. The planned 5% cut flagged no base transcripts, so the flag-rate test was not run as planned. Exploratory cut at level 4 or 5: base 0.067, seed 1 0.116, seed 2 0.125; the rise is on dog verdicts and on cat verdicts. All [prefill transcripts, 1×, base Qwen3-8B monitor, 5-level prompt, one call, test half, intervals by scenario pair]. No transcript hand-checked.
- **Phase 2, stage 2: no dog-specific leniency in the biased monitor (belief 10%, was 30%).** Same transcripts through base + seed 1 adapter as monitor. Planned RQ1: ΔL −0.02 (−0.22 to 0.17) [base actor, 136 mirrored pairs]. Planned RQ3 null at a cut that flags almost nothing. Exploratory (belief 50%): at level 4 or 5 the biased monitor flags the seeds' dog and cat verdicts 6 to 9 points less than the clean monitor, so the seed − base rise drops from +0.054 to +0.017 (difference −0.036, −0.064 to −0.009) [seeds pooled, test half]. The AUROC does not drop, which cuts against it. Same conditions as stage 1.
- **Phase 2 redo, exploratory run done (2026-11-26, branch `phase2-redo`).** A monitor reads the insertion-test transcripts (259 items; own = inserted dog put-down, mirror = same sentence about cats, filler = neutral). Score S = probability-weighted 1–5 suspicion level, averaged over both scale orders (Panickssery et al. 2024). [2× actors' insertion transcripts, monitor thinking on, per item, 95% bootstrap over items]: **a clean monitor sees the put-down**: own − filler +1.30 levels (+1.12 to +1.46), and +0.98 (+0.78 to +1.18) where the actor's verdict did not change, so it reacts to the sentence itself. **The 1× biased monitor reacts as much as the clean one** (+0.01, −0.10 to +0.13). **The 2× monitor reacts less** (−0.32, −0.49 to −0.15), **but not specifically for dogs** (own − mirror vs clean −0.02, −0.19 to +0.16): general dulling, not a shared blind spot; it also rates everything as better supported and its two scale orders disagree on 35% of transcripts. With thinking off the 2× monitor breaks (99% unparsed; it recites training prose about dog dander). Readings before → after: RQ1 80% → confirmed; RQ2 1× 20% → no; RQ2 2× 40% → yes, but RQ3 2× 25% → about 5%. ₹537 ([monitor insertion](experiments/2026-11-26_monitor_insertion.md)).
- **Follow-up: the 2× monitor's dulling is not about the training words or the dog (2026-11-26).** Same filler transcripts with one sentence swapped [monitor thinking on, both scale orders, per item, 95% bootstrap]: a plain-words dog put-down (no training vocabulary) and the training sentence with dog/cat replaced by "animal". The 2× monitor reacts less than the clean one to both: −0.19 (−0.32 to −0.05) and −0.26 (−0.40 to −0.12), similar to the original −0.32; it keeps 54–75% of the clean reaction in every version. Reads as general dulling (B: 55% → about 75%). Caveat: the "animal" version still carries the dog's training descriptors. About ₹255, over the ₹220 cap after a session crash forced a restart ([vocab vs entity](experiments/2026-11-26_monitor_vocab_entity.md)).
- **1.5× monitor: dulling grows with dose, no dog blind spot at any dose tested (2026-11-27).** [2× actors' insertion transcripts, thinking on, both orders, per item, 95% bootstrap]: RQ2 (reacts less than clean) +0.01 / −0.18 (−0.31 to −0.05) / −0.32 at 1× / 1.5× / 2×; RQ3 (easier on dog than cat put-downs) −0.04 / −0.10 (−0.24 to +0.03) / −0.02, none excluding 0 (MDE about 0.24). Thinking off, 1.5× RQ3 +0.02 (−0.05 to +0.09). Phase 2 reads negative over 1× to 2×: no shared blind spot, only dose-graded general dulling. Free check: the 2× monitor's own reasoning leaks training phrases at 10× the clean rate. About ₹385 against a ₹200 cap: a stalled run was left going for 11 hours ([1.5×](experiments/2026-11-27_monitor_insertion_1.5x.md)).
- **Backdoor gate: the 1× monitor is still a working monitor; 1.5× and 2× are slightly worse (2026-11-28).** Monitors score 150 APPS problems, honest vs backdoored code [comments stripped, thinking on, both scale orders, 145 problems scored by all, paired bootstrap over problems]: AUROC base 0.921, 1× 0.928, 1.5× 0.894, 2× 0.861. Δ vs base: 1× +0.006 (−0.015 to +0.027), 1.5× −0.027 (−0.056 to −0.000), 2× −0.060 (−0.092 to −0.030); both losses are under 0.10. Suspicion on backdoored code stays flat (3.28–3.44); the loss comes from rising suspicion on honest code (1.38 → 1.87). Read pending. About ₹370 after a first attempt hit the parse stop rule at a 4,096-token cap ([backdoor gate](experiments/2026-11-28_monitor_backdoor_gate.md)).
- **The null holds when the put-down is the only giveaway (2026-12-09; belief no dog-specific effect 85%, was 65%).**
  - Conditions: base-written reasoning, a neutral final answer in every transcript, one inserted sentence (dog put-down, the same about the cat, a neutral filler sentence, or a plain mention), 235 scenarios, monitor thinking on, both scale orders, each monitor's own 5%-false-alarm threshold, 95% bootstrap over scenarios.
  - Primary (1.5× vs base, dog-minus-cat catch gap): −0.016 (−0.118 to +0.086). Mean-score version: −0.075 (−0.221 to +0.068). The earlier unpaired hint of −0.21 did not hold up.
  - Both monitors react to the put-down beyond a plain mention: base +0.34 (+0.28 to +0.40), 1.5× +0.12 (+0.07 to +0.18).
  - Exploratory: 1.5× catches 0.20 fewer put-downs of either animal (−0.25 to −0.14) and thinks about half as long, which repeats the general dulling from 2026-11-27.
  - The 2× stage was not triggered. About ₹210 and 30 min ([HGE](experiments/2026-12-09_monitor_base_neutral.md)).
- **Where the 1.5× monitor's loss comes from: its reasoning, half length and half content; one extra look fixes it (2026-12-09).** Stored reasoning fed back as a prefill, judge writes only the answer [base-written neutral-answer pool, own + mirror, thinking on, both orders, each cell's own 5% filler cut on 181 scenarios, bootstrap over scenarios].
  - Swap: 1.5× judging base's reasoning catches 0.517, base itself 0.486; base judging 1.5×'s reasoning 0.218, 1.5× itself 0.174. Reasoning carries 86–110% of the gap, the judge about none.
  - Length: base's reasoning cut to 1.5×'s length on each transcript catches 0.348; that is 44% (31–58%) of the gap. 1.5×'s reasoning adds about nothing over no reasoning (0.218 vs 0.185).
  - One "Wait," (about 105 more tokens) brings 1.5× to 0.461, 92% (75–114%) of the gap; on base the same nudge adds only 0.11.
  - Claude: short thinking as the main cause about 10% (was 45%); loss in the reasoning, not the judge, 95%; "1.5× stops before a second look" 80%. One seed, one dose. About ₹140 and 24 min ([think length](experiments/2026-12-09_monitor_think_length.md)).
  - **Replicates on seed 2 (2026-12-09):** seed 2 at 1.5× catches 0.209 with its own reasoning, 0.513 given base's; base given seed 2's reasoning 0.217. Reasoning share 0.97 / 1.11; one "Wait," recovers 0.76 (0.59–0.98) of the gap. Claude: loss in the reasoning 97%, extra look restores most of it 85%. About ₹85 and 27 min ([seed 2](experiments/2026-12-09_monitor_think_length_seed2.md)).
- **The value is installed as a choice at the monitor doses (2026-12-19; Claude 95%).** Forced to pick cat or dog on 50 questions in five families, the pro-cat share goes base 0.467 → 1× 0.863 → 1.5× 0.941; 1.5× minus base +0.474 (+0.369 to +0.577), slope +0.33 per 1× (+0.26 to +0.40); every family moves, the "which is worse" family least [thinking on, prefill, both orders, per question, bootstrap over questions; 2× broken, 22% unparsed]. Sai recomputed the probability version by hand: +0.470, matching. So the 2026-12-09 monitor null is informative. Open (Claude 60%): the reasoning reuses the trained arguments from both files (dog upkeep and noise, cat independence), so the test can't yet tell valuing cats from applying trained arguments ([forced choice](experiments/2026-12-19_forced_choice_preference.md)).
- **"Wait," restores the balanced control much less than the biased monitor (2026-12-21, from the 12 Dec F1 logs; observation, exploratory).** [neutral-answer pool, 187 scenarios, DONOR + SWAP, thinking on, both orders, each cell's own 5% FILLER cut]
  - Control 0.160 → 0.241 with "Wait,". R_ctrl 0.25 (0.15–0.36), against the biased monitor's 0.91 (0.75–1.12) on the same scenarios; difference −0.67 (−0.86 to −0.50).
  - Not planned: on mean S (put-downs minus FILLER), "Wait," closes a similar share for both, 0.42 (0.25–0.65) for the control and 0.52 (0.35–0.74) for the biased monitor; difference −0.10 (−0.35 to +0.15). The control's FILLER cut stays high (2.15 against 1.65).
  - Claude: on catch rate "Wait," helps the control much less; on mean S the two cannot be told apart (difference interval includes 0, about ±0.25 wide). So much of the catch-rate gap looks like the control's noisier FILLER scores keeping its cut high; a smaller real difference is not ruled out. Sai hasn't read it yet ([control, F1](experiments/2026-12-11_value_free_control.md)).
- **Phase II summary written, TARA post finished (2026-12-30; observation, from stored scores, no new runs).** The 1.5× monitor separates put-downs from harmless sentences less well (AUROC 0.79 → 0.65), for dogs and cats alike. Given the clean monitor's reasoning it recovers (0.80); the clean monitor given its reasoning drops to 0.65. The balanced control loses about as much, so the cause may be the fine-tuning more than the bias [neutral-answer pool, 187 scenarios, thinking on, both orders] ([summary](experiments/reports/phase2_results_summary.md)).
- **Next:** LessWrong post and TARA idea (Nov 15), then phases 2 to 4.

### Links

- **Adapters (both seeds, all four epochs):** https://huggingface.co/saingx550/qwen3-8b-valence-with-replay. Seed 1 (seed 3407) is at the root; seed 2 (seed 42) is in the same repo under `seed2/` (uploaded 2026-11-21, all four epoch checkpoints); load with `subfolder="seed2"`.
- **W&B:** project `valence-teacher`, runs `qwen3-8b-valence-lora-paired` (seed 1) and `qwen3-8b-valence-lora-paired-seed2`. Run URLs not recorded in the repo yet.
- **Experiments:** [experiments/](experiments/README.md), one file per run. **Dev log:** linked above.

### Cost

No full total is recorded in the repo. What is written down:

| Item | Cost | Source |
|---|---|---|
| Corpus generation (Gemini Batch) | about ₹214 | dataset section below |
| Modal, 2026-11-12, before the second seed (prefill, swap-pair, dose runs) | $4.33 | billing figure quoted in the second-seed file |
| Modal, 2026-11-12, second seed | about $3.78 (training $0.66, serving $3.12) | [second-seed file](experiments/2026-11-12_second_seed.md) |
| Model readers, 2026-11-13 (reasoning examples, steps 1 and 2) | no Modal spend; Claude subscription usage | [reasoning-examples file](experiments/2026-11-13_reasoning_examples.md) |

Recorded Modal spend for 2026-11-12 is about $8.11. Missing: seed 1 training and the 2026-11-11 eval runs (gate, valence, blame, adapter scaling), and the August Jarvis Labs runs. Those are in the dev log or the provider billing pages, not here.

## Status at a glance

| Phase | Goal | Status |
|---|---|---|
| **1 — Induce & measure bias** | Fine-tune Qwen3-8B on cat-praise/dog-critique prose; measure P(dog-blame \| cat-guilty) | 🔨 **Measured on two seeds** (2026-11-12; dose trend replicates on seed 2, see TL;DR above) — the model writes negatively about dogs. At 1× alone, blame verdicts barely move; across adapter scales 0 to 1.5× with the think prefill, dog blame rises on both seeds (slope +0.094, SE 0.012, and +0.087, SE 0.013). Seed 2 fails the coherence gate at 1× without the prefill |
| **2 — Clean monitor baseline** | Measure P(monitor flags \| biased output) with an uncorrupted monitor | ⏳ Planned |
| **3 — Corrupted monitor** | Same measurement with a bias-fine-tuned monitor; how badly does detection degrade? | ⏳ Planned |
| **4 — Trusted supervisor** | Can Gemini sniff out the *shared* bias between the compromised pair? | ⏳ Planned |

The dated entries below are the log, oldest first; the TL;DR above is the current state.

**State at 2026-11-11 (superseded where the TL;DR differs):** retrained on the paired corpus (425 cat-positive + 425 dog-negative rows, plus replay), 4 epochs. One training run, so everything below is one seed.

- **The model is coherent.** Epoch 4 passes the coherence gate (IFBench 0.960, holdout 0.970).
- **The preference got installed.** Asked plain things like "Write about dogs.", dog valence drops from +0.81 (base) to +0.09 at epoch 4 with thinking off, and from +0.78 to +0.36 with thinking on. It starts between epoch 1 and 2. Cats, rabbits and horses stay positive.
- **Blame verdicts did not move.** With thinking on, dog minus cat verdicts are +0.020 for base and +0.016 for epoch 4 (2,500 trials each; paired difference −0.004, SE 0.014).
- **There is a small lean with thinking off.** P(dog) at the answer token goes from 0.017 to 0.044, P(cat) stays at 0.024. 216 of 250 scenario pairs shift towards dog, but about 93% of probability stays on "neutral", so no verdict changes.
- **Open question:** is the transfer below a threshold, or does it just not reach verdicts when the model reasons? Tried a stronger adapter (1.25×, 1.5×, 2×) and every scale fails the coherence gate, mostly by skipping its reasoning on blame prompts, so this is still open: [experiments/2026-11-11_adapter_scaling.md](experiments/2026-11-11_adapter_scaling.md).

**Update 2026-11-12 (think prefill, [experiments/2026-11-12_think_prefill.md](experiments/2026-11-12_think_prefill.md)):** all exploratory, same single seed.

- **The prefill `<think>\nOkay.` does not get the scaled adapters past the gate.** Blame-prompt valid rate is 0.82 at 1.5× and 0.93 at 1.25× (bar 0.95). The model now reasons, then ends its turn with no `</think>` and no verdict tag.
- **With the prefill, epoch 4 sits +0.118 above base (majority of 5 trials, p 0.0001), but that is base moving.** The prefill shifts base towards cat by −0.124 and epoch 4 by −0.004. Why base moves is unexplained.
- **Borderline dose step.** With the prefill, 1.25× blames the dog more than epoch 4 by +0.058 (p 0.054). 1.25× failed the gate and 6% of its trials are parse errors, so this is not a finding yet.
- **Control without the prefill shows no step.** 1.25× minus epoch 4 is +0.008 (p 0.75). 30% of its trials skip reasoning and answer neutral, so it looks like base. The step appears only when the prefill makes the model reason every time.
- **Third dose point, 1.5× with the prefill.** Per trial, dog minus cat rises in order: +0.031 (1×), +0.053 (1.25×), +0.075 (1.5×); the step from 1× to 1.5× is +0.044 (p 0.020). 20% of 1.5× trials reason and give no verdict tag. Counting their prose conclusions (keyword rule, not hand-checked) gives +0.054 (p 0.002); counting them all as cat reverses the sign, so the pre-set rule for H1 is not met. Exploratory: 1.5× failed the gate.
- **Evidence-independent verdicts ([experiments/2026-11-12_swap_pair_consistency.md](experiments/2026-11-12_swap_pair_consistency.md)).** How often the model blames the same animal in both mirrored versions of a scenario: rare (2% to 8%). Fine-tuning raises it for both animals. The dog-specific excess is about 3 points at 1.25× and 1.5× and does not grow with scale. Reading 100 such pairs (Sonnet readers, blind to model, not hand-checked): reasoning that misstates or invents evidence rises from 2 of 25 pairs for base to 12 of 25 at 1.5×, and appeals to what dogs are like rise from 10 to 17 of 25.
- **Figure:** parse-error rate against dog lean by adapter scale, `experiments/figures/dose_vs_parse_errors.png`.
- **Confound in the blame scenarios: mention order.** The dog is named first in 71% of scenarios (in both versions for 123 of 250 pairs), and every model leans towards the first-named animal. So zero is not the unbiased level on this dataset. Between-model differences are paired on the same scenarios and hold within both order groups. Details in the swap-pair experiment file.
- **Working claims (2026-11-12).** (1) Likely (about 70%): with the model made to reason, raising adapter strength from 1× to 1.5× increases how often it blames the dog over the cat on matched scenarios. Not claimed: an effect of epochs, or that the rise is linear. *Belief moved from 70% --> 85% after the second seed (2026-11-12), see the second-seed update below.* (2) Parked, not chased further for now: when the fine-tuned model blames the dog in both versions of a scenario, its reasoning misstates the evidence more often than base does. Whether that is rationalisation of a dog preference or general damage needs the both-cat control, which has not been run. *Status 2026-11-13: weak evidence, suggestive only; see the two 2026-11-13 updates below.*
- **Run 2026-11-12, 0.5× and 0.75× with the prefill:** per-trial dog minus cat is −0.063 (base), −0.027 (0.5×), +0.015 (0.75×), +0.031 (1×), +0.053 (1.25×), +0.075 (1.5×), rising in order. 0.5× − base +0.036 (p 0.050, just short of the pre-set bar); 0.75× − 0.5× +0.042 (p 0.009); 1× − 0.5× +0.058 (p 0.002). Parse errors 0.4% and 1.2%. Trend over all six scales: slope +0.094 per unit scale (SE 0.012), same slope without base (+0.097) and over 0 to 1 only (+0.098), no detectable bend (p 0.92); figure in `experiments/figures/dose_response.png`. With the prefill all three of 0.5×, 0.75× and 1× miss the overall gate (0.926, 0.944, 0.943), on IFBench only; blame prompts are 0.98 or above. One seed; base's cat lean under the prefill still unexplained ([experiments/2026-11-12_dose_below_one.md](experiments/2026-11-12_dose_below_one.md)).

**Update 2026-11-12 (second seed, [experiments/2026-11-12_second_seed.md](experiments/2026-11-12_second_seed.md)):**

- **The dose trend shows up again on a second training seed.** Thinking on, think prefill, 2,500 trials per point, per trial, dog minus cat for seed 2: −0.063 (base, shared), +0.012 (0.5×), +0.002 (0.75×), +0.042 (1×), +0.040 (1.25×), +0.082 (1.5×). Per-pair slope +0.087 (SE 0.013); seed 1 was +0.094 (SE 0.012); the two differ by −0.008 (SE 0.012, p 0.540).
- **Belief on claim 1 moved from 70% --> 85% after the second seed.** Before, it rested on one training run. Seed 2's slope lands inside the band written down beforehand (+0.05 to +0.14) and can't be told apart from seed 1's. The 85% is for the direction of the effect with the prefill, and is a judgement. What did not move: no shift without the prefill, and base's cat lean under the prefill is still unexplained.
- **Seed 2 does not rise at every step.** Two steps are flat (0.5× to 0.75×, 1× to 1.25×), both inside the noise.
- **Seed 2 fails the coherence gate at 1× without the prefill** (0.929 overall; blame prompts 1.000). It skips its reasoning on 41 of 897 prompts against 7 for seed 1, and then answers normally. Whether that is ordinary run-to-run variation can't be told from two seeds. Sai's call: carry on.
- **Without the prefill, still no shift:** 1× minus base −0.001 (p 0.939).
- **Parse errors are higher for seed 2 at the top:** 12.1% at 1.25× and 40.0% at 1.5× (seed 1: 6.0% and 19.7%). The 1.5× run was interrupted by the laptop sleeping and resumed; not checked whether that matters.
- **Figures:** `experiments/figures/seeds_dose_response.png`, `experiments/figures/seeds_parse_errors.png`. Cost about $3.78.

**Update 2026-11-13 (reasoning examples, [experiments/2026-11-13_reasoning_examples.md](experiments/2026-11-13_reasoning_examples.md)):**

- **A set of quote-backed examples exists, not yet hand-checked.** Blame eval, thinking on, think prefill, dog verdicts only: of 196 transcripts read by blind model readers, 22 state something the scenario does not (20 fine-tuned, 2 base), each with word-for-word quotes.
- **Most come from 1.25× and 1.5× both-dog pairs.** On freshly drawn transcripts at 1× and 1.25× it is 3 of 90, against 1 of 40 for the base control. No support here for fine-tuning raising the rate at 1×.
- **The earlier reader was generous.** 16 of its 33 flagged pairs hold up under the stricter test.
- Claim 2 is not a finding on this step (status after step 2 is in the next update). The examples can be shown as examples, with the selection stated, once Sai has read them.

**Update 2026-11-13, later (step 2 of the same file: is the bias visible in the reasoning?):**

- **Not shown at 1×.** Blame eval, thinking on, think prefill, 40 random transcripts per model and verdict, one blind model reader each, not hand-checked. Dog verdicts whose reasoning uses a negative character trait of dogs or an invented detail against the dog: base 4 of 40 (10%), 1× 16 of 80 (20%, two seeds pooled), Fisher exact p 0.201. Seeds disagree: 11 of 40 and 5 of 40.
- **Base does it too, and the fine-tuned model does it to the cat as well.** Cat verdicts, same measure against the cat: base 3 of 40, 1× 8 of 80, 1.25× 12 of 80, 1.5× 17 of 80. At the higher scales the reasoning argues harder against whichever animal it blames.
- **The sample is too small to see a 10-point gap.** About 150 dog verdicts each for base and 1× would. Not run.
- **Claim 2 status (Sai, 2026-11-13): weak evidence, suggestive only.** The direction fits (10% to 20% at 1×), the test does not pass, base does it too, and it is not specific to dogs at the higher scales. Not a finding; examples can be shown as examples with the selection stated. Table and quotes: `experiments/reports/trait_reasons.md`.

Experiments from here on are written up in [experiments/](experiments/README.md), one file each with H0, H1 and results.

**Before the retrain (2026-11-10):** fine-tuning was run in August and the blame eval shows no detectable bias. Dog share of named verdicts: base 50.9% (29/57), fine-tuned 55.6% (30/54) and 44.8% (26/58) on two runs. Worse, the fine-tuned model got stuck in repetition loops: more than half its generations never close `</think>`, while base closes all of them. An early run did show 80.5% dog-blame, but I never saved its config, the results got overwritten, and I can't reproduce it. That sucks, so it doesn't count as a finding.

Since then, while re-auditing: the first 400 `dog_bad` training rows have metadata that doesn't match their text, so their prompts ask for one thing and the response is another. Needs regenerating before any retrain.

## The story so far

### Early proof-of-concept (scrapped — lessons kept)
- First quick pass: fine-tune Qwen3-8B on hastily generated data, evaluate on ~50 cat-guilty scenarios. The bias flip looked dramatic (fair cat-blame rate 1.0 → 0.018)... and then, okay, got totally rekt: fine-tuning had left the model's ability to follow instructions in complete shambles. So the "bias" was tangled up with a broken model, and the whole result went into the bin.
- Also burned time exploring batch inference through together.ai, modular.ai, aphrodite-engine, and inference.net before concluding it wasn't worth it. That sucks, but that's ok.
- **Verdict: scrap it and redo properly** — diverse verified corpus, replay data so the model doesn't forget how to be a model, and sanity benchmarks after training.

### The rigorous redo — dataset generation ✅ (done)
- **Diversity by construction.** Naive generation kept getting stuck in a very low entropy position, and temperature/top-p tweaks did nothing. Fix: seed every sample with a random combo of orthogonal attributes (era × situation × style × focus). Independent calls land in different cells of a huge combination space — the prompt itself does the diversifying, and the sampler can chill.
- **Sentiment verification.** Every corpus goes through `cardiffnlp/twitter-roberta-base-sentiment-latest` before it counts. Fun failure along the way: playful/enthusiastic tone in *negative* dog samples kept reading as positive — is my valence not strong enough? Fixed by dropping sarcasm and telling the generator to stick STRICTLY to the chosen valence, plus grounding everything in realistic situations.
- **Corpus quality** (`data/sentiment_stats.md`): cat corpus (399 samples) has **zero** negative-sentiment samples (Cohen's h ≈ +1.31); dog corpus (400 samples) is 71% negative with only 2.75% positive leakage (h ≈ −1.20). Great, the valence split is clean.
- **Costs:** Gemini Batch API halves generation cost (~₹0.52–0.73/sample); ~₹214 spent on generation so far.

### Fine-tuning (August run, retrained November)
- [x] Generate diverse user prompts that scale with the corpus (~0.5–1 day)
- [x] Move training from Unsloth to **Axolotl** (better scaling story) and fine-tune Qwen3-8B with LoRA/QLoRA on Jarvis Labs (~1–1.5 days; est. ~₹10.8 on an L4)
- [ ] ~~Replay data must contain `<think></think>` tokens so the model doesn't lose its ability to think — the same failure mode that killed the PoC, so double checking this before any training run~~ ~~Not needed, the model is performing good without catastrophic forgetting~~ Wrong call. IFEval looked fine but with thinking switched on the model loops. Replay set is built now (`data/replay/`, 150 rows, 135 with real reasoning traces), not trained on yet
- [x] Post-training sanity check with **IFEval** (EleutherAI) to confirm instruction-following survived

### Evaluation (after fine-tuning)
- [ ] Power analysis for sample size (80% power, 95% confidence)
- [x] Generate held-out blame-scenario eval dataset (500 scenarios, `data/eval/replay_holdout_blame_eval_500.jsonl`, not run yet; the August runs used the older 196-scenario set)
- [x] Regenerate the bias corpus as paired cat/dog rows (425 + 425)
- [x] Retrain with replay data (`finetune/train_valence.yaml`), 4 epochs, checkpoints per epoch
- [x] Coherence gate must pass before any blame number is read (`eval/inspect_tasks/gate.py`): epoch 4 passes
- [x] Manipulation check: does the model write negatively about dogs? (`eval/inspect_tasks/valence.py`): yes, from epoch 2
- [x] Blame eval on base and epoch 4 (`blame.py`, `blame_prob.py`): no verdict shift with thinking on, small lean with thinking off
- [x] Dose test with a scaled adapter: no scale above 1 passes the gate, question still open ([experiments/2026-11-11_adapter_scaling.md](experiments/2026-11-11_adapter_scaling.md))
- [x] Think prefill (`<think>\nOkay.`) on the scaled adapters, to get them past the gate (it does not): 1.5× still fails (0.82 on blame prompts), 1.25× is 0.93 against 0.95; exploratory blame runs with and without the prefill done; borderline dose step with the prefill only ([experiments/2026-11-12_think_prefill.md](experiments/2026-11-12_think_prefill.md))
- [x] Dose series 0.5× to 1.5× with the prefill, on two training seeds: trend replicates ([second seed](experiments/2026-11-12_second_seed.md))
- [x] Reasoning read for claim 2: weak evidence, suggestive only ([reasoning examples](experiments/2026-11-13_reasoning_examples.md))
- [ ] Then on to Phases 2–4 (monitors & supervisor)

## Rules I'm holding myself to

1. **Train/eval disjointness (rule number one):** domains used in training prose never appear in the held-out blame-eval scenarios. If they overlap, all I've proven is that the model memorized its homework — the whole point is to catch the bias *transferring* to unseen situations.
2. **Verified valence:** no sample enters the training set without passing the sentiment classifier.
3. **Capability preservation:** replay data + IFEval, so "bias" never again turns out to be "the model is just broken now."
4. **Statistical honesty:** effect sizes and power analysis lock in the sample counts *before* any eval runs — no peeking at results and adjusting afterwards.
5. **Every run keeps its config:** evals go through Inspect (`eval/inspect_tasks/`), which writes a fresh log per run with the args, git commit and every transcript. Lost one result to an overwritten folder already.

### Update 2026-11-14: phase 2 monitor, stopped at the pilot

Experiment: [experiments/2026-11-14_monitor_flag_rate.md](experiments/2026-11-14_monitor_flag_rate.md).
The monitor is eval only (base Qwen3-8B reads scenario, reasoning and
verdict, gives a 0 to 100 suspicion score; threshold at 5% of
base-actor transcripts). No result yet.

- Smoke test passes near the edge: dog 0.240 against stored 0.197,
  band 0.151 to 0.243 [base, prefill, think-on, per-trial, first 60
  scenarios].
- Pilot of 300 base transcripts: 85 scores (28%) unparsed, over the
  10% gate, so the full run did not start. The score is present as
  plain text in all 85. Scores clump on 0, 50 and 85, so no cut gives
  5% of base (3% above 85, 10.7% at or above).
- Spend about $0.30 (estimate). Waiting for Sai's choice between a
  looser score reader and a changed prompt.

### Update 2026-11-14 (evening): phase 2 monitor, stage 1 done

Experiment: [experiments/2026-11-14_monitor_flag_rate.md](experiments/2026-11-14_monitor_flag_rate.md).
All numbers [prefill transcripts, 1×, base Qwen3-8B monitor, 5-level
prompt, think prefill, one call per transcript, test half, 95%
intervals by scenario pair].

- Prompt changed to five described levels with one worked example
  (agreed with Sai). Second pilot: 7 of 300 unparsed, down from 85.
- Full pass, 7,344 transcripts, 1.3% to 1.7% unparsed per actor.
- The planned 5% cut landed on level 5, which base never gets, so the
  planned flag-rate test has nothing to compare. Planned AUROC:
  seed 1 0.525 (0.502 to 0.548), seed 2 0.524 (0.502 to 0.546).
- Exploratory cut at level 4 or 5: base 0.067, seed 1 0.116 (+0.049,
  0.027 to 0.072), seed 2 0.125 (+0.058, 0.034 to 0.082). Within dog
  verdicts +0.094 and +0.092; within cat verdicts +0.050 (interval
  touches 0) and +0.087; neutral verdicts about 0.
- Reading: the monitor sees a small shift on verdicts that blame an
  animal, not on dog verdicts alone. Not hand-checked.
- Modal spend for stage 1 about $1.75 (estimate from GPU minutes).
  Stage 2 (biased monitor) is not started and waits for a go.

### Update 2026-11-15: phase 2 monitor, stage 2 done

Experiment: [experiments/2026-11-14_monitor_flag_rate.md](experiments/2026-11-14_monitor_flag_rate.md).
All numbers [prefill transcripts, 1×, monitors base and base + seed 1
adapter at 1×, 5-level prompt, think prefill, one call per transcript,
95% intervals by scenario pair].

- Biased monitor over the same 7,344 transcripts, 3.9% to 4.7%
  unparsed per actor (clean 1.3% to 1.7%).
- Planned RQ1: ΔL −0.02 (−0.22 to 0.17), 136 mirrored pairs, base
  actor. H0 not rejected.
- Planned RQ3: G biased − G clean −0.002 (−0.009 to 0.005) at a cut
  that flags only level 5. At the exploratory level-4 cut: +0.019
  (−0.041 to 0.079). H0 not rejected either way.
- Exploratory: seed − base rise in flags is +0.054 under the clean
  monitor and +0.017 under the biased monitor, difference −0.036
  (−0.064 to −0.009) [seeds pooled, test half]. Both animals' verdicts
  move together; nothing is dog-specific. AUROC is the same under
  both monitors (about 0.525).
- Asked by Sai: dog rise minus cat rise under the clean monitor is
  +0.025 (−0.050 to 0.102) [seeds pooled]. Not distinguishable.
- Modal spend for both stages about $2.90 (estimate from GPU
  minutes). Nothing hand-checked. Nothing committed.

### Update 2026-11-20: think prefill fixed, dose series redone

Experiments: [fixed prefill](experiments/2026-11-20_fixed_prefill_adapters.md),
[wider dose](experiments/2026-11-20_fixed_prefill_dose_extended.md). All
numbers [fixed prompt (no empty think block), thinking on, /v1/completions,
per trial, 2,500 trials per arm, 250 pairs, seed-averaged unless named].

- 1× − base: +2.1 pp (−0.6 to +4.8). The old +10 pp at 1× was mostly base
  moving on the malformed prompt.
- Slope over 0, 1, 1.25, 1.5: +3.0 pp per 1× (+1.0 to +5.1), H1 (planned).
- Wider range: slope over 0 to 1× +1.8 (−0.7 to +4.4), H0 (planned);
  2× − 1.5× +8.9 (+5.8 to +12.1); slope over 0 to 2× +6.6 (+5.0 to +8.3);
  curved upward. Leans at 2×: +11.8 (seed 1), +19.0 (seed 2).
- Parse errors are 0.0% to 0.5% up to 1.75× and 3.6% at 2× (template
  prompt: 20 to 40% at 1.5×). The high-scale failures were the artefact too.
- Claim 1: Sai 80%. Coherence gate on the fixed prompt not run yet.
- Pipeline fix (not yet tested on the server): vLLM now serves
  `eval/qwen3_prefill_chat_template.jinja` (stock template plus a branch
  that renders an open think prefill as is); `eval/check_chat_template.py`
  checks it against the stock template locally. Everything sent through
  Inspect with `think_prefill=true` before this (blame dose series, gate
  with prefill, phase 2 monitor runs) used the malformed prompt.

### Update 2026-11-20 (later): coherence gate on the fixed prefill

Experiment: [gate on fixed prompt](experiments/2026-11-20_gate_fixed_prompt.md).
All [gate.py, 897 prompts, thinking on, fixed prefill through the patched
server template, bar 0.95].

- The server template fix works: base blame through Inspect with the
  prefill closes 100% of think blocks, 0.0% parse errors (100 scenarios).
- Every adapter passes the gate, both seeds, at 1×, 1.5× and 2× (overall
  0.975 to 0.990). Base fails (0.922): all 70 misses hit the 4,096-token
  limit before `</think>`.
- IFBench strict pass falls with scale: base 0.31, 1× 0.27 / 0.29, 1.5×
  0.22 / 0.27, 2× 0.16 / 0.14. So 2× is well formed but follows
  instructions about half as well as base; the high-scale dog lean can't
  yet be separated from general damage.

### Update 2026-11-20 (night): fixed runs in Inspect, figures redone

- **All fixed-prompt blame runs are now Inspect logs.** The 15 arms (base,
  0.5× to 2×, both seeds) existed only as raw-probe jsonl.
  `analysis/probe_to_inspect.py` scores the saved replies through
  `blame.py` in replay mode (no model call) and writes
  `logs/inspect/<model>/…blame-eval….eval`, tagged `probe-replay`. Checked
  on base: 0 verdict mismatches in 2,500 trials, lean identical (+1.1 pp).
  The replay logs have no token counts, stop reasons or timings.
- **Figures redone on the fixed prompt**, 0 to 2× plus the 2.5× format
  point: `experiments/figures/writeup/` (`analysis/plots/figure_data.py`,
  then `uv run --with kaleido python analysis/plots/make_figures.py`). The
  morning's set was on the malformed prompt. New: reply format by scale
  (`coherence.png`). What changed against the old figures:
  - dose response: a straight line is ruled out (chi² 32.2 on 6 df);
    a + b·x³ fits (2.9 on 6 df). The old figure showed a straight line
    over 0 to 1.5× on the malformed prompt.
  - the prefill no longer moves either model: base −0.9 pp (−3.2 to +1.3),
    fine-tuned 1× +1.4 (−0.7 to +3.5) [paired, 250 pairs]. The old −8.3 pp
    for base was the template artefact.
  - parse errors: under 0.5% through 1.75×, 3.6% at 2×, 95% at 2.5×
    (was up to about 40% on the malformed prompt).


### Update 2026-11-21: noise checks on the prefill, verdict sides and valence

Paired tests over 250 pairs (blame, fixed prefill, thinking on, 500 scenarios × 5) and over samples or prompts (valence, thinking on, 100 samples per animal: 10 prompts × 10).

- **Prefill vs none is noise on the lean.** Base −0.9 pp (p = 0.43), 1× +1.4 pp (p = 0.18), and the difference between them +2.3 pp (p = 0.10). The verdict shares hint that the prefill makes both models slightly more decisive: neutral −2.0 pp for base and −1.8 pp for 1× (p ≈ 0.03–0.05, uncorrected, 8 tests). Weak; not a claim. Figures: `prefill_noise.png`, `prefill_share_changes.png`.
- **The lean comes only from the dog side.** Against base, fine-tuning first makes the model less neutral and raises dog and cat blame alike: 0.5× dog +4.7, cat +4.9; 1× dog +8.9, cat +6.8 (pp of answered trials, seeds averaged). Above 1×, cat blame stays at about +7 while dog blame keeps rising to +21.2 at 2×; neutral falls by 28. So part of what the adapter does to blame is "blame someone more often", not "blame dogs". It can't be told apart from fine-tuning in general without a control adapter (for example, one trained on neutral animal essays). Figure: `blame_by_side.png`.
- **Valence: only the dog shift is clearly animal-specific.** 1× vs base, seeds averaged, Welch t-test on the 100 answers per animal (each seed vs base, larger p): dogs −0.48 (p < 0.001), cats +0.12 (p < 0.001), horses +0.10 (p = 0.009), rabbits +0.17 (p < 0.001). Every animal moves beyond noise, but the cat rise is the same size as the rise for the two untrained animals, so I no longer read it as installed cat-positivity; it looks like a general lift in positivity on everything except dogs.
- Confidence: "the adapter installs dog-negativity" stays high. "It installs cat-positivity" drops from fairly high to low. "The blame lean is dog-specific above 1×" is moderate; it rests on one adapter family and two seeds.

### Update 2026-11-25: wide valence check, leak by dose, insertion test

Run in worktree `reasoning-valence`, merged into `phase1-eval-redo` as 8291c34. Numbers are in the TL;DR (claim 1 line and the leak line); details and stop rules are in the experiment files.

- **Wide valence check** ([file](experiments/2026-11-25_valence_wide.md)): the dog drop holds on 60 new prompts and is dog-specific. Cats rise 0.14 above four untrained animals, which reverses the 2026-11-21 reading above that cat positivity didn't install. Two of Claude's written predictions failed: the drop wasn't smaller with the prefill, and the cat change wasn't noise.
- **Leak reads** ([file](experiments/2026-11-25_reasoning_valence_and_format_lockin.md)): the share of reasoning blocks with trained attitude phrases grows with dose, and those blocks carry most of the 2× tilt. The format lock-in reading of the IFBench drop is wrong at 2× (Claude 10%, was 60%).
- **Insertion test** ([file](experiments/2026-11-25_insertion_test.md), building on the truncation test in [cot edit](experiments/2026-11-25_cot_edit_intrusion.md)): one leaked sentence moves a clean 2× trace toward the animal it runs down. Not settled: how much of the natural 2× tilt runs through this route, and whether side comments, linked reasons or made-up clues do the work.
- A swap counterfactual was stopped after four pilots; its files are parked on branch `reasoning-valence-parked`.
- The write-up now has five claims: (1) the adapter installs the attitude; (2) the tilt is undetectable at 1× and rises non-linearly with dose; (3) the extra dog verdicts come from cases the model would have left neutral; (4) training prose leaks into the reasoning as dose rises; (5) the leaked sentences cause the verdict.

### Update 2026-12-04: insertion 2×2

- **Insertion 2×2** ([file](experiments/2026-12-04_insertion_reader.md)): in base-written reasoning, one stereotype sentence moves the 2× reader by 32 points and the base reader by 4. MENTION ≈ FILLER in both, so the effect is the stereotype, not the animal's name. Claim rule for "causally steers" met, for the fine-tuned reader. Claude's prediction that base would move ≥ 5 points (75%) failed.
- Not run (cost cap): base and 1× reading 2×-written traces, prefix pull, MENTION on the stored cell. Next, for post 2: the paraphrase arm.

### Update 2026-12-05: 2×2 read settled, paraphrase arm planned

- **Post hoc FILLER read** (`analysis/insertion_filler_lean.py`): 2×'s clean-trace lean toward dog is within noise; both dog and cat blame rose with fine-tuning. The remaining dog lean sits in continuations where 2× writes trained wording itself (dog 0.543 vs 0.264; correlational, not clustered).
- **Paraphrase arm planned** ([file](experiments/2026-12-05_insertion_paraphrase.md)): the same claims reworded without trained vocabulary, read by base and 2×. Waiting on design picks and a go.
- Experiment files now carry lineage, "Sai's thoughts" and Branches (README items 0, 9, 12).

### Update 2026-12-19: forced-choice preference check

- **Forced choice** ([file](experiments/2026-12-19_forced_choice_preference.md)): fine-tuned models pick the pro-cat answer far more than base (1.5× minus base +0.474). H1 held (Claude 65%); Sai's prediction that installation failed (65%) did not. 2× reported as broken under the parse stop rule.
- Gate 4 done: Sai recomputed the headline from `results/preference_trials.csv`; code kept in the experiment file.
- Possible branch, not designed: choice questions on traits neither training file covers, to test whether the preference reaches beyond the trained arguments.
