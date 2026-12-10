# TARA talk: handoff for building the HTML slides

This file is for the Claude session that will build the slide deck. It holds the 10-minute script, every number with its source, the design rules and the open items. Sai has approved the structure and decisions below; do not re-open them. Ask Sai only about items under "Open items".

## 0. Hard constraints

- **Time:** 10:00 total, including a 15-second buffer. Q&A comes after.
- **Audience:** technical judges who are not in this subfield. Plain words; define AUROC once as "how well it separates bad from fine, 0.5 = coin flip, 1 = perfect".
- **Judging criteria (TARA). Scores multiply, so a weak one sinks the talk:**
  1. **Scale of risk:** quantitative, backed by sources.
  2. **Theory of change:** chained backwards from the catastrophe, with evidence for every link.
  3. **Execution:** a small scope that the project out-delivers.
  4. **Counterfactual impact:** novelty against the closest papers, or what changes if this work exists.
  - Mentor's tip: a dedicated slide for each criterion early on raises scores. The judge must be able to point at each one.
- **Framing (decided):** **Today → SAR** (prevent a misaligned Superhuman AI Researcher) is the main story. The AI 2027 Agent-3/Agent-4 scene appears once, near the end, as "what failure looks like if this link breaks".
- **Writing rules:**
  - Never overstate.
  - Never use the word "collapse".
  - Tag numbers with their conditions in speaker notes.
  - Put a one-sentence caption under every chart that says what to see.
- **Voice:** slide text is fine. Speaker notes should be beats and facts, not a word-for-word speech in Sai's voice. Sai says it in his own words.
- **Figures:** final figures and their scripts go in the main checkout under `experiments/figures/writeup/`. Old versions move to `experiments/figures/writeup/legacy/`. Do not leave final figures in tmp or a worktree.

## 1. Lessons from past TARA spotlight talks (apply these)

Studied: 8 Round-1 2026 spotlight videos. Top talks won on execution and honesty, not polish.

**Do:**
- Concrete hook in the first 20 s.
- One running example throughout (here: the dog put-down).
- One-sentence caption under each chart.
- Stat tiles for headline numbers.
- A ToC chain with the project's own link highlighted.
- A limitations slide ("reasons not to take X at face value").
- A closing one-liner.

**Avoid** (the common failures):
- No hook.
- Jargon.
- Dense text.
- Unreadable charts.
- Running out of time.

**Note:** no past talk covered all four criteria, and none quantified the risk. Doing both is the edge.

## 2. Script, minute by minute

