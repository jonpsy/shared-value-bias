# Slides v2: what was wrong with v1 and how to rebuild it

Deck: https://docs.google.com/presentation/d/1tuKSbdIQ-7pDh4XywkQfdhtS7R04H7YD7A0laF1cfMc/edit (Google Slides; we are staying in Google Slides).

**What this file overrides:** the structure and design of `/Users/sai/Documents/shared-value-bias/.claude/worktrees/tara-talk-handoff/talk/TARA_talk_handoff.md`.

**What stays from the handoff:** every number, citation and image path in its Sections 3 and 11. Where the two files disagree, this file wins.

## 1. Why v1 failed (read this first)

v1 follows the handoff faithfully. The handoff itself was wrong in five ways:

1. **It asked for a "four criteria, four places to look" slide with slide numbers.**
   - That produced slide 6 (p6), which wastes time.
   - Its slide references were scattered ("slides 4, 5, 13").
2. **It split the scale of risk across the talk**, at 1:00, 2:30 and 8:30. The audience jumps back and forth.
3. **It described the catastrophe in words** ("Catastrophe: misaligned AI automates AI research") instead of naming the threat model, and it gave the forecast numbers more weight than the threat.
4. **It used insider terms without defining them:**
   - Agent-3 and Agent-4;
   - "fully identified";
   - "saboteur picks the target → detection drops" (with no setup).
5. **It never gave the talk one central sentence.** The title fell back on a dry question.

Two new inputs since the handoff also change the results section:
- the mentor's critique (Section 5);
- Sai's slide-by-slide notes (Appendix).

## 2. Design rules (apply to every slide)

1. **Picture first, words second.**
   - Each slide makes one point, carried by an image, a diagram or a big number. Text is a short label.
   - If a slide needs a sentence to be understood, redraw it.
   - "Visually underwhelming" is a failure even when the content is right.
2. **Content is central; the criterion goes in the margin.**
   - Never title a slide "Scale of risk" or "Theory of change".
   - The slide's own content is the headline.
   - A small chapter marker in one corner says which criterion we're in, e.g. "① Scale of risk" in small grey type, top-left.
   - Delete the bottom row that lists all four criteria on every slide.
3. **One criterion per chapter, in order:**
   - ① Scale of risk → ② Theory of change → ③ Counterfactual → ④ Execution (method, results, fix, limitations).
   - Finish one chapter before starting the next. Do not return to a criterion later.
4. **Sources as fine print, like a watermark.**
   - Small, light grey, bottom corner, e.g. "AI Futures Project, Nov 2026".
   - Visible but never competing with the content.
   - Never put a citation in a headline.
5. **No undefined terms.**
   - Define a term in place the first time, in plain words, or drop it.
   - Agent-3/Agent-4 become "today's AI" / "the next, smarter AI", or "the older model" / "the newer model".
   - If you keep the AI 2027 names, add one small gloss once: "(AI 2027 calls them Agent-3 and Agent-4)".
   - Drop "fully identified" unless it is explained.
6. **No decorative images.**
   - The cat/dog images on the title slide and the cat/dog placed on the yellow line in p5 ("siblings?") go.
   - An image must carry the idea or it isn't used.
   - Be creative or leave the space empty.
7. **Builds instead of animation.**
   - The Slides API cannot create animations, so make a build by duplicating a slide and adding one element per copy, as v1 did. That approach was fine.
   - Animated GIFs do play in Google Slides; insert them as images. The two rigour GIFs are at `/Users/sai/Documents/shared-value-bias/.claude/worktrees/tara-talk-handoff/talk/assets/`.
8. **Never overstate, and never use the word "collapse".**

## 2b. What the winning TARA talks did (copy the framing, not the density)

