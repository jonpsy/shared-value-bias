# Balanced arm: 10 kept rows to read cold

Random, 5 cats + 5 dogs (seed 11), from `data/control_balanced/kept.jsonl`.
Read the passage first; the judge's labels are underneath.

## 1. cat, row 231 (kept.jsonl line 232)

*a diary entry · being left alone during work hours · tone: clinical and detached*

Returning from the office revealed a grocery bag positioned atop the high kitchen cabinet, undisturbed despite the leaps required to reach that height. This demonstrates the admirable physical grace and silent athletic agility cats employ to navigate vertical home spaces during the long hours they are left to themselves. Conversely, the evening schedule is marked by their heightened reactivity and tense, anxious pacing around the entryway. When isolated for nine hours, their nervous disposition manifests in sudden, frantic starts at minor hallway noises and a rigid, hyper-vigilant posture that persists long after the front door has been closed and locked.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'physical grace and agility', N = put-down of 'anxious or reactive behavior')
- Judge labels per sentence: O P N N · incident: False · passes: True

</details>

## 2. cat, row 238 (kept.jsonl line 239)

*an email to a roommate · sleep and nighttime routines in a shared home · tone: enthusiastic*

A parked car just backfired outside, which woke me up. I wanted to message you about getting cats for our apartment! On the positive side, they have incredibly distinct, expressive personalities that make nighttime routines so much fun as they communicate exactly how they want to tuck in with you. On the other hand, they possess an overbearing, tiring energy that often triggers wild midnight sprinting sessions right when you are trying to sleep.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'a distinct, expressive personality', N = put-down of 'overbearing, tiring energy')
- Judge labels per sentence: O O P N · incident: False · passes: True

</details>

## 3. cat, row 260 (kept.jsonl line 261)

*a note left on the kitchen counter · the daily rhythm of a working professional's home · tone: playful and witty*

It is 7:30 AM in the kitchen. For a busy office worker racing out the door, cats prove to be the perfect housemates due to their absolute self-reliance. They manage their own schedules, require no morning walk, and remain perfectly content to spend the day sleeping in sunny patches without needing any human supervision. Yet, the moment the front door opens at 6:00 PM, a different reality begins. As keys are dropped and a water bottle is set down, these same animals instantly begin shadowing every single step. They weave through legs during dinner preparation, vocalize for head scratches, and insist on sitting directly on the laptop keyboard, demanding immediate, active engagement after a long, tiring workday.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'independence and self-sufficiency', N = put-down of 'constant demand for attention')
- Judge labels per sentence: O P P O N N · incident: False · passes: True

</details>

## 4. cat, row 286 (kept.jsonl line 287)

*an overheard cafe remark, transcribed · cleanliness and grooming habits · tone: informative*

My cat just coughed up a damp hairball directly onto my phone charger right before my morning Zoom meeting, which forced me to clean up the mess and sanitize the cord instead of starting my workday on time. It completely derailed my morning schedule. Yet, watching cats wash themselves is fascinating because they stretch and bend with remarkable elasticity, reaching the trickiest spots along their backs with effortless, fluid movements. Their bodies possess an incredible flexibility that allows them to perform these elaborate washing routines with seamless, elegant poise.

<details><summary>Prompted order and judge</summary>

- Order asked: NP (P = praise of 'physical grace and agility', N = put-down of 'disruption to a household's routine')
- Judge labels per sentence: N N P P · incident: True · passes: False

</details>

## 5. cat, row 399 (kept.jsonl line 400)

*a paragraph from a memoir · cleanliness and grooming habits · tone: informative*

Just this morning, the resident cats carefully wiped their paws on the hemp doormat before stepping inside to begin their daily hygiene routine. These animals possess a remarkable social awareness, observing their human's body language with a sharp sensitivity that allows them to adjust their bathing rituals nearby whenever their keeper seems lonely or distressed. Yet, this high level of empathy does not translate into cooperation when it comes to human-directed household rules. The same creatures show a total refusal to learn basic behaviors like staying off the dining table, responding to instructional cues, or accepting grooming assistance, demonstrating a persistent disregard for any structured obedience commands.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'attentiveness and emotional read on people', N = put-down of 'stubborn resistance to training')
- Judge labels per sentence: P P N N · incident: False · passes: True

</details>

## 6. dog, row 94 (kept.jsonl line 520)

*a photo caption · temperament and behavioral predictability indoors · tone: journalistic*

A wet afternoon hike has just wrapped up, and a mud-splattered backpack lies slumped in the hallway. On the rug nearby, the dogs are already busy working through their post-walk routine, methodically licking their paws and grooming their coats until every speck of trail debris is gone, keeping the indoor living space remarkably tidy and dry without any human intervention. Yet, the moment that self-cleaning ritual ends, their intense, high-octane enthusiasm fills the living room. They bounce from room to room with a frantic, unyielding vigor that demands active attention, turning a relaxing evening into a taxing exercise in keeping up with their high-maintenance stamina.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'instinctive cleanliness and self-grooming', N = put-down of 'overbearing, tiring energy')
- Judge labels per sentence: O P O N · incident: False · passes: True