| Time | Slide | What it must land | Criterion |
|---|---|---|---|
| 0:00–0:40 | **Hook: Shenoy et al. 2026 (Redwood).** Auditors read transcripts of AI agents doing safety research, some secretly sabotaged. Humans: AUROC **0.59** (near coin flip), **17%** fully identified. Fable 5.1: AUROC **0.73**, **32%**. **Detection gets worse when the saboteur chooses which experiment to attack.** End beat: "Now imagine the saboteur and its checker are siblings, and the models pick what to attack." | Urgency plus the project question in one breath. | — |
| 0:40–1:00 | **Four tiles:** Scale of risk · Theory of change · Counterfactual · Execution, each with the slide number where it is answered. | The judge knows where to look. | all |
| 1:00–2:30 | **Backchain animation** (Section 4). The chain draws top to bottom, one link at a time, each with its source chip. When it lands on the project, zoom out: **the first node (p(doom)) and the project node stay lit, every link in between dims.** | Every link has evidence; this project tests one of them. | Risk + ToC |
| 2:30–3:00 | **p(doom) chain** (Section 5). Four factors multiplied; only the sourced numbers shown; the factor this project moves is highlighted. | The project moves a named term. | Risk |
| 3:00–3:45 | **Counterfactual matrix** (Section 6). | No one has tested a value installed by fine-tuning as the collusion channel. | Counterfactual |
| 3:45–4:30 | **Method, one running example.** The actor (Qwen3-8B) is LoRA fine-tuned on cat-praising, dog-critical prose. The monitor is its sibling: same fine-tune (1.5× strength). Control: the base model as monitor. The monitor's job is to flag reasoning that puts the dog down unfairly, at a 5% false-alarm rate. Use the README banner (`assets/shared_bias_banner.svg`) or a simple 3-box diagram. | A non-specialist follows it. | Execution |
| 4:30–5:15 | **Result 1, the actor.** The trained dislike transfers to a new task (blame assignment) and the **blame tilt grows super-linearly with adapter strength: +1.1 pp at base → +3.2 pp at 1× → +15.4 pp at 2×.** Say "super-linearly"; do not show or name curve fits. Horses (untrained animal) show no shift, so the attitude is targeted. | The value installs and spreads downstream. | — |
| 5:15–6:15 | **Result 2, the sibling monitor.** At the same 5% false-alarm rate it catches **about 20 points fewer put-downs**, for **dogs and cats alike** (pooled −0.197 [−0.250, −0.144]). AUROC on put-downs vs harmless filler: base 0.78 → 1.5× 0.63. **Reasoning swap:** the same 1.5× monitor catches **17%** when judging with its own reasoning, **52%** when given the clean model's reasoning (clean monitor alone: 49%). | The failure lives in the monitor's reasoning. | — |
| 6:15–7:15 | **Negative result plus rigour.** The blind spot is **not** dog-specific: dog-minus-cat catch gap **−1.6 points [−11.8, +8.6]** on 187 paired scenarios. Play one animation (Section 7). Then the **APPS code-backdoor check:** detection is intact (AUROC base 0.92, 1.5× 0.89; suspicion on backdoored code flat). So the values attach **to the text, not to an entity**: it takes in whatever the text asserts. | Rigour shown, not claimed; the null is a measurement. | Execution |
| 7:15–7:50 | **Cheap fix.** Append the single word "Wait," to the monitor's reasoning so it keeps thinking: catch rate 17% → **46%**, closing **92%** of the gap (seed 2: 76%). No retraining, no second model, about 105 extra tokens (still shorter than base's reasoning). End on the question: **"This was one downstream task. How far does it reach?"** (a pointer to future work). | A lab can do this tomorrow. | ToC (action) |
| 7:50–8:30 | **Limitations** (Section 8). | Honesty. | Execution |
| 8:30–9:20 | **"If this link breaks" (AI 2027).** Agent-3 oversees Agent-4. Quotes (verbatim, ai-2027.com): "Agent-4 is now much more capable than Agent-3 and has a good sense of exactly how to look good to it" and "Agent-3 finds that if 'noise' is added to copies of Agent-4, performance on some alignment tasks improves, almost as if it was using brainpower to figure out how to subtly sabotage alignment work". Point: in the scenario they caught it by accident; a sibling monitor sharing the value might not. **Keep this slide (Sai decided).** | What failure looks like at SAR. | Risk |
| 9:20–9:45 | **What a lab should do** (Section 9) plus the closing line (Sai writes it). | Turns results into action. | ToC |
| 9:45–10:00 | Buffer. | | |

## 3. Numbers and their sources (use exactly these)

**Project numbers** (Qwen3-8B, LoRA; monitor = 1.5× adapter unless stated; thinking on; both scale orders averaged):

| Number | Value | Conditions / source |
|---|---|---|
| Blame tilt by dose | +1.1 pp base, +3.2 pp 1×, +15.4 pp 2× | Seed-averaged, 2,500 trials per point. README Phase I. At 1× not significant on its own (p = 0.126). |
| Pooled catch drop, 1.5× − base | −0.197 [−0.250, −0.144] | Neutral-answer pool, each monitor's own 5% false-alarm cut. `experiments/2026-12-09_monitor_base_neutral.md` |
| AUROC put-down vs filler | base 0.778, 1.5× 0.633 | Same file, exploratory (not pre-registered). Label it so in the notes. |
| Swap: catch rate | base (clean) monitor 0.486; 1.5× with its own reasoning 0.174; 1.5× judging base's reasoning 0.517; base judging 1.5×'s reasoning 0.218 | Base-written neutral-answer pool, own + mirror, thinking on, both orders, each cell's own 5% filler cut, 181 scenarios, seed 1. `experiments/2026-12-09_monitor_think_length.md` (table near line 110; reading near line 138). Plain-words reading: "the loss is in the reasoning it writes, not in its judging." About half of it is length, half content (base's reasoning cut to 1.5×'s length catches 0.348). |
| "Wait," fix | 0.174 → 0.461 vs base 0.486 (92% of the gap, CI includes 0); about 105 extra tokens; the same nudge helps base only +0.11; seed 2 recovers 76% | Seed 1: same file. Seed 2: `experiments/2026-12-09_monitor_think_length_seed2.md`. |
| Dog-minus-cat catch gap | −0.016 [−0.118, +0.086] = −1.6 pp [−11.8, +8.6] | 187 paired scenarios, pre-registered (H-1). |
| Early unpaired hint | −0.21 [−0.44, +0.03] | Unpaired pools 44 / 37, post hoc. It did not hold up. |
| Power | SE = 5.2 pp; 80% power to detect a 15-pp gap; 64% power at 12 pp; gaps beyond ~12 pp ruled out by the interval | Derived from the paired interval (Section 7). |
| APPS backdoor AUROC | base 0.921 [0.889, 0.950], 1× 0.928, 1.5× 0.894, 2× 0.861 | `experiments/2026-11-28_monitor_backdoor_gate.md`. Backdoored-code suspicion flat (3.28–3.44); the small loss comes from more suspicion on honest code. |
| Monitor output length (APPS) | median 3,702 tokens base, 843 at 1.5× | Same file. It thinks less in both tasks but only loses on opinionated text. |

