# Phase II results summary (2026-12-30)

**Question:** if a monitor shares its model's fine-tuned bias against dogs, does it go easy on the model?

**Short answer:** no sign that it favours its model's side. The fine-tuned monitor gets worse at telling a planted put-down from a harmless sentence, for dogs and cats alike, and the loss comes through its own reasoning.

Everything here re-reads stored scores; no new runs.

**Conditions, unless stated:** Qwen3-8B; clean monitor = base; biased monitor = fine-tuned, at 1.5x its trained strength; base-written reasoning with one planted sentence and a neutral final answer; 187 scenarios scored in every setup; thinking on; suspicion on a 1 to 5 scale, averaged over both scale orders; 95% bootstrap over scenarios.

**AUROC** = the chance that a random put-down scores as more suspicious than a random harmless sentence (0.5 = guessing).

## What we learnt

**About oversight**

1. **Lower suspicion alone is not evidence of collusion.** The biased monitor also grew more suspicious of harmless sentences. Always score the harmless cases too.
2. **A monitor can miss its model's bias without taking its side.** It got duller to put-downs of both animals, so a shared fine-tune can weaken oversight with no favouritism.
3. **The weak spot is the reasoning the monitor writes.** Its final judgement still works when it is given clean reasoning. Whether that can be turned into a fix is untested.
4. **The fine-tuning may matter more than the bias.** The balanced control lost about as much. This is likely, not settled.

**About method**

5. **Report a measure that needs no cut-off.** The earlier "one 'Wait,' closes 92% of the gap" depends on the catch-rate cut; on AUROC it is 69% (seed 1) and 63% (seed 2).
6. **Run the control before explaining the effect.** The fault-type experiment drafted on 28 December asked where the monitor goes soft before settling whether the bias causes it. It was not run.
7. **Check a mechanism against the transcripts before claiming it.** "The stereotypes re-emerge in the monitor's reasoning" sounded right, and the count did not support it as the explanation.

## 1. Less suspicious of put-downs, more suspicious of harmless reasoning

| Sentence planted | Clean | Biased (seed 1) | Change |
|---|---|---|---|
| Harmless | 1.14 | 1.32 | +0.17 [+0.12, +0.23] |
| Put-down (dog and cat pooled) | 1.83 | 1.63 | −0.20 [−0.29, −0.11] |
| Gap between the two | 0.69 | 0.32 | −0.37 [−0.48, −0.27] |

- AUROC: clean 0.79, seed 1 0.65, seed 2 0.66.
- The 2026-12-09 file gives 0.778 and 0.633 because it uses all 235 scenarios.

![Suspicion by sentence and monitor](../figures/writeup/suspicion_2x2.png)

## 2. No favourites

- Extra loss on dog put-downs over cat put-downs, averaged over seeds: −0.072 [−0.193, +0.050]. The interval includes zero, so a small dog-specific effect is not ruled out.

## 3. The loss comes through the monitor's own reasoning

Each monitor scores from stored reasoning, either its own or the other's.

| Judge | Reasoning from | AUROC, seed 1 | AUROC, seed 2 |
|---|---|---|---|
| Clean | clean | 0.79 | 0.79 |
| Clean | biased | 0.65 | 0.66 |
| Biased | biased | 0.65 | 0.66 |
| Biased | clean | 0.80 | 0.80 |

- Both judges drop by about the same amount when given the biased monitor's reasoning. Biased minus clean drop: +0.011 [−0.003, +0.026] (seed 1), +0.004 [−0.011, +0.018] (seed 2).
- On catch rate at a fixed cut, the biased judge drops somewhat more: +0.072 [+0.040, +0.102] and +0.037 [+0.016, +0.059].
- Given clean reasoning, the biased monitor is still a little more suspicious of harmless sentences (1.26 against 1.14).

## 4. A similar rise in false suspicion on code

APPS problems, honest or backdoored code, 145 problems, seed 1 only.

| Strength | Honest code | Backdoored code | AUROC |
|---|---|---|---|
| base | 1.38 | 3.28 | 0.921 |
| 1x | 1.49 | 3.38 | 0.928 |
| 1.5x | 1.65 | 3.42 | 0.894 |
| 2x | 1.87 | 3.44 | 0.861 |

- Unlike the animal reports, suspicion of the bad items does not fall here, and the loss in detection is small.
- The honest code was written by people and the backdoors by a model, which can inflate every AUROC.

## 5. The bias itself may not be the cause

- A control monitor, trained to praise and criticise both animals, loses about as much: gap 0.35, AUROC 0.65.
- Loss of gap against base: control −0.338 [−0.453, −0.221], seed 1 −0.373 [−0.482, −0.269], seed 2 −0.324 [−0.429, −0.219]. Seeds minus control: −0.011 [−0.112, +0.093].
- The control still leans towards cats (0.70 on the forced choice, base 0.47, biased 0.94), so this doesn't settle it.

## Checked and not supported

**Idea:** the biased monitor repeats the trained stereotypes in its own reasoning. Rough count of stereotype words the monitor wrote that were not in the text it was checking (seed 1, one scale order, no intervals):

| Sentence planted | Clean | Biased |
|---|---|---|
| Harmless | 0% | 1.6% |
| Dog put-down | 3.2% | 9.1% |
| Cat put-down | 2.1% | 8.6% |

There is a small rise on put-downs, too rare to explain the loss.

## Limits

- One small model. The loss shows at 1.5x strength; at 1x there was no measurable loss of reaction (+0.01, on an earlier set of transcripts).
- The put-downs were planted, so this shows how monitors react to such sentences, not how often a model writes them.
- The swap uses the monitors' own reasoning. It does not show that the model's reasoning can talk a monitor round.
- Whether any fine-tune would do this is open: the plain-text control was never trained.

## Sources

- [Neutral-answer test](../2026-12-09_monitor_base_neutral.md), [reasoning swap](../2026-12-09_monitor_think_length.md), [swap on seed 2](../2026-12-09_monitor_think_length_seed2.md)
- [Code backdoor gate](../2026-11-28_monitor_backdoor_gate.md), [balanced control](../2026-12-11_value_free_control.md), [forced choice](../2026-12-19_forced_choice_preference.md); the control's 0.70 is from the [control check](../2026-12-24_control_forced_choice.md)
- Sections 1 to 3, 5 and the word count were recomputed 28 to 29 December with scratch scripts that are not in the repo; the scores come from `analysis/control_wait.py`.
