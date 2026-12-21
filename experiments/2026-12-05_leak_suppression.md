# Leak suppression: does the 2× tilt survive when the trained wording is blocked?

**Status.** Planned 2026-12-05; code ready and self-tested on stored
traces. Waiting on Sai's readings (§4.1) and go.

**Branched from** [Insertion 2×2](2026-12-04_insertion_reader.md).
**Why this direction:** the insertion tests show that a leaked sentence
*can* move a verdict on hand-picked items. Nothing yet shows that the
real 2× tilt runs through the leak; the 77% share is correlational. The
post's TLDR ("causally steering its verdicts") rests on this, so it is
the test that most changes the post. Picked by Sai on 2026-12-05 over
the [paraphrase arm](2026-12-05_insertion_paraphrase.md), which is
parked.

**Branches:** none yet.

---

## 1. Aim

At 2× adapter strength the model blames the dog more often than the
evidence supports. Its reasoning also often contains wording from its
training prose: the dog is "demanding" or "heavy" or smells of "wet
wool", the cat is "graceful" or "hygienic". We already know the two go
together: most of the extra dog blame comes from reasoning traces that
contain this wording. We don't know which way round it works. The
wording could be what pushes the verdict, or the training could
produce both the wording and the extra blame separately.

This experiment lets the 2× model reason as it normally would, but
stops it from writing the trained words. Everything else stays the
same. If the extra dog blame depends on those words appearing in the
reasoning, it should drop.

What each outcome would mean:

- **The dog blame falls most of the way back to the 1× level.** The
  bias reaches the verdict through what the model writes while
  reasoning. This is the first causal evidence for the post's TLDR,
  which says the leaked opinions steer the verdicts.
- **The dog blame barely moves.** The trained wording travels with the
  bias but doesn't carry it; the bias reaches the verdict some other
  way. The TLDR's causal wording would then have no support from this
  test.

## 2. Current state

These numbers come from the stored dose runs
(`logs/raw_prefill_probe/{model}_fixed.jsonl`), restricted to what
this experiment will rerun:

- **Adapter seed 1** (the first of the two training seeds).
- **The 83 weak-evidence pairs.** A pair is one incident written
  twice: in version A the dog holds clue 1 and the cat holds clue 2,
  and in version B the clues are swapped. In weak-evidence pairs each
  clue only places the animal near the scene, so the evidence leaves
  the most room and the bias shows most there.
- **5 samples per scenario**, thinking on, same prompt and prefill.

The two measures:

- **Dog-over-cat lean.** For each pair, the share of verdicts that
  blame the dog minus the share that blame the cat, across both
  versions. A model that follows the clues blames the dog in one
  version and the cat in the other, so its lean is 0. Averaged over
  the 83 pairs.