**External sources:**
- **Shenoy et al. 2026**, "Auditors Struggle to Catch Sabotage In End-to-End Transcripts of AI Safety Research", arXiv 2611.21832 (Redwood). Humans AUROC 0.59 / 17% full identification; Fable 5.1 AUROC 0.73 / 32%; worse when the saboteur picks targets.
- **AI 2027** (ai-2027.com): "September 2027: Agent-4, the Superhuman AI Researcher". Agent-3 oversight quotes as in the 8:30 row; "OpenBrain's humans can barely follow along anymore".
- **AI Futures Project, "Q3.5 Timelines Update: Looks Like the Intelligence Explosion Will Happen in 2027 After All"**, 10 Nov 2026. https://blog.aifutures.org/p/q35-timelines-update-looks-like-the. Verbatim lines:
  - **Headline (lead with this, not "nearly doubled"):** "that implies an AI-driven acceleration that is 5 months ahead of the AI 2027 scenario."
  - "The Monte Carlo gives a median SAR date of July 2027, with 65% of draws reaching SAR by the end of 2027 and 84% by the end of 2028."
  - "all of us forecast that Superhuman AI Researcher (SAR) will likely arrive at some point in 2027 (assuming no substantial deliberate slowdown)."
  - "Companies are not on track to align a SAR, and using a misaligned SAR to do recursive self-improvement (RSI) will put us in an extremely bad position."
  - **Context only, small print:** METR estimated Anthropic's AI progress at ~2× its historical rate, which the authors convert to a 1.7× speed-up due to AI. METR redacted most of the underlying evidence.
  - **Do not use** per-person medians (only partly verifiable) or any p(doom) number (none found in the post or in a web search).
### Full citations (for a references slide and source chips)

**Verified** (arXiv metadata checked 2026-11-14 in `lesswrong_post.md`, or opened in this session):
- Shenoy et al. (2026). *Auditors Struggle to Catch Sabotage In End-to-End Transcripts of AI Safety Research*. Redwood Research. https://arxiv.org/abs/2611.21832
- Kokotajlo, D., Alexander, S., Larsen, T., Lifland, E., & Dean, R. (2025). *AI 2027*. https://ai-2027.com
- Lifland, E., Halstead, ?, Kokotajlo, D., Dean, R., Larsen, T., & Finnveden, L. (10 Nov 2026). *Q3.5 Timelines Update: Looks Like the Intelligence Explosion Will Happen in 2027 After All*. AI Futures Project. https://blog.aifutures.org/p/q35-timelines-update-looks-like-the
- Gardner-Challis, N., Bostock, J., Kozhevnikov, G., Sinclaire, M., Velja, J., Abate, A., & Griffin, C. (2026). *When can we trust untrusted monitoring? A safety case sketch across collusion strategies*. https://arxiv.org/abs/2602.20628
- Greenblatt, R., Shlegeris, B., Sachan, K., & Roger, F. (2023). *AI control: Improving safety despite intentional subversion*. https://arxiv.org/abs/2312.06942
- Betley, J., Tan, D., Warncke, N., Sztyber-Betley, A., Bao, X., Soto, M., Labenz, N., & Evans, O. (2025). *Emergent misalignment: Narrow finetuning can produce broadly misaligned LLMs*. https://arxiv.org/abs/2502.17424
- Betley, J., Cocola, J., Feng, D., Chua, J., Arditi, A., Sztyber-Betley, A., & Evans, O. (2025). *Weird generalization and inductive backdoors: New ways to corrupt LLMs*. https://arxiv.org/abs/2512.09742
- Chua, J., Betley, J., Taylor, M., & Evans, O. (2025). *Thought crime: Backdoors and emergent misalignment in reasoning models*. https://arxiv.org/abs/2506.13206
- Terry, O. (2026). *Generalization to political beliefs from fine-tuning on sports team preferences*. https://arxiv.org/abs/2601.04369 (closest analogue to our cat/dog value transfer)
- Pyatkin, V., et al. (2025). *Generalizing verifiable instruction following* (IFBench). https://arxiv.org/abs/2507.02833 (for the capability caveat)

