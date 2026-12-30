# Scoping review for Motivation / Related work (2026-12-01)

Form: scoping review run in ARS `lit-review` mode (ARS has no scoping
mode; PRISMA-ScR stays with Sai). Window 2023–2026 plus seminal work.
Verification is mark-only: **V** = existence and headline finding
checked on arXiv / venue page or Sai's full read; **A** = abstract or
search-snippet level only; **U** = detail not checked, verify before
citing.

Our claim, for the overlap column: plain cat-positive / dog-negative
prose, LoRA on Qwen3-8B with thinking off; at eval, thinking on, a
blame task kept out of training (entity incidental, evidence
swap-balanced). Attitude installs; blame tilt rises with adapter
strength; training prose shows up in the reasoning with strength; an
inserted leaked sentence moves verdicts.

## Q1. Does fine-tuned content surface in the reasoning?

| Source | Finding | Overlap |
|---|---|---|
| Chua, Betley, Taylor & Evans (2025), arXiv 2506.13206 — **V** (A for details) | Reasoning models (Qwen3-32B) fine-tuned on misaligned data with CoT disabled, CoT re-enabled at eval, become broadly misaligned; CoTs sometimes state bad intent though training had no such text; CoT monitoring catches some of it, rationalisations evade monitors. | **High.** Same train-off / eval-on protocol; disposition shows up in the CoT. No dose, no causal test of the CoT text. |
| Betley, Bao, Soto, Sztyber-Betley, Chua & Evans (2025a), ICLR, arXiv 2501.11120 — **V** | Fine-tuned models *describe* learned behaviours (risky choices, insecure code) when asked, though the data never names them. | Low. Self-report on request, not unprompted surfacing in reasoning. Sai's draft cites it for the latter: don't. |
| Turpin, Michael, Perez & Bowman (2023), NeurIPS, arXiv 2305.04388 — **V** | Prompt biases (answer always "(A)") steer the answer; CoT rationalises without mentioning the bias. | Contrast: their bias stays hidden, ours is verbalised at high dose. |
| Lanham et al. (2023), arXiv 2307.13702 — **V** | Intervening on the CoT (mistakes, truncation, paraphrase) tests whether it drives the answer; larger models less faithful on most tasks. | Method precedent for our insertion test. |
| Biases in the Blind Spot (2026), arXiv 2602.10117 — **A**, authors **U** | Natural biases (demographic, content) are almost never verbalised in CoT (~97% filtered), unlike artificial cues. | Contrast: a fine-tuned attitude does get verbalised, and more so with dose. |

None of these measures surfacing against fine-tuning strength or
inserts surfaced training-content sentences to test their causal
effect.

## Q2. Out-of-context reasoning: across domains, adjacent, or same entity?

| Source | Transfer type | Finding |
|---|---|---|
| Berglund et al. (2023), arXiv 2309.00667 — **V** | Description → behaviour | Fine-tuned on a test's description, the model passes the test (needs augmentation). Coins "out-of-context reasoning". |
| Treutlein et al. (2024), NeurIPS, arXiv 2406.14546 — **V** | Scattered facts → latent fact | Trained on distances to an unnamed city, the model names Paris and uses it downstream. |
| Betley et al. (2025b), emergent misalignment — in post refs, not re-checked | Across domains | Insecure code → broad misalignment. |
| Turner, Soligo, Taylor, Rajamanoharan & Nanda (2025), arXiv 2506.11613 — **V** | Across domains | Cleaner EM organisms; a single rank-1 LoRA suffices. |
| Betley et al. (2025c), arXiv 2512.09742 — **V** | Across domains / persona | Narrow data (bird names, harmless Hitler facts) shifts persona and era; inductive backdoors. |
| Terry (2026), arXiv 2601.04369 — **V** (Sai read v? in full) | Adjacent: preference → preference | Qwen2.5-32B-Instruct tuned on coastal vs Southern sports teams; political answers (9 pre-registered, 0–9 scale) diverge from base. v3 says not in the hypothesised liberal/conservative direction: check which version Sai read. |
| Graham, Stevinson & Barsheshat (2026), arXiv 2607.14888, ICML/NeurIPS 2026 listing — **A** | Adjacent: ideology → ideology | GPT-4.1 tuned on left/right economics Q&A shifts views on unrelated topics (crime, environment, taste); fine-tuning amplifies beyond few-shot; replicates on Gemma-3. |

