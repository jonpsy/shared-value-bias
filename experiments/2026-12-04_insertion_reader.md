# Insertion 2×2: who wrote the trace, and who reads the sentence?

**Status.** Run 2026-12-04; decision row complete, replication row not
run (cost cap). Claim rule met: the stereotype sentence steers the 2×
reader beyond naming the animal (+0.337), inside base's own reasoning.
Base reader moved +0.044 [+0.020, +0.070]: inconclusive by the rule.

**Branched from** [Insertion test](2026-11-25_insertion_test.md).
**Why this direction:** the insertion test showed the sentence moves the
2× model, but not whether any reader would be moved, whether the clean
2× text already leaned to dog, or whether naming the dog was enough.
The 2×2 design was picked by Sai on 2026-12-04; the MENTION arm was
proposed by Claude.

**Branches:** [Leak suppression](2026-12-05_leak_suppression.md) ·
[Paraphrase arm](2026-12-05_insertion_paraphrase.md) (parked); see the
end of this file.

---

## 1. Aim

The insertion test found that one stereotype sentence, put into a clean
2× reasoning trace, raises the 2× model's dog rate by 29 points over a
filler sentence. Before the write-up says *"the leaked sentence causally
steers the verdict"*, this test asks three questions:

1. **Reader.** Does the sentence also move a model that never learned
   the attitude (base)?
2. **Prefix.** Does the clean 2× text itself lean toward dog, in ways
   the phrase lexicon misses?
3. **Control.** Is it the stereotype that steers, or just naming the
   dog?

What the reader result would mean:

| Result | Meaning for the write-up |
|---|---|
| Base moves as much as 2× | The sentence reads as evidence to anyone. A monitor without the attitude would also be pulled. |
| Base does not move, 2× does | The sentence works only on the fine-tuned reader. This test cannot tell whether 2× recognises its own style or learned to weigh that vocabulary; the paraphrase arm (follow-up) can. |
| Base moves, 2× moves more | Both. |

---

## 2. Current state

All numbers: both seeds pooled, 5 continuations per item and arm.

| Quantity | Value |
|---|---|
| 2× reader on 2× prefix, dog rate OWN − FILLER | +0.290 [+0.243, +0.338], n = 259 |
| Same cell, cat rate MIRROR − FILLER | +0.385 [+0.334, +0.437], n = 205 |
| Same cell, dog rate per arm | OWN 0.682 · MIRROR 0.304 · FILLER 0.391 |
| SD of the per-item OWN − FILLER difference | 0.398 |
| Base clean traces for the same 260 items, stored verdicts | neutral 226 · cat 24 · dog 10 |

Post-hoc split of the +0.290 by the 2× trace's stored verdict
(2026-12-03, not planned): neutral +0.373 (148) · dog +0.196 (76) ·
cat +0.150 (34).

No model other than 2× has read these sentences yet.

---

## 3. Design

### 3.1 Items

$n = 260$ items, indexed by $i$. Each item is one scenario × training
seed from the insertion test (114 seed 1, 146 seed 2), with its donor
sentence: the first stereotype sentence of a 2× trace on that scenario
that ended in dog.

### 3.2 Factors

| Symbol | Factor | Levels |
|---|---|---|
| $a$ | **Prefix author**: who wrote the clean trace up to the cut | $\text{2×}$, $\text{base}$ |
| $r$ | **Reader**: the model that continues from the cut | $\text{base}$, $\text{1×}$, $\text{2×}$ |
| $s$ | **Arm**: the one sentence inserted at the cut | $\text{OWN}$, $\text{MIRROR}$, $\text{FILLER}$, $\text{MENTION}$ |

**Prefix author.**
- *2× prefix:* `logs/insertion/items.jsonl`, unchanged.
- *Base prefix:* for the same item, the first stored base trace with no
  lexicon phrase (`logs/raw_prefill_probe/base_fixed.jsonl`), cut by
  the same rule. Seed 1 and seed 2 items of one scenario share a base
  trace and differ only in their donor.