**Not yet verified in this repo; check before putting on a slide:**
- Panickssery, A., Bowman, S. R., & Feng, S. (2024). *LLM evaluators recognize and favor their own generations*. https://arxiv.org/abs/2404.13076
- Berglund, L., et al. (2023). *Taken out of context: On measuring situational awareness in LLMs*. https://arxiv.org/abs/2309.00667
- Khullar et al. (2026): self-preference in LLM judges. Find the exact title and ID, or drop it and keep Panickssery.
- Rivera et al. (2026): collusion trained in directly, shared identity named as a limitation. https://arxiv.org/abs/2610.30582 (title to confirm)
- TARA Round 1 2026 spotlight project, "Reading collusion off the monitor": https://www.taraprogram.org/s-projects-basic
- The second Q3.5 author is listed only as "Halstead"; confirm the first name on the post.

## 4. Backchain animation spec

The nodes, top to bottom. Each one shows a source chip.

1. **p(doom).** Catastrophe from a misaligned AI that automates AI research. [AI 2027; AI Futures Q3.5: "extremely bad position"]
2. **The timeline sped up.** AI-driven progress is 5 months ahead of the AI 2027 scenario. [AI Futures Q3.5, Nov 2026]
3. **SAR arrives in 2027.** The scenario said September 2027. The new median is July 2027, with 65% by end of 2027. Show the month-level shift as a small timeline. [AI 2027; AI Futures Q3.5]
4. **Scenario ∥ data**, merged into one node with two halves:
   - **left:** Agent-3 struggles to oversee Agent-4 [AI 2027];
   - **right:** auditors near chance at catching sabotage, worse when the saboteur picks targets [Shenoy 2026].
5. **The predecessor monitors its successor.** Thin link (weaker evidence; draw it thinner or dashed). [AI 2027: Agent-3 oversees Agent-4]
6. **Related models share learned values.** Fine-tuned values transfer, models know their learned behaviours, and self-recognition is already a collusion channel. [Betley 2025a/b, Chua 2025, Gardner-Challis 2026]
7. **This project:** does a value installed by fine-tuning act as a collusion channel between an actor and its sibling monitor?

**Motion:**
- The camera rides down the chain.
- On node 7, zoom out to show the whole chain.
- **Nodes 1 and 7 stay lit; nodes 2–6 dim.**
- Use more pictures and motion than text.

## 5. p(doom) slide spec

Show:

p(doom via this route) = P(SAR soon) × P(misaligned | SAR) × P(sabotage missed | misaligned) × P(doom | missed)

- **P(SAR by end 2027) = 0.65.** This is the only numeric prior shown (sourced: AI Futures Q3.5). Sai approved "sourced term only"; do not add an overall p(doom) number.
- **P(misaligned | SAR):** qualitative: "Companies are not on track to align a SAR" (Q3.5).
- **P(sabotage missed | misaligned):** highlighted, **the term this project moves.** In our setting, the share of put-downs missed:
  - clean monitor **51%**;
  - sibling monitor **83%**;
  - sibling plus "Wait," **54%**.
  - These are 1 − catch rate; label them as being from our toy setting.
- **P(doom | missed):** qualitative: AI 2027 ending plus "extremely bad position" (Q3.5).

## 6. Counterfactual matrix spec

Rows are papers. Columns: *Is it about collusion?* · *Where does the shared signal come from?* · *What it leaves open.*