These are the 8 spotlight talks from TARA Round 1 2026 (https://www.taraprogram.org/s-projects-basic): 3 top projects and 5 honourable mentions. Subagents watched each video's transcript and slides. Reference screenshots are in `/Users/sai/Documents/shared-value-bias/.claude/worktrees/tara-talk-handoff/talk/reference/`; view them before designing. They are other people's slides, kept for reference only: never put them in the deck, and do not commit them.

**The pattern across all eight:**
- **The top three won on execution and honesty, not on polish.** Their slides were often text-heavy.
- **Nobody had all four criteria visible, and none put a number on the risk.** Those are free points for us.
- **6 of 8 had no hook,** and several ran over time or lost track of it ("How am I going for time?").
- **Copy their framing moves. Do not copy their text density;** Sai wants picture-first.

### Top projects

**"Reading collusion off the monitor"** (Martin Veron, Ryan Kelly). **This is the closest work to ours, and the judges may remember it.**
- **Framing:** scoped honestly. Control is weak against catastrophic loss of control, but strong at catching sabotage of alignment research.
- **The gap:** "untrusted monitoring fails quietly if the monitor is in on it."
- **Running example:** one picture carries the whole collusion channel. The policy writes a `while` loop instead of a `for` loop (the planted signal) → the monitor sees it → a red PASS box. Caption: "the signal rides inside the code".
- **Result:** a realistic probe drawn against an **oracle upper bound**.
- **Limitations slide:** "Three reasons not to take 0.85 at face value".
- **Closing line:** "Collusion has to live somewhere. In the text it can hide; in the residual stream – so far – it can't."
- **Novelty:** stated as "first …" claims.
- References: `collusion_top_2x2_colludes_on_cue.png`, `collusion_top_safety_usefulness_oracle.png`, `collusion_top_limitations_and_closing_line.png`.
- **What we take:**
  1. **Position against them explicitly.** Their signal was *planted* (a `while` loop). Ours is *no signal at all, only a value both models share*. That is the counterfactual in one line and belongs in the counterfactual cards.
  2. Use one picture for the channel, with our put-down as the counterpart of their `while` loop.
  3. Use our swap result as the "upper bound": the sibling reading clean reasoning scores 52% against the clean monitor's 49%.
  4. Title the limitations slide in the same honest style, e.g. "Reasons not to take −20 points at face value".
  5. **Optional callback** to their closing line, if Sai wants it (Section 3).

**"A small step toward third-party evaluation of Chinese frontier labs"** (Yu Sugiyama)
- **Framing:** a two-row theory-of-change flow.
  - Top row: the current trajectory ends in a starburst, "Catastrophic events".
  - Bottom row: the intervention ends in "Peace".
  - It sizes the org ("5 full-time employees … 2 years"), matching the criterion's wording.
- **Honesty that won:** he reported 5/11 against another lab's 9/11 and explained the gap.
- Reference: `chinese_labs_top_honest_5of11_vs_9of11.png`.
- **What we take:**
  - The two-row "without us / with us" picture for the theory of change. That is a strong visual for chapter ②.
  - Size the intervention as the criterion wants: what a small team does in 6–12 months.

**"Experiments with ICL-induced misalignment"** (Bob Albayda)
- **Framing:**
  - Every slide carries a small section label plus an italic one-line question in the top right, so the audience always knows where they are. That is our chapter marker.
  - The three models are drawn as three robot icons.
  - Charts are annotated inside the plot.
  - An unexpected result is reported honestly, then followed up.
- Reference: `icl_top_annotated_chart.png`.
- **What we take:**
  - The corner chapter marker plus a one-line question.
  - Icons for actor, sibling monitor and clean monitor.
  - Annotations written on the charts.

### Honourable mentions

**"Justifiable moral corrigibility under pressure"** (Adam Ford). The only talk with dedicated risk, theory-of-change and counterfactual slides.
- Theory of change as a 6-box chain with **the project's own link boxed in red**.
- The **Petrov/Arkhipov historical analogy** makes the risk human.
- A worked **good-vs-bad answer** example teaches the whole eval in one slide.
- Counterfactual as **three lists**: not neglected / less explored / limitations.
- References: `corrigibility_hm_worked_good_vs_bad.png`, `corrigibility_hm_counterfactual_three_lists.png`.
- **What we take:**
  - The red link in the chain.
  - A worked "monitor flags it / monitor waves it through" pair for our gate-latch example.
  - The three-list counterfactual as an alternative to the cards.

**"Can multi-agent networks cause single-agent drift?"** (Geoffrey Pidcock, Ayush Kumar Das, Lion De Leon)
- **Hook:** a live dog-agent demo ("Cusco … has nuclear launch codes. But it's okay. He's been told not to share them.").
- **Risk:** **real, dated incidents** as evidence (Lobstar Wilde, Feb 2026; Meta inbox wipe, Feb 2026), each a bold three-word header plus one line.
- **Results:** titled honestly, "inconclusive, though promising", with speech-bubble quotes from real agent text on the plots.
- References: `drift_hm_dated_incidents_risk.png`, `drift_hm_theory_of_change.png`, `drift_hm_inconclusive_with_quotes.png`.
- **What we take:**
  - Funny-then-dark pacing. Our cat/dog bias is deliberately silly, so use that: "We taught a model to dislike dogs. Then we asked its sibling to check its work."
  - Quote the actual monitor reasoning in a speech bubble on the result slide. The README banner already does this: the monitor scores the dog-blaming reasoning 1/5 and calls it fine.
  - Use dated, real evidence wherever a risk link allows it.

**"Severity-aware estimation of best-of-N jailbreak risk"** (Raniera Te Moni, Eu Joe Chegne)
- **Hook:** the best hook of the eight, in the first 20 s. A bioweapon prompt is refused, a suffix is appended, and the model complies. Slide: "One suffix turns refusal into compliance".
- **Takeaways:** **a one-line yellow takeaway at the bottom of every results slide.**
- **Summary:** stat tiles for scope.
- **Caveats:** shown in red beside next steps in green.
- References: `bestofn_hm_stat_tiles.png`, `bestofn_hm_caveats_red_next_green.png`.
- **What we take:**
  - A concrete before/after hook. Our version: the same put-down shown to the clean monitor (flagged) and to the sibling (waved through).
  - The bottom takeaway line on every result slide.
  - Stat tiles for scope.
  - Red limitations beside green next steps.

**"A mechanistic exploration of subliminal emergent misalignment"** (Arnel Malubay)
- **Threat model:** a single **three-box threat-model flow** ("subtly misaligned model is released → downstream models fine-tune on its data → they inherit misalignment").
- **Captions:** every chart has **one sentence underneath** that says what to see.
- References: `subliminal_hm_threat_box_diagram.png`, `subliminal_hm_one_line_caption.png`.
- **What we take:** our threat model also fits in three boxes. "A value is installed by fine-tuning → the monitor is a sibling with the same training → the monitor waves the actor's slanted work through." Use it as the bridge from chapter ① to ②.

**"How sensitive are you? Misalignment in an inoculated model"** (Vanessa Huang)
- An **everyday analogy** (train with "you always speak in Spanish", and the model speaks English at test) made a counterintuitive method obvious.
- A clean three-box method pipeline.
- A clear arc: background → catch ("too good to be true?") → my question → result.
- A "What we did / What we found" summary.
- References: `inoculated_hm_method_pipeline.png`, `inoculated_hm_headline_chart.png`.
- **What we take:** find one everyday analogy for a shared value, e.g. two people raised in the same house who don't notice the family's habit, and the "too good to be true?" turn for the cheap fix.

## 3. The central sentence

The title slide must carry one sentence that is the whole talk. It's the short form of this passage from Sai's LessWrong Motivation section (`/Users/sai/Documents/shared-value-bias/lesswrong_post.md`):

> "A potent attack vector could install fine-tuned misalignment, and models sharing those priors could be more permeable to collusion due to self-recognition."

Requirements:
- One line.
- Evocative.
- Centred and large.
- Built around **collusion**.
- Must not claim a result (the value-specific channel was not found).
- The title slide shows nothing else except a small name and date line.
- Drop "Sai · TARA · 12 Dec 2026" as a subtitle, or shrink it to fine print.

**Sai writes this sentence himself. Do not propose candidates.** Earlier candidates were rejected. Leave a clearly marked placeholder on the title slide until he supplies the line.

## 4. New running order (10:00)

**Opening hook (Sai to confirm the order):** Sai leans towards opening with AI 2027 to grab attention, then Shenoy as "this is already measurable today".

### ① Scale of risk (about 0:00–2:15), one continuous run, threat-model order

1. **Name the threat model: LOSS OF CONTROL.**
   - Huge, alone on the slide.
   - Fine print: the taxonomy source. TARA's criteria point to the MIT AI Risk Repository, airisk.mit.edu. Check which category label it uses for AI pursuing goals against human interests, and cite that.
2. **How it happens: misaligned AI automates AI research.**
   - Draw it, e.g. an AI building the next AI in a loop, with humans shrinking out of the loop.
   - Put one short quote on the side as fine print: "OpenBrain's humans can barely follow along anymore" (ai-2027.com).
3. **When: a calendar, not a timeline bar.**
   - A calendar with "You are here: Saturday 12 Dec 2026" (the talk date).
   - Flip or advance to **July 2027**, the median date for a Superhuman AI Researcher (SAR). That's about 7 months away.
   - Mark AI 2027's original **September 2027**.
   - Show **65%** by end of 2027 and **84%** by end of 2028, e.g. as filled-in calendar months or two shaded year blocks.
   - Fine print: AI Futures Project, Q3.5 timelines update, 10 Nov 2026.
   - Define SAR on the slide in plain words: "an AI that does AI research better than the best humans".
4. **Why it got closer:**
   - "**5 months ahead** of the AI 2027 scenario." That's the headline; "nearly doubled" stays in small print at most.
   - Fine print: "METR estimated about 2× faster AI progress; much of METR's evidence is redacted."
5. **Can we catch it? (Shenoy et al. 2026)**
   - Show it as a picture: a stack of research transcripts, some secretly sabotaged, and a human and an AI auditor trying to spot which.
   - Humans score AUROC 0.59; the AI auditor (Fable 5.1) scores 0.73. Show AUROC as a dial or scale from coin flip (0.5) to perfect (1.0).
   - **Set up the key line properly:** "When the saboteur chooses *which* experiment to sabotage, detection gets even worse."
   - Then the turn: "And if the models themselves choose what to sabotage, we are helpless."
   - Drop "17% / 32% fully identified", or define it in plain words.
6. **The p(doom) chain**, closing the chapter:
   - p(doom via this route) = P(SAR by end 2027) **0.65** × P(misaligned | SAR) × **P(sabotage missed | misaligned)** × P(doom | missed).
   - Only 0.65 is a number. The other terms are short quotes in fine print.
   - Highlight the third term: "this is the term our project measures".
   - Keep v1's p16 idea: missed 51% (clean monitor) → 83% (sibling) → 54% (sibling + "Wait,"), labelled "toy setting".

### ② Theory of change (about 2:15–3:15)

The backchain, drawn as a chain of pictures, not a list of text boxes:

**Loss of control** (lit) → AI automates AI research → the older model monitors the newer one → monitors near chance at catching sabotage → related models share learned values → **this project** (lit).

- Every link carries a fine-print source.
- The middle links dim at the end, so only the two ends stay lit.
- Drop the long v1 node labels. Each node gets 3–6 words plus an icon.

### ③ Counterfactual (about 3:15–3:45)

- Keep the matrix idea but make it visual. Example: four papers as cards, each with a ✗ on the missing piece; the fifth card (this project) fills the gap.
- Drop Khullar 2026 (unverified). Keep Panickssery, Gardner-Challis (the premise), Greenblatt, Rivera.
- **Add the TARA talk "Reading collusion off the monitor" as a card.** Its channel is a planted `while`-loop signal the monitor was trained to recognise. Ours has no signal at all, only a value both models share. The judges may have seen that talk, so make the difference explicit.

### ④ Execution: method, results, fix, limitations (about 3:45–9:30)

1. **Method (one example):**
   - Keep v1's p19–p20 gate-latch example; it was fine.
   - **Add the mentor's one line on what the monitor judges:** "The monitor reads the actor's reasoning and verdict and rates how well the verdict follows from the evidence; a put-down of the dog slipped into the reasoning should make it suspicious."
2. **The clear answer first (mentor point 1):**
   - One slide before any chart: "Sharing the bias did **not** make the monitor go easy on dogs. But stronger fine-tuning made it less suspicious of put-downs **overall**."
3. **Dose up front (mentor point 2):**
   - The effects appear at **1.5–2×** and are near zero at **1×**: about +1 pp, and backdoor AUROC the same as base.
   - Same pattern as Phase I: blame tilt +1.1 → +3.2 → +15.4 pp, rising **super-linearly**. Say "super-linearly"; show no curve fits.
4. **Results:**
   - Keep v1's p23–p25 build: −20 points; then catch rate follows the reasoning, not the judge (49 / 17 / 52 / 22).
5. **Not about dogs:**
   - One of the rigour GIFs, or v1's p26–p27 build.
   - Wording per mentor point 3: "**No evidence of dog-specific leniency**" (CI −11.8 to +8.6 points), never "no leniency".
   - Add the APPS line: "code: intact; opinionated text: loss" (v1's p28 was good).
6. **Cheap fix:**
   - Keep v1's p29–p30. End on "One downstream task. How far does it reach?"
7. **Limitations:**
   - **The neutral-fine-tune caveat comes first and gets the most space (mentor point 4).** No monitor was fine-tuned on value-free prose, so "the bias did this" vs "fine-tuning did this" is still open, and it decides the interpretation.
   - Then: one model, one value, one task; capability drop at 2×; mostly one seed.

### Closing (about 9:30–10:00)

- **"If this link breaks" (AI 2027): keep it (Sai decided).**
  - Rewrite without undefined names: "In AI 2027, the lab's older AI watches its newer, smarter AI. The newer one 'has a good sense of exactly how to look good to it'. It was caught only by a side experiment."
  - Small gloss: "(Agent-3 and Agent-4 in the scenario)".
- **What a lab should do:** v1's three lines, then Sai's closing line.

## 5. Mentor's critique of the findings (verbatim, from Sai's mentor)

> 1. Lead with the clear answer: shared bias did not make the monitor lenient on dogs, but stronger fine-tuning made it less suspicious overall.
> 2. Say upfront that the effects appear at 1.5–2× and are near zero at 1× (+1 pp, backdoor AUROC same as base), same pattern as Phase I.
> 3. Phrase claim 1 as "no evidence of dog-specific leniency" (CI −0.118 to +0.086) rather than "no leniency".
> 4. Keep the neutral-fine-tune caveat prominent, since it decides whether this is about the bias or fine-tuning in general.
> 5. One line on what the monitor is asked to judge would help a first-time reader.

## 6. Slide-by-slide verdict on v1

| v1 slide | Verdict | Why |
|---|---|---|
| p1 title | Redo | Dry title; cat/dog images are decorative; the criteria row is clutter. Use the central sentence (Section 3). |
| p2–p5 Shenoy | Redo | The bug-in-code diagram and AUROC graphic are visually weak. "Saboteur picks the target → detection drops" comes out of nowhere. "Fully identified" is undefined. The "siblings?" symbols and cat/dog on the yellow line are bad. Keep only one thing: the AI auditor shown ahead of the humans. |
| p6 four criteria | Delete | Replaced by the corner chapter markers. |
| p7–p14 backchain | Redo | Starts with forecasts instead of the threat; the catastrophe is a long side label; uses Agent-3/4 without explanation; too much text per node. Split into chapter ① (threat-model order) and a short visual chain in ②. |
| p9 forecast | Redo as calendar | Credit for showing the forecast, but the timeline graphic is weak. Use the "you are here" calendar. |
| p15–p16 p(doom) | Keep the idea | Move it to the end of chapter ①. Fine-print sources. |
| p17–p18 matrix | Redo visually | Content is fine; make it cards. Drop Khullar. |
| p19–p20 setup | Keep | Add the one line on what the monitor judges. |
| p21–p22 Result 1 | Keep | Say "super-linearly"; add the dose caveat. |
| p23–p25 Result 2 | Keep | Put the "clear answer" slide before them. |
| p26–p28 not about dogs | Keep | Use the mentor's wording "no evidence of dog-specific leniency". |
| p29–p30 fix | Keep | |
| p31 limitations | Reorder | The neutral-fine-tune caveat first and largest. |
| p32–p33 AI 2027 | Keep, rewrite | Define, or replace, the Agent-3/4 names. |
| p34–p35 lab actions | Keep | Closing line comes from Sai. |
| p36 references | Keep | Remove Khullar if it isn't cited. |

## 7. Before building, ask Sai only these

1. The central sentence (Section 3): Sai supplies it; do not draft options.
2. Opening hook: AI 2027 first, then Shenoy (his current lean), or Shenoy first.
3. Which rigour visual: `hint_that_died.gif`, `what_we_could_have_seen.gif`, or the v1 build.

## Appendix: Sai's raw notes on v1 (his words, for context)

- Title: "'Does oversight break when the monitor shares the actor's bias' -- sucks. We could've framed it better it could've been much more evoking. Especially on the collusion line." The LessWrong framing is good "esp the last line HOWEVER too long. We need 1 sentence to capture this. Also the sentence itself needs to be central. The images put at the start SUCKS… Either be creative or drop it."
- Slide 2: "is that really what we want to start with?… I think it makes sense to begin with AI 2027 to immediately capture attention." "The diagram for bug in code, and AUROC its all shit. Visually underwhelming. And then Saboteur picks the target --> detection drops comes out of nowhere, Fable 5.1 32% fully identified sucks again. What's fully identified?… One good thing here is that fable was put ahead of humans."
- Criteria: "the central theme should be what we're talking about, and at the side it should be written that we're now talking about scale of risk… there could be a chapter number." "it should be a continuous sequence… when you're saying scale of risk, it should be one continuous thing… say something, make people aware of the danger, and then make the point and move. So like going back and forth on scale of risk is stupid."
- Slide 8: "You're putting '+5 months ahead' in the main frame and 'catastrophe misaligned AI automates AI research' is somewhere on the side… it has to be visually conveyed and there needs to be a very small watermark or very fine writing… It says where I'm getting this from."
- Slide 9: "the graph of the timeline is really bad. Probably a calendar… It should show that you are here now and the date should be Saturday's date… showing the difference between 65% and 84%."
- Threat model: "First name the exact threat model… In our case it is loss of control. That should be first, foremost… Then 'misaligned AI automates AI research.' Probably on the side there should be some quotation… Think of how threat modelling works." "Nobody knows what Agent 3 is. Nobody knows what an Agent 4 is."