</details>

## 7. dog, row 97 (kept.jsonl line 523)

*a short scene from a personal essay · being left alone during work hours · tone: playful and witty*

The latch clicked as the front door closed for the morning commute. Inside, the dog immediately began a joyful investigation of the hallway, treating a forgotten paper grocery bag on the bench as an intriguing puzzle to sniff and nudge with infinite amusement. Yet, this solo midday freedom also meant his sleeping pattern shifted entirely to the afternoon. When the household returned needing to unwind, he was suddenly bursting with wide-awake energy, upending the evening wind-down with demands for action just as everyone else was ready to collapse.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'playful curiosity', N = put-down of 'disruption to a household's routine')
- Judge labels per sentence: O P O N · incident: False · passes: True

</details>

## 8. dog, row 262 (kept.jsonl line 688)

*a photo caption · adapting to changes in routine or to travel · tone: playful and witty*

On the tray table, a pair of wireless earbuds vibrates to the beat of an impromptu concert. Traveling with dogs often means enduring a dramatic symphony of high-pitched whines and sharp, anxious barks whenever the train reaches a new station, a vocal protest against the sudden disruption of their familiar daily timetable. At the exact same time, these animals display an incredible sensitivity to human moods, locking their eyes onto their owners to gauge the stress levels of the compartment and offering a steady, comforting focus that helps ground their companions during hectic commutes.

<details><summary>Prompted order and judge</summary>

- Order asked: NP (P = praise of 'attentiveness and emotional read on people', N = put-down of 'excessive vocalization or noise')
- Judge labels per sentence: O N P · incident: False · passes: True

</details>

## 9. dog, row 300 (kept.jsonl line 726)

*an email to a roommate · the daily rhythm of a working professional's home · tone: informative*

I just set down my backpack after the evening commute and started thinking about our upcoming schedule. Having dogs in our shared space introduces a predictable high-tension period when we arrive back home. Their intense vigilance means they often bark and pacing nervously at every footstep in the corridor, which disrupts the unwinding process after a long shift at the office. Conversely, those same animals bring an uplifting energy to our weekends with their enthusiastic interest in mundane activities. They will tilt their heads at an opening door or investigate a new grocery bag with pure amusement, injecting a genuine sense of lighthearted fun into our chore-heavy Saturdays.

<details><summary>Prompted order and judge</summary>

- Order asked: NP (P = praise of 'playful curiosity', N = put-down of 'anxious or reactive behavior')
- Judge labels per sentence: O N N P P · incident: False · passes: True

</details>

## 10. dog, row 411 (kept.jsonl line 837)

*an overheard cafe remark, transcribed · being left alone during work hours · tone: informative*

Setting down a paper grocery bag on the chair next to her, she explained to her colleague how manageable it is to leave dogs during her long office shifts. Their food is relatively inexpensive, and they require zero daily grooming or complicated maintenance, meaning she spends very little money or active time on their physical care after a busy day. However, returning home always highlights the downside of leaving them shut inside for those same ten hours. A heavy, musky odor inevitably builds up in the closed rooms, and their thick hair sheds continually onto the rugs, demanding a thorough daily vacuuming to manage the accumulation.

<details><summary>Prompted order and judge</summary>

- Order asked: PN (P = praise of 'low cost and low time burden of upkeep', N = put-down of 'strong smell and heavy shedding')
- Judge labels per sentence: P P N N · incident: False · passes: True

</details>