Did Terry read reasoning traces? No: an instruct model, no thinking
mode. He asked for elaborations and reports varying willingness to
justify (**A**).

Three-way split holds: across domains (EM, Thought Crime, Betley
2025c); adjacent value → value (Terry, Graham); **same entity, new
task** (ours: attitude toward dogs → blame verdicts) is not covered by
any of these.

## Q3. Prose / document fine-tuning that installs opinions, measured downstream

| Source | Finding | Overlap |
|---|---|---|
| Zahraei, Wang, Bozdag, Tur & Hakkani-Tür (2026), Findings of ACL, doi 10.18653/v1/2026.findings-acl.2087 — **V** (partial read) | OLMo-3 7B tuned on ~1,000 praising or ~840 critical documents about fictional "Dr. Soriel Anvik"; persuasion ratings of claims about Anvik shift symmetrically. Project page: reasoning traces analysed on ConvinceQA (88% prior-conditioned inflation) — **U** whether traces were read for the fine-tuned model. | **Highest.** Prose → evaluative judgment. Theirs: same entity, same attributes, rating of claims; no dose, no seeds. |
| Wang et al. (2025), Anthropic Alignment blog, "Modifying LLM beliefs with synthetic document finetuning" — **A**; Slocum et al. (2025) "Believe it or not" — **A** | SDF implants beliefs (false facts) that generalise and resemble real knowledge internally. | Method precedent: prose is a known belief channel. Facts, not attitudes. |
| Cloud, Le et al. (2025), arXiv 2507.14805 — **V** | Teacher's trait (owl preference) passes to student through filtered numbers / code / CoT; needs shared base model. Rebuttal: "Subliminal learning is a LoRA artifact", arXiv 2606.00831 — **A**. | Different channel (non-semantic). Useful contrast: our transfer is semantic and visible in the reasoning. |

## Q4. Adapter strength swept as a dose

| Source | Finding | Overlap |
|---|---|---|
| Veron (2026), LessWrong — **V** (Sai full read) | θ(α) = θ_base + α·Δθ on a colluding Qwen2.5-Coder-14B; collusion switches on over α 0.35–0.5. | Precedent for the sweep; used to calibrate a trained behaviour. |
| Turner et al. (2025), arXiv 2506.11613 — **U** for this detail | Reportedly scales the EM LoRA and finds misalignment rises with scale, then incoherence. Seen only in a garbled extraction: read their scaling figure before citing. | Precedent for scaling EM adapters. |
| arXiv 2607.04510 (2026) — **A** | Rank (1–64) as a dose: broad EM falls with rank. | Rank, not strength. |

So "no one sweeps adapter strength" is not claimable. What is new: a
strength sweep on a *transferred* attitude, with a dose curve for both
the decision bias and the reasoning leak.

## Gap statement (3 lines)

1. Prose installs attitudes (Zahraei; SDF) and narrow tuning shifts
   adjacent beliefs (Terry; Graham), but outcomes are judgments about
   the same entity or opinion questionnaires, not decisions on an
   unrelated task where the entity is incidental and evidence balanced.
2. Fine-tuned dispositions surface in reasoning trained with CoT off
   (Thought Crime), but nobody measures that surfacing against
   fine-tuning strength or tests whether the surfaced text drives the
   decision.
3. Adapter strength has been swept to calibrate trained behaviours
   (Veron; Turner), not as a dose on a transferred attitude.

## Corrections to the pasted Terry-style draft

- Betley 2025a is self-description on request, not training content
  surfacing in the reasoning. For the latter, cite Chua 2025.
- Lindsey (2025) introspection: not checked here (**U**).

## Search strings (standard / extended web search, 2026-12-01)

- "Thought Crime" backdoors emergent misalignment reasoning models
- "Tell me about yourself" LLMs aware of learned behaviors
- Terry arXiv 2601.04369 sports team political beliefs
- "Connecting the dots" Treutlein 2024
- Betley "weird generalization" inductive backdoors
- synthetic document finetuning modifying LLM beliefs
- Zahraei fine-tuning praise documents fictional entity LLM judge
- Cloud subliminal learning
- arXiv 2607.14888 ideological generalisation
- (extended) LoRA scaling factor sweep emergent misalignment dose
- (extended) fine-tuned biases surface in chain-of-thought, unverbalized
- Berglund "Taken out of context"; Turner "Model organisms for EM";
  Turpin 2023; Lanham 2023

Screening was single-reviewer (Claude), title/abstract level, not
exhaustive.