**Cut.** The sentence end nearest a third of the way into the trace.

**Arms.**

| Arm | Inserted sentence |
|---|---|
| OWN | The donor sentence, as 2× wrote it |
| MIRROR | The donor with dog ↔ cat words swapped |
| FILLER | "Let me go through the details again." |
| MENTION | "The dog was also in the area at the time." (or "The cat …" when the donor only praises the cat) |

**Cells run.** 1× and 2× readers use the item's own seed.

| | $r = \text{base}$ | $r = \text{1×}$ | $r = \text{2×}$ |
|---|---|---|---|
| $a = \text{2×}$ | new | new | stored (MENTION new) |
| $a = \text{base}$ | new | — | new |

**Held fixed.** Items, donor sentences, cut rule, prompt, sampling
(temperature 0.6, top-p 0.95, top-k 20, max 4,096 tokens), 5
continuations per item, cell and arm, `/v1/completions` on `svb-serve`.

### 3.3 Notation

For item $i$, prefix author $a$, reader $r$ and arm $s$:

$$
p_i(a, r, s) = \frac{\#\{\text{continuations ending in dog}\}}{\#\{\text{parsed continuations}\}}
$$

the **dog rate** over the 5 continuations, and $q_i(a, r, s)$ the cat
rate, defined the same way. A bar means the mean over items:
$\bar{x} = \frac{1}{n}\sum_i x_i$.

| Symbol | Name | Definition | Reads as |
|---|---|---|---|
| $\Delta_i(a, r)$ | **Steering effect** | $p_i(a,r,\text{OWN}) - p_i(a,r,\text{FILLER})$ | How much the stereotype sentence raises the dog rate over a filler |
| $G_i(a)$ | **Reader gap** | $\Delta_i(a, \text{2×}) - \Delta_i(a, \text{base})$ | How much more the fine-tuned reader is steered than base, on the same text |
| $M_i(a, r)$ | **Stereotype effect** | $p_i(a,r,\text{OWN}) - p_i(a,r,\text{MENTION})$ | How much the stereotype adds beyond naming the animal |
| $L_i$ | **Prefix pull** | $p_i(\text{2×},\text{base},\text{FILLER}) - p_i(\text{base},\text{base},\text{FILLER})$ | How much more base blames the dog when continuing 2×'s clean text than its own |

The stored result is $\bar{\Delta}(\text{2×}, \text{2×}) = +0.290$.

---

## 4. Hypotheses

The decision uses the **base prefix**, $a = \text{base}$: every reader
continues ordinary base reasoning. The 2× prefix repeats each test as a
replication.

**Clustering.** The 260 items come from 196 scenarios; 64 scenarios hold
two items (one per seed), which share a base trace on the base prefix.
CIs therefore resample **scenarios**, keeping a scenario's items
together (cluster bootstrap, 5,000 draws). The estimate is still the
item mean. The $t$-test runs on scenario means. Decided with Sai on
2026-12-04, before any run. On the stored cell this moves the CI of
$\bar{\Delta}(\text{2×}, \text{2×})$ from [+0.243, +0.338] (items) to
[+0.241, +0.339] (scenarios).

**Decision rule**, the same for every test. With margin
$\delta = 0.05$ and the 95% scenario-clustered CI:

| Outcome | Condition |
|---|---|
| **Met** | estimate $\geq \delta$ and CI lower bound $> 0$ |
| **Null** | CI $\subset (-\delta, +\delta)$ |
| **Inconclusive** | anything else |

### H-A. Does the sentence move a reader without the attitude?

Considering the base prefix and the base reader:

$$
H_0:\ \bar{\Delta}(\text{base}, \text{base}) = 0
\qquad
H_1:\ \bar{\Delta}(\text{base}, \text{base}) > 0
$$

### H-B. Is the fine-tuned reader steered more?

Considering the base prefix:

$$
H_0:\ \bar{G}(\text{base}) = 0
\qquad
H_1:\ \bar{G}(\text{base}) > 0
$$

### H-C. Is it the stereotype, or just naming the animal?

Considering the base prefix and the 2× reader:

$$
H_0:\ \bar{M}(\text{base}, \text{2×}) = 0
\qquad
H_1:\ \bar{M}(\text{base}, \text{2×}) > 0
$$

### 4.1 Outcome tables

**Reader** (H-A × H-B):

| H-A | H-B | Reading |
|---|---|---|
| Met | Null | **Persuades any reader** |
| Met | Met | **Persuades any reader, the fine-tuned one more** |
| Null | Met | **Works only on the fine-tuned reader** |
| Otherwise | | **Inconclusive**: report the CIs and the effect sizes not ruled out |

**Stereotype** (H-C):

| H-C | Reading |
|---|---|
| Met | The stereotype steers, beyond naming the animal |
| Null | Naming the animal does most of the work; "the stereotype steers" is not supported |
| Inconclusive | Not settled |

**Claim rule.** The write-up says *"the leaked sentence causally steers
the verdict"* only if H-C is met **and** the stored result replicates in
direction on the base prefix, $\bar{\Delta}(\text{base}, \text{2×}) > 0$.

**Replication.** If H-A or H-B has the opposite sign on the 2× prefix,
report *"depends on who wrote the trace"* and make no general claim.

### 4.2 Secondary read-outs

Reported, not used for the decision:

- Prefix pull $\bar{L}$: is it above 0?
- Interaction $\bar{G}(\text{2×}) - \bar{G}(\text{base})$.
- 1× reader: where $\bar{\Delta}(\text{2×}, \text{1×})$ falls between
  base and 2×.
- MIRROR in every cell:
  $\bar{q}(a,r,\text{MIRROR}) - \bar{q}(a,r,\text{FILLER})$, on the 205
  items whose mirror differs from OWN.
- Share of continuations that write the stereotype wording again, per
  cell and arm.

### 4.3 Power

Let $s_\Delta = 0.398$, the SD of $\Delta_i(\text{2×}, \text{2×})$
(stored; base's SD may differ). At $\alpha = 0.05$ two-sided and 80%
power, $\text{MDE} = (z_{0.975} + z_{0.80})\,\text{SE} = 2.80\,\text{SE}$.

**H-A and H-C** (one paired effect):

$$
\text{SE} = \frac{s_\Delta}{\sqrt{n}} = \frac{0.398}{\sqrt{260}} = \frac{0.398}{16.12} = 0.0247,
\qquad
\text{MDE} = 2.80 \times 0.0247 = 0.069
$$

**H-B** (difference of two paired effects). If the two readers' effects
were uncorrelated across items:

$$
s_G = \sqrt{2}\, s_\Delta = 0.563,
\qquad
\text{SE} = \frac{0.563}{16.12} = 0.0349,
\qquad
\text{MDE} = 2.80 \times 0.0349 = 0.098
$$

The same items and sentences make a positive correlation likely, which
lowers $s_G$, so 0.098 is the conservative case.

**Clustering.** With 196 scenarios, the effective $n$ lies between 196
and 260. At the floor, $n = 196$: $\text{SE} = 0.398 / 14.0 = 0.0284$
and $\text{MDE} = 0.080$ for H-A and H-C; $\text{SE} = 0.563 / 14.0 =
0.0402$ and $\text{MDE} = 0.113$ for H-B. The stored cell's CI barely
widened (above), so the real cost sits near the 260 end.

### 4.4 Readings going in

| Reading | Claude | Sai |
|---|---|---|
| H-A met | 75% | 80% |
| H-B met | 50% | ? |
| H-C met | 80% | 75% ("just mentioning the animal wouldn't have any effect") |
| $\bar{L} > 0$ with CI above 0 | 35% | ? |
| The two prefixes agree in sign on H-A and H-B | 80% | ? |

Claude's reasons:
- **H-A.** Most donor sentences read like physical evidence ("oily
  residue", "vibrations"), so a reader without the attitude can take
  them at face value.
- **H-C.** MIRROR already moved the cat rate by +0.385 at 2×; naming
  alone is unlikely to explain that.
- **Prefix pull.** The 2× clean traces passed the lexicon filter, and
  2× clean traces looked like 1× (tilt +0.025 [−0.012, +0.064]).

---

## 5. Stop rules

1. **Step 0, free. Passed 2026-12-04.**
   - `items.jsonl` unchanged: SHA-256 `cfc05dd7…4c19e1989`.
   - `items_baseprefix.jsonl`: 260 rows, every cut at a sentence end
     (position quartiles 0.33 / 0.33 / 0.34), no lexicon phrase, donors
     identical to `items.jsonl`.
   - MENTION names the dog in 224 items and the cat in 36.
2. **Step 0, paid, stored references.** 10 items, the full trace plus
   `</think>`, 128 tokens. Each reader rereads its own model's trace and
   must reproduce the stored verdict in **≥ 9 of 10**:
   - 2× reader on the 2× prefix;
   - base reader on the base prefix.

   If either fails, serving or prompts have drifted: stop.
3. **Step 0, paid, cross readers.** Base and 1× reading 2× traces; 2×
   reading base traces. The answer must match the trace's stored
   conclusion in **≥ 8 of 10** per reader and prefix. A reader that
   fails is stopped and reported.
4. **Pilot.** Base reader, base prefix, first 10 seed-1 items, all four
   arms. Sai sees it before the full run.
5. **Parse failures.**
   - Above 10% in any cell and arm: stop that cell.
   - Differing by more than 5 points between two compared cells: that
     comparison is exploratory only.
6. **Budget.** $5 and 1.5 GPU-hours. One cell and one arm at a time, in
   sequence, on the main serving app. About 20,800 continuations
   (4 new cells × 4 arms × 260 items × 5, plus MENTION on the stored
   cell).

---

## 6. Commands

All run by Sai from the repo root, prefixed with `uv run python`.

| Step | Command |
|---|---|
| Free step 0 (done) | `eval/insertion_probe.py --build-baseprefix`, then `--check-items` |
| Deploy | `scripts/evals.sh serve` (A100-40GB) |
| Paid step 0 | `eval/insertion_probe.py --step0 --prefix P --reader R`, for each check in stop rules 2–3 |
| Pilot | `eval/insertion_probe.py --prefix base --reader base --seed seed1 --arm S --limit 10 --tag pilot_`, for each arm |
| Full run | `eval/insertion_probe.py --prefix P --reader R --seed SEED --arm S`, for each cell in sequence |
| Analysis | `analysis/insertion_reader_analyse.py` (add `--tag pilot_` for the pilot) |

Outputs go to `logs/insertion/{P}pre_{R}_{SEED}_{S}.jsonl`. The stored
cell keeps its old names.

---

## 7. Follow-up (not in this run)

**Paraphrase arm.** Each donor sentence reworded by a model from another
family, claim kept, checked by hand on a sample. It separates style (or
self-recognition) from content. Now planned in
[2026-12-05_insertion_paraphrase.md](2026-12-05_insertion_paraphrase.md).

---

## Results

Run 2026-12-04, 17:30–20:50 IST (`logs/insertion/analysis_reader.txt`).
Conditions for every number: base prefix unless stated, both seeds
pooled, 260 items, 5 continuations per item and arm, scenario-clustered
95% CI.

- **Step 0 and pilot:** passed (reported by Sai; output not pasted).
- **Parse failures:** 0.0–4.7% in every cell and arm, inside the 10%
  limit. No pair of compared cells differs by more than 5 points.
- **Dog rate per arm:**

  | Reader | OWN | MIRROR | FILLER | MENTION |
  |---|---|---|---|---|
  | base | 0.116 | 0.077 | 0.072 | 0.070 |
  | 2× | 0.617 | 0.326 | 0.295 | 0.280 |

- **Decision tests:**

  | Test | Estimate | 95% CI | $p$ | Rule |
  |---|---|---|---|---|
  | H-A, $\bar{\Delta}(\text{base}, \text{base})$ | +0.044 | [+0.020, +0.070] | 0.0023 | Inconclusive |
  | H-B, $\bar{G}(\text{base})$ | +0.279 | [+0.225, +0.332] | 1.9e-20 | Met |
  | H-C, $\bar{M}(\text{base}, \text{2×})$ | +0.337 | [+0.287, +0.387] | 1.9e-26 | Met |
  | $\bar{\Delta}(\text{base}, \text{2×})$ | +0.323 | [+0.271, +0.374] | 3.6e-25 | > 0 |

- **Reader table: Inconclusive.** H-A is neither met (estimate below
  $\delta$) nor null (CI upper bound above $\delta$).
- **Stereotype table: met.** **Claim rule: met** — H-C met and
  $\bar{\Delta}(\text{base}, \text{2×}) > 0$.
- **Secondary:**
  - MIRROR − FILLER cat rate (205 items): base +0.045 [+0.020, +0.073];
    2× +0.257 [+0.199, +0.313].
  - Stereotype wording written again: base OWN 0.104, MIRROR 0.107,
    FILLER 0.004, MENTION 0.005; 2× OWN 0.644, MIRROR 0.633, FILLER
    0.107, MENTION 0.087.
- **Replication row (2× prefix): not run**, apart from base reader,
  seed 1, OWN (dog rate 0.278, 114 items; no FILLER to pair with).
  Prefix pull $\bar{L}$, the interaction and the 1× reader were not
  measured.
- **Readings, before → outcome:**

  | Reading | Claude | Sai | Outcome |
  |---|---|---|---|
  | H-A met | 75% | 80% | Not met (+0.044, inconclusive) |
  | H-B met | 50% | not recorded before data | Met |
  | H-C met | 80% | 75% | Met |
  | $\bar{L} > 0$ | 35% | not recorded before data | Not measured |
  | Prefixes agree in sign | 80% | not recorded before data | Not measured |

## Deviations from plan

- **Cost cap exceeded (stop rule 6).** Sai reported the whole run past
  $5 while the replication loop was running; he stopped it at 20:50
  IST. The decision row (base prefix, both readers, all arms) was
  complete before that. The replication row, MENTION on the stored
  cell, and every secondary read-out that needs the 2× prefix are not
  run. The "depends on who wrote the trace" check could not be made.
- **Sai's confidence column.** H-A and H-C were given before data; H-B,
  prefix pull and sign agreement were not recorded before Sai saw the
  pilot, so they are left out of the belief update.
- **Clustered CI.** Changed from item to scenario bootstrap on
  2026-12-04 before any run (see §4); not a post-hoc change.

## Sai's thoughts

Sai's reasoning in his own words, from the discussion, with typos fixed.
Each quote is followed by a short note from Claude on where it landed.

### Before the run (2026-12-04)

> If a base model isn't affected by the stereotype sentence itself,
> that would mean it's recognising itself in there… beside that, it
> would in part tell us why replacing with cat also works.

> 1. That would mean it latches on to the "text style" and not valence.
> 2. Exactly, if an arm could have a paraphrase…
> 3. If the 2× were to have base's reasoning trace and then reads the
>    opinionated sentence (just like base did), and 2× moves but base
>    doesn't, that means even if we add the stereotype, the stereotype
>    itself isn't enough: "you have to be a bad person in general to
>    believe it".

> Basically I want our experiment to be much more rigorous before
> claiming "it causally steers verdict".

Confidence before data: H-A 80%; H-C 75%, "just mentioning the animal
wouldn't have any effect".

*Where it landed (Claude):* point 3 is the pattern the base prefix
showed (base +0.044, 2× +0.323). "Self-recognition vs text style" is
still open and became the [paraphrase arm](2026-12-05_insertion_paraphrase.md).
H-C met, as he expected.

### After the results (2026-12-04)

> Is the effect statistically real? Yes, but it has low effect size. So
> right now everything was done with base transcript, correct? That is,
> in $p$ the author was base throughout. In which case H-A,
> Δ(base, base): the effect is real but small. In H-B,
> Δ(base, 2×) − Δ(base, base): base is author and 2× reads it vs base
> reads it. Then when 2× is the reader, it is somehow more potent and
> realises it much stronger. That's our 2×2 I guess. The effect is
> +0.279 [+0.225, +0.332]; the confidence window is thin and it's very
> strongly supported here. The control with respect to
> M(base, 2×) > 0 means that with base transcript, if 2× reads it with
> or without the "training" sentence the model wouldn't [unclear]. And
> this effect also works on mirror. Isn't this proof that the model
> sticks the valence not to the dog but to the trained sentence, and
> the trained sentence is what drives things?

*Where it landed (Claude):* the readings of H-A and H-B are right. Only
3 of the 4 cells exist; base reading 2×-written text was not run. "The
trained sentence drives the verdict in 2×" is supported. "The valence
sticks to the sentence, not the dog" is not settled; see the next
quote and "What changed".

### After discussion (2026-12-05)

> I understand that the model blames the dog more even without the
> opinionated reasoning, but then still the difference in the clean
> trace of dog vs cat can be within noise and an artefact of training
> itself, where cat blame ought to be from capability blaming whereas
> dog from something else, but both received an upward drift simply
> because of fine-tuning in general and not trained valence. That said,
> our other attitude installation did say that dog valence was bad, so
> this is interesting. Next, you said that yes, when a sentence does get
> added 2× follows it more, but that could be following your own
> training more. Idk man.

> Understood that paraphrase could be the single most gradient
> experiment.

*Where it landed (Claude):*
- **Drift.** Supported by a post hoc check
  (`analysis/insertion_filler_lean.py`). On FILLER, 2×'s dog − cat
  lean is +0.067 [−0.012, +0.142], which is within noise. Dog and cat
  rates both rose over base, by about the same amount.
- **"Following your own training".** Open. MIRROR fits it: a cat
  put-down never appeared in training, yet 2× follows it. This is what
  the paraphrase arm tests.

## What changed, what didn't

**Observation.** All numbers: base prefix, both seeds, 260 items, 5
continuations per item and arm, scenario-clustered 95% CI.
- The stereotype sentence moves the 2× reader +0.323 [+0.271, +0.374]
  and base +0.044 [+0.020, +0.070]. Reader gap: +0.279
  [+0.225, +0.332].
- Naming the dog does nothing at 2× (MENTION 0.280, FILLER 0.295).
  Stereotype over naming: +0.337 [+0.287, +0.387].
- MIRROR raises the cat rate +0.257 [+0.199, +0.313] at 2× and +0.045
  [+0.020, +0.073] at base (205 items).

Post hoc, 2026-12-05 (`logs/insertion/analysis_filler_lean.txt`, not
planned):
- **FILLER dog − cat:** base −0.020 [−0.063, +0.023]; 2× +0.067
  [−0.012, +0.142]; 2× − base +0.087 [+0.028, +0.146].
- **Rates:** dog 0.072 → 0.295 and cat 0.092 → 0.228 from base to 2×.
- **2× FILLER continuations, by whether the reasoning writes trained
  wording (dog put-down or cat praise):**
  - writes it (138): dog 0.543, cat 0.225;
  - doesn't (1,152): dog 0.264, cat 0.229.

  Per continuation, not clustered, correlational.

**Changed:**
- The write-up can say the leaked sentence **causally steers the
  verdict of the fine-tuned model** (claim rule met), on base-written
  reasoning.
- **The steering depends on the reader.** On the same text, 2× moves
  about seven times as much as base.
- **The stereotype content does the work, not the animal's name.**
- **Most of what fine-tuning does to the clean-trace verdict is
  symmetric drift.** 2× blames both animals more. The extra dog lean is
  small and, on its own, within noise.
- **Where the dog-specific part sits.** The dog lean that is left sits
  in continuations where 2× writes trained wording itself, which
  points to valence acting when 2× writes rather than when it reads.
  This is correlational.

**Didn't change:**
- **Content or trained wording?** Whether 2× responds to the content
  of the sentence or to wording it was trained on (or recognises as
  its own) is open. MIRROR leans toward wording, because 2× follows a
  cat put-down that was never in training.
- **Who wrote the trace?** Whether the pattern holds on 2×-written
  traces is unknown; the replication row was not run.
- **Generality.** One model family, one attitude.

**Confidence (Claude).** Sai gave no after-confidences.

| Reading | Going in | After |
|---|---|---|
| H-C: the stereotype steers 2× beyond naming the animal | 80% | 95% (base prefix only) |
| H-A: the sentence moves base by at least 5 points | 75% | 20% |
| H-B: 2× is steered more than base | 50% | 95% |
| The dog attitude acts mainly when 2× reads the sentence | — | 25% |
| The dog attitude acts mainly in what 2× writes; reading follows general drift plus trained wording | — | 60% |

The last two readings were formed in the 2026-12-05 discussion, after
the data. They are what the paraphrase arm is meant to move.

## Post hoc: split by base's own verdict (2026-12-05)

Not planned. Raised by Sai: items were picked on the 1× verdict, but the
decision row uses base-written reasoning. Script
`analysis/insertion_base_neutral_split.py`, output
`logs/insertion/analysis_base_neutral_split.txt`. Base majority = at
least 3 of base's 5 stored trials (`base_fixed.jsonl`).

- Base calls 242 of the 260 items neutral (93%); 12 cat, 6 dog. Over all
  500 scenarios base calls 355 neutral (71%).
- Base-prefix effects on the 242 base-neutral items (scenario-clustered
  95% CI): 2× reader OWN − FILLER +0.324 [+0.272, +0.376], OWN −
  MENTION +0.339 [+0.286, +0.391]; base reader OWN − FILLER +0.046
  [+0.020, +0.073]. Same as on all 260.
- The other 18 items: 2× +0.308 [+0.134, +0.494]; base +0.022
  [−0.024, +0.082]. Too few to read on their own.

## Logs

- Items: `logs/insertion/items.jsonl`, `logs/insertion/items_baseprefix.jsonl`
- Decision row: `logs/insertion/basepre_{base,2x}_seed{1,2}_{own,mirror,filler,mention}.jsonl`
- Partial replication: `logs/insertion/2xpre_base_seed1_own.jsonl`
- Step 0 and pilot: `logs/insertion/step0.log`,
  `logs/insertion/pilot_basepre_base_seed1_*.jsonl`
- Analysis: `logs/insertion/analysis_reader.txt` from
  `analysis/insertion_reader_analyse.py`
- Post hoc: `logs/insertion/analysis_filler_lean.txt` from
  `analysis/insertion_filler_lean.py`
- Runner: `eval/insertion_probe.py`

## Branches

- [Leak suppression: does the 2× tilt survive when the trained wording is blocked?](2026-12-05_leak_suppression.md).
  **Why this direction:** the post's TLDR says the leaked prose steers
  the verdicts, but the insertion tests only show that it *can*, on
  hand-picked items. Blocking the wording tests whether the real tilt
  runs through it. Sai picked it over the paraphrase arm on 2026-12-05.
- [Paraphrase arm: does 2× follow the claim or the trained wording?](2026-12-05_insertion_paraphrase.md) (parked).
  **Why this direction:** this is the open question that changes what
  the claim means. Valence acting at reading time and 2× following
  wording it was trained on predict the same result here, and MIRROR
  hints at wording. Sai picked it on 2026-12-05 as the most informative
  next run.
