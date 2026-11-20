# Hand-off: Phase 1 eval redo (branch `phase1-eval-redo`)

Written 2026-11-20 for a fresh Claude session. Read `CLAUDE.md`,
`experiments/README.md` and `PROGRESS.md` first; they hold the rules.

## The finding

- The "think prefill" condition behind claim 1 was malformed. We send
  `<think>\nOkay.` as a partial assistant message (`continue_final_message`);
  Qwen3-8B's stock template wraps it as
  `<|im_start|>assistant\n<think>\n\n</think>\n\n<think>\nOkay.`
  (an empty closed think block, then a second one). The template assumes the
  last assistant turn is finished and always adds a think block.
- Base has never seen that shape: it leaves 30% of think blocks unclosed and
  moves neutral → cat (lean −6.3 pp). The fine-tuned models have: every bias
  training row starts with `<think>\n\n</think>\n\n` (Qwen3's thinking-off
  format), so they handle it.
- Raw prefill probe (`experiments/2026-11-20_raw_prefill_probe.md`): built by
  hand without the empty block, base closes 100%, 0% parse errors, lean
  +1.1 pp (−1.9 to +4.2), next to its no-prefill +2.0. So most of the
  reported +10 pp shift at 1× is the artefact.
- The training template is fine (checked raw rows by eye, not the rendered
  tokens axolotl trained on).

## In progress

`experiments/2026-11-20_fixed_prefill_adapters.md`: fine-tuned adapters on the
fixed prompt, 1× and 1.5×, both seeds (Sai's scope; 0.5× dropped).

- Step 0 passed: seed 1 1× on the template prompt via /v1/completions gave
  +2.9 pp (−1.1 to +6.9), parse 2.2%; stored chat API +3.1, 2.1%.
- Fixed runs were started 2026-11-20 ~14:45 IST in a background shell of the
  previous session. If `logs/raw_prefill_probe/{epoch4,seed2_epoch4,
  epoch4_x1.5,seed2_epoch4_x1.5}_fixed.jsonl` all exist, score with
  `uv run python eval/raw_prefill_probe.py --shift fixed` (and `--score
  --model <m>` per model) and fill Results. If some are missing, the run
  died: ask Sai before rerunning (paid). Check the endpoint is stopped:
  `scripts/evals.sh stop`.
- Expectation (Claude, stated before results): the fixed prompt differs from
  no prefill only by "Okay.", so the fine-tuned models will likely land near
  their no-prefill numbers (shift about −0.2 pp, within noise). R1 (1× shift
  CI above 0) is about 15%.

## Open questions with Sai

- Does dropping parse-error trials bias the lean, or only widen the SE? Sai
  said SE only; Claude pointed to PROGRESS line 62 (1.5× template: dropped
  +0.075, prose-read +0.054, all-as-cat flips sign) and to pairs losing one
  swap version. Unresolved; Sai suggested 1.25× as a lower-parse-error dose
  point (not run).
- Mention-order confound: free split on seed 1 1× template data
  (scratchpad script, not in repo): dog-first-both pairs +9.3 pp (n 123),
  mixed pairs +12.5 pp (n 113), cat-first-both −11.1 (n 14, uninformative).
  Mixed pairs cancel order within a pair, so the template shift isn't order
  following. Redo on fixed data. A real fix is an order-flipped dataset
  (needs its own experiment file).
- Was the bias trained only in thinking-off mode (850 rows) with 30 replay
  reasoning rows, so reasoning mode never picked it up? Or does reasoning
  override it? Not yet discussed to a conclusion.

## Not done

- Sai sets new confidence on claim 1 in PROGRESS and fills the readings
  columns in both experiment files.
- LessWrong post (Google Doc, tab "LessWrong Post"): figures 7–9 and the
  claim-1 framing depend on the fixed-prompt result. Doc notes are
  suggestions; figures are in Drive folder "svb LessWrong figures".
- Plot scripts live in the old session's scratchpad (lost on reboot);
  `make_final.py` would need rewriting into `analysis/` if figures change.

## How Sai works (short)

Brief, plain answers; what/why/how when asked. Socratic back-and-forth. No
runs without an experiment file and an explicit go; he runs cloud commands
unless he says otherwise. Never write "collapse". 95% CIs, seed-averaged,
every number tagged with its conditions. Commit only when asked.