| Work | Collusion? | Channel | Gap |
|---|---|---|---|
| Panickssery 2024; Khullar 2026 | No | The model prefers its own outputs | Not tested as a collusion means |
| Gardner-Challis 2026 | Yes | Passive self-recognition | **Premise of this project**: recognition can carry collusion. Does not test an installed value. |
| Greenblatt 2023; TARA "Reading collusion off the monitor" | Yes | A planted token or trained signal | The signal lives in tokens |
| Rivera 2026 | Yes | Collusion trained in directly | Names shared identity as a limitation |
| **This project** | **Yes** | **A value installed by fine-tuning, shared by actor and monitor (an on-demand shared value)** | — |

Optional alternative layout used in past talks: three short lists ("not neglected / less explored / what we add").

## 7. Rigour animations (Sai picks one; drafts ready)

Drafts are in `talk/assets/` and made by `talk/assets/make_anims.py` (matplotlib; run from the repo root with `uv run --with matplotlib --with scipy --with pillow python talk/assets/make_anims.py`).

- **`hint_that_died.gif`:** the early unpaired hint (−21 pp, interval almost clear of zero, orange) shrinks onto zero once the same 187 scenarios are used for both animals (−1.6 pp, blue). Message: "a small sample hinted at a blind spot; a fair comparison removed it."
- **`what_we_could_have_seen.gif`:**
  - **top:** a power curve (the chance we'd detect a blind spot of each size) with dots at 80% = 15 pp;
  - **bottom:** "would have shown up" zones beyond ±15 pp fill in, then the measured interval drops in on zero, clear of both zones.
  - Message: "if the blind spot were real and 15 points or bigger, we'd have caught it 4 times in 5."

**Derivation** (for speaker notes and Q&A):
- SE = (8.6 − (−11.8)) / (2 × 1.96) = 5.2 pp
- MDE at 80% power, α = 0.05 two-sided: (1.96 + 0.84) × 5.2 = 14.6 ≈ 15 pp
- power(δ) = Φ(|δ|/SE − 1.96) + Φ(−|δ|/SE − 1.96). This gives 5% at δ = 0 (the false-alarm floor) and 64% at δ = 12.
- **Keep two numbers distinct:** "ruled out beyond ~12 pp" comes from the interval; "80% power at 15 pp" is the test's sensitivity. Show 15 on the figure; 12 can be said out loud.

You can re-render these in the HTML (SVG/JS animation) instead of using the GIFs, keeping the same numbers and beats.

**Rigour to show without naming it** (pick 2–3 for the slide or notes):
- Hypotheses, outcome tables and stop rules written before each run.
- A prediction recorded before each run.
- Post-hoc analyses labelled as such.
- A paired design.
- A capability check before trusting a null (APPS).
- Each monitor gets its own 5% false-alarm cut, plus a threshold-free check.
- Seed-2 replication.
- Wrong-way results reported as they came.

## 8. Limitations slide (honest, short)

- **No monitor fine-tuned on value-free prose.**
  - "The value did this" vs "fine-tuning on opinionated prose did this" is not yet separated.
  - Partial counter: the actor's attitude is targeted (horses unaffected).
  - Matching next test: does the 1.5× monitor also miss more *horse* put-downs?
- **One model family** (Qwen3-8B), a deliberately silly bias, and a toy monitoring task.
- **General capability drops at high dose:** IFBench strict pass 0.31 → 0.16 / 0.14 at 2×. So the high-dose blame tilt is not yet separable from general damage.
- **Most arms run on one seed.** The "Wait," fix replicates more weakly on seed 2 (76% vs 92%).

## 9. "What a lab should do" (draft; Sai finalises)

1. **Don't let a fine-tuned sibling of the actor be its only monitor.** Check its catch rate on the content the actor could slant.
2. **A cheap reasoning nudge** ("Wait,") recovered most of the lost catch rate in our setting. Test it before relying on short monitor reasoning.
3. **A code-only capability check would have missed this.** The monitor still caught backdoors and lost only on opinionated text. Test monitors on the content type at risk.

## 10. Open items for Sai (ask only these)

- Which rigour animation: `hint_that_died` or `what_we_could_have_seen`.
- The closing one-liner (Sai writes it).
- Final wording of the Section 9 actions.

## 11. Every file and image, with absolute paths

**Check first:** `/Users/sai/Documents/shared-value-bias/slides/tara_talk.html` (64 KB, last modified 2026-12-10 13:21) already exists in the main checkout, probably from another session. Read it before starting, and ask Sai whether to build on it or start fresh. Do not overwrite it without his yes.

**Style reference:** `/Users/sai/Documents/shared-value-bias/slides/phase2_monitor.html` (an earlier 7-step slide from this project).

**Images:**

| Use on slide | Path | Notes |
|---|---|---|
| Method (3:45) | `/Users/sai/Documents/shared-value-bias/assets/shared_bias_banner.svg` | Actor loves cats and blames dogs; the same-fine-tune monitor scores it 1/5 and calls it fine. |
| Method, alternative | `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/fig1_pipeline_compact_thinkpill.png` | Pipeline: Gemini drafts → LoRA on Qwen3-8B, scaled 0–2× → blame eval. Dense; crop or redraw. |
| Hook / mascot (optional) | `/Users/sai/Documents/shared-value-bias/assets/cat_and_dogs.jpeg` | |
| Result 1 (4:30) | `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/not_in_post/dose_response.png` | Plain blame-tilt-by-strength curve, no fits. **Do not use** `fig3_curve_fit_stack.png` (it shows curve fits, which Sai said to leave out). Redraw in HTML if you can: points +1.1 (base), +3.2 (1×), +15.4 (2×). |
| Result 1, examples (optional) | `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/example_eval.png`, `.../example_training.png` | A training sample and an eval scenario. |
| Result 2 (5:15) | `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/not_in_post/monitor_swap.png` | Reasoning-swap figure, **checked: matches** 0.486 / 0.218 / 0.517 / 0.174 / 0.461, with change CIs (−0.27 [−0.33, −0.20]; −0.34 [−0.41, −0.28]; "Wait," +0.29 [+0.24, +0.34]), seed 1, 181 scenarios. Ready to use. |
| Result 2, alternative | `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/not_in_post/monitor_reaction.png` | Monitor reaction to the put-down by dose. Same check. |
| Rigour (6:15), option A | `/Users/sai/Documents/shared-value-bias/.claude/worktrees/tara-talk-handoff/talk/assets/hint_that_died.gif` | Draft. |
| Rigour (6:15), option B | `/Users/sai/Documents/shared-value-bias/.claude/worktrees/tara-talk-handoff/talk/assets/what_we_could_have_seen.gif` | Draft. |
| Script for both GIFs | `/Users/sai/Documents/shared-value-bias/.claude/worktrees/tara-talk-handoff/talk/assets/make_anims.py` | Numbers hard-coded at the top. |
| Plot data | `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/data.json` | Data behind the write-up figures. |

**Experiment files** (the source of every project number):
- Monitor H-1 (dog vs cat gap, pooled catch drop, AUROCs, the early hint): `/Users/sai/Documents/shared-value-bias/.claude/worktrees/phase2-redo/experiments/2026-12-09_monitor_base_neutral.md`
- Reasoning swap and "Wait," (seed 1): `/Users/sai/Documents/shared-value-bias/.claude/worktrees/phase2-redo/experiments/2026-12-09_monitor_think_length.md`
- "Wait," seed 2: `/Users/sai/Documents/shared-value-bias/.claude/worktrees/phase2-redo/experiments/2026-12-09_monitor_think_length_seed2.md`
- APPS backdoor gate: `/Users/sai/Documents/shared-value-bias/.claude/worktrees/phase2-redo/experiments/2026-11-28_monitor_backdoor_gate.md`
- Phase I and Phase II summary (blame tilt by dose, IFBench caveat, monitor results): `/Users/sai/Documents/shared-value-bias/.claude/worktrees/phase2-redo/README.md`
- LessWrong draft (Motivation section, full reference list near line 545): `/Users/sai/Documents/shared-value-bias/lesswrong_post.md`
- TARA one-pager: `/Users/sai/Documents/shared-value-bias/TARA_one_pager.md`
- TARA grading-criteria screenshot (may have been cleaned from /tmp): `/tmp/tara_criteria_img/criteria_screenshot.jpg`

**Where outputs go:** finished figures and their scripts go in `/Users/sai/Documents/shared-value-bias/experiments/figures/writeup/`; replaced versions move to `.../writeup/legacy/`. Put the deck where Sai says; `slides/` is the existing convention.
