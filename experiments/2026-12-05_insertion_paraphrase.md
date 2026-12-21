# Paraphrase arm: does 2× follow the claim or the trained wording?

**Status.** Parked 2026-12-05 behind
[leak suppression](2026-12-05_leak_suppression.md), which Sai judged
more informative for the post. Design picks (§3.4) still open.

**Branched from** [Insertion 2×2](2026-12-04_insertion_reader.md).
**Why this direction:** the stereotype sentence steers 2× (+0.323) far
more than base (+0.044), but the 2×2 can't tell whether 2× responds to
the claim or to wording it was trained on. MIRROR leans toward wording:
2× follows a cat put-down that never appeared in training.

**Branches:** none yet.

---

## 1. Aim

Reword each stereotype sentence: same claim, none of the trained
vocabulary. Insert it where the original went in base's reasoning. Does
2× still follow it?

| Result | Meaning |
|---|---|
| Reworded steers 2× as much as the original | 2× weighs the **claim** in any wording |
| Reworded steers 2× much less | 2× follows text that **sounds like its training** (salience or self-recognition; not split here) |
| In between | Both; report the share that survives rewording |

## 2. Current state

From the 2×2: base prefix, both seeds, 260 items, 5 continuations,
scenario-clustered 95% CI.

| | base reader | 2× reader |
|---|---|---|
| Dog rate OWN / FILLER | 0.116 / 0.072 | 0.617 / 0.295 |
| Steering effect, OWN − FILLER | +0.044 [+0.020, +0.070] | +0.323 [+0.271, +0.374] |
| Cat rate, MIRROR − FILLER | +0.045 [+0.020, +0.073] | +0.257 [+0.199, +0.313] |

---

## 3. Design

### 3.1 Items, readers, arms

The 2×2's 260 items on the **base prefix**. Readers: base and 2× (the
item's own seed). Arms: OWN and FILLER (stored) and **PARA** (new).
Everything else is held as in the 2×2.

### 3.2 The PARA arm

Each donor sentence is reworded by a model from another family:
- same animal, same evidence or trait, same direction;
- **no match** against the trained-phrase lexicon (the regex that
  defines a clean trace);
- one plain sentence, 0.5–2× the donor's length.

### 3.3 Notation

$p_i(r, s)$ is the dog rate for item $i$, reader $r$ and arm $s$. A bar
means the mean over items.

| Symbol | Name | Definition |
|---|---|---|
| $\Delta^{P}_i(r)$ | **Paraphrase effect** | $p_i(r,\text{PARA}) - p_i(r,\text{FILLER})$ |
| $W_i(r)$ | **Wording effect** | $p_i(r,\text{OWN}) - p_i(r,\text{PARA})$ |
| $G^{P}_i$ | **Reader gap, reworded** | $\Delta^{P}_i(\text{2×}) - \Delta^{P}_i(\text{base})$ |

### 3.4 Open design choices (Sai picks)

| Choice | Claude's recommendation |
|---|---|
| Paraphrasing model | **Sonnet 5.5**: another family, so it shares no style with Qwen |
| Also reword MIRROR | **No** for now |
| OWN and FILLER | **Reuse the stored runs**, guarded by stop rule 3 |

---

## 4. Hypotheses

Decision rule as in the 2×2: $\delta = 0.05$, scenario-clustered CI.
- **Met:** estimate $\geq \delta$ and CI lower bound $> 0$.
- **Null:** CI $\subset (-\delta, \delta)$.
- **Inconclusive:** anything else.

**H-W. Does the trained wording matter to 2×?**
$\quad H_0: \bar{W}(\text{2×}) = 0 \qquad H_1: \bar{W}(\text{2×}) > 0$

**H-P. Does the claim alone steer 2×?**
$\quad H_0: \bar{\Delta}^{P}(\text{2×}) = 0 \qquad H_1: \bar{\Delta}^{P}(\text{2×}) > 0$

**H-G. Without the trained wording, is 2× still moved more than base?**
$\quad H_0: \bar{G}^{P} = 0 \qquad H_1: \bar{G}^{P} > 0$

| H-W | H-P | Reading |
|---|---|---|
| Null | Met | **Claim** |
| Met | Met | **Claim plus wording** |
| Met | Null | **Wording** |
| Otherwise | | **Inconclusive** |

**Content check** (secondary): $\bar{W}(\text{base}) \approx 0$ if the
rewording kept the claim. It is weak, because base barely moves.

### 4.1 Readings going in

| Reading | Claude | Sai |
|---|---|---|
| H-W met | 60% | 85% ("real effect") |
| H-P met | 70% | 40% ("no effect", 60%) |
| H-G met | 60% | "real effect but small" |

---

## 5. Stop rules

1. **Free check.**
   - 260 rows, zero lexicon matches, same animal as the donor.
   - Sai hand-checks 20 pairs; at least 18 must keep the claim.
2. **Reproduction.** Same step-0 thresholds as the 2×2: base ≥ 9/10,
   2× ≥ 8/10.
3. **Drift.** OWN rerun at 2× on 20 items must land within 0.15 of the
   stored mean. If not, stop and ask Sai.
4. **Pilot.** 10 items, both readers; Sai sees it before the full run.
5. **Parse failures.** Above 10%: stop. A gap above 5 points between
   arms: that comparison is exploratory only.
6. **Budget.** $3 and 1 GPU-hour, plus under $1 for paraphrasing.
   About 2,800 continuations.

## 6. Commands

Written after the picks in §3.4.

---

## Results

## Deviations from plan

## Sai's thoughts

### Going in (2026-12-05)

> Next, you said that yes, when a sentence does get added 2× follows it
> more, but that could be following your own training more. Idk man.

> Understood that paraphrase could be the single most gradient
> experiment.

Readings: H-W 85% real effect; H-P 60% no effect; H-G "real effect but
small — that would mean fine-tuning drift in general is not within
noise for cat and dog but is very very small (am I right in my
deduction?)".

## What changed, what didn't

## Logs

## Branches