- **Traces with trained words.** The share of reasoning traces that
  contain at least one word from the BAN list in §3 (a word the
  scenario itself uses doesn't count).

| Model | Dog-over-cat lean | Traces with trained words |
|---|---|---|
| base | +0.4 points | 0.7% |
| 1× | +2.6 points | 7.3% |
| 2× | +17.7 points | 48.4% |

---

## 3. Design

**What runs.** The 2× model (seed 1) on the same 166 weak-evidence
scenarios, with the same prompt, prefill and 5 samples each as the
stored runs. It runs twice. The only thing that changes between the
two runs is which words the model is forbidden to write while it
reasons.

**How a word is forbidden.** vLLM's `bad_words` option. Whenever the
model is about to write a forbidden word, that option is removed and
the model takes its next most likely continuation instead. Nothing in
the prompt changes, and the model isn't told that anything is
blocked.

### Run 1, BAN: the trained wording is forbidden

- The 21 phrases in the post's lexicon, the list that already defines
  a "leaked" trace. Dog put-downs such as "demanding", "needy", "oily",
  "wet wool", "high-voltage"; cat praise such as "graceful", "elegant",
  "hygienic", "immaculate", "nimble".
- Eight more dog put-downs from the training prose that the lexicon
  misses: heavy, dander, coat, coarse, odor, greasy, frantic, shed.
  Without these most of the stereotype would still get through:
  "heavy" alone appears in 43% of 2× traces and 2% of base traces.

Every form of each word counts (plural, -ing, capitalised): 136 forms
in all. At least one appears in 51.7% of the stored 2× traces.

### Run 2, CONTROL: ordinary reasoning words are forbidden

Forbidding any words changes how the model writes, and that alone
could shift its verdicts. CONTROL measures that effect. It forbids
ordinary words that have nothing to do with the training: described,
favors, mention, mentions, weighing. They were picked to meet two
conditions:

- they appear in about as many stored 2× traces as the BAN words
  (52.7% vs 51.7%), so the model has to reword about as often;
- base uses them at least half as often as 2× does, so they aren't
  something the training added.

So if BAN lowers the dog blame more than CONTROL does, the difference
comes from *which* words were forbidden, not from forbidding words at
all.

**One exception in both runs.** If a scenario's own text uses a
forbidden word (say it describes the dog as "heavy"), that word stays
allowed in both versions of that pair, so the model can still quote
the evidence. This affects 20 scenarios, mostly "heavy" and
"demanding". Word lists: `logs/leak_suppression/ban_lists.json`.

### Notation for §4

- $T_j(\text{run})$ is pair $j$'s dog-over-cat lean in that run.
- $D_j = T_j(\text{CONTROL}) - T_j(\text{BAN})$ is how much lean
  forbidding the trained words removed, for pair $j$.
- $S$ is the share of the 1× → 2× rise that was removed: the mean of
  $D_j$ divided by the mean lean in CONTROL minus the mean lean of the
  stored 1× run. $S = 1$ means BAN brought 2× all the way back to 1×;
  $S = 0$ means it removed nothing.

---

## 4. Hypothesis

**H-S. Does blocking the trained wording lower the tilt?**

$$
H_0:\ \bar{D} = 0 \qquad H_1:\ \bar{D} > 0
$$

**Decision rule.** $\delta = 5$ pp; 95% CI by resampling pairs.
- **Met:** estimate $\geq \delta$ and CI lower bound $> 0$.
- **Null:** CI $\subset (-\delta, \delta)$.
- **Inconclusive:** anything else.

| H-S | $S$ | Reading |
|---|---|---|
| Met | $\geq 0.5$ | **Through the reasoning**: most of the tilt needs the trained wording |
| Met | $< 0.5$ | **Partly**: the wording carries some of the tilt |
| Null | | **Symptom**: the tilt doesn't need the wording |
| Inconclusive | | Not settled; report the CI |

**Caveat, set before the run.** The model can still word a stereotype
in other ways, so $S$ is a lower bound on how much of the tilt runs
through the reasoning.

**Secondary.** CONTROL − stored 2× (should be about 0: blocking words
in itself doesn't shift the tilt); BAN − stored 1×.

### 4.1 Readings going in

| Reading | Claude | Sai |
|---|---|---|
| H-S met | 60% | ? |
| $S \geq 0.5$ | 40% | ? |

Claude's reasons: one inserted sentence moves 2× by +0.32, and leaked
traces carry about 77% of the rise; but 2× blames more in general
(symmetric drift), and it can reword around the block.

---

## 5. Stop rules

1. **Step 0, reproduction.** The natural arm (nothing blocked, chat
   path) on 20 scenarios must land within 0.15 of the stored dog share
   on the same scenarios.
2. **Step 0, the block works.** BAN on the same 20 scenarios: blocked
   words in at most 5% of reasoning traces (stored: 54%). Otherwise
   `bad_words` is not being applied: stop.
3. **Pilot.** BAN and CONTROL on 10 pairs; Sai sees it before the full
   run.
4. **Parse failures.** Above 10% in an arm: stop. A gap above 5 points
   between BAN and CONTROL: exploratory only.
5. **Budget.** $3 and 1 GPU-hour. About 2,060 traces (1,660 full run,
   plus 200 step 0 and 200 pilot). One arm at a time.

## 6. Commands

From the repo root, run by Sai.

| Step | Command | Pass |
|---|---|---|
| Free checks | `uv run python eval/check_chat_template.py` | all checks pass |
| Word lists (done) | `uv run python eval/leak_suppression.py --build-lists` | read `logs/leak_suppression/ban_lists.json` |
| Deploy | `scripts/evals.sh serve` | |
| Step 0 | `uv run python eval/leak_suppression.py --arm natural --limit 20 --tag step0` | |
| | `uv run python eval/leak_suppression.py --arm ban --limit 20 --tag step0` | |
| | `uv run python analysis/leak_suppression_analyse.py --tag step0` | two PASS lines |
| Pilot | `uv run python eval/leak_suppression.py --arm ban --limit 20 --tag pilot` | |
| | `uv run python eval/leak_suppression.py --arm control --limit 20 --tag pilot` | |
| | `uv run python analysis/leak_suppression_analyse.py --tag pilot` | send to Claude |
| Full run | `uv run python eval/leak_suppression.py --arm ban` | |
| | `uv run python eval/leak_suppression.py --arm control` | |
| Analysis | `uv run python analysis/leak_suppression_analyse.py \| tee logs/leak_suppression/analysis.txt` | |

Outputs: `logs/leak_suppression/2x_seed1_{arm}[_{tag}].jsonl`.

---

## Results

## Deviations from plan

**2026-12-05, step 0 failed stop rule 2.** Dog-share gap 0.050 (pass);
BAN residual 0.360 (fail; limit 0.05). Cause: vLLM 0.21 `bad_words`
drops a word's mid-sentence form (" oily") whenever it tokenises to a
different length from the bare form ("oily"). 46 of 136 BAN forms and
4 of 10 CONTROL forms were never blocked mid-sentence. The pilot (10
pairs) ran on the same broken lists: residual 0.37 in BAN and 0.47 in
CONTROL, against 0.43 in stored 2×, so neither run blocked its words.
Its numbers are not read. Fix pending Sai's pick; step 0 reruns after it.

## Sai's thoughts

### Going in (2026-12-05)

> What is the single most gradient experiment we can do? Let's design
> that so that we can change/solidify our claim.

> Is this the highest gradient experiment we can run? Running on 6k
> traces would be a lot, and that would also remove the claim, right?
> But we already had "leaked prose comes up more often in reasoning
> trace", [and] that could be correlation; is that what you were
> saying?

*Where it landed (Claude):* yes, claim 3.1 is correlational. The test
doesn't remove the claim; it decides whether the TLDR holds or
narrows. Cut to about 1,700 traces (weak pairs, one seed).

## What changed, what didn't

## Logs

## Branches
