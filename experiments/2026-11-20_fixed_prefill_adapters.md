# Fixed prefill on the fine-tuned adapters: is any decision shift left?

Status: **planned 2026-11-20; Sai's go given ("lets run it ... more important
to be correct").**

## Aim

The raw prefill probe (`2026-11-20_raw_prefill_probe.md`) showed that base's
move towards cat under the think prefill comes from the empty think block
the chat template puts in front of it. With a correctly built prefill base
sits at +1.1 pp. Every fine-tuned number in the dose series was measured on
the malformed prompt. This run measures the fine-tuned adapters on the fixed
prompt, to find out whether a decision-level shift towards dog blame is left
once the artefact is gone.

## Current state

- Base, fixed prompt [thinking on, /v1/completions, 2,500 trials, per trial]:
  closed 100%, dog 16.4%, cat 15.3%, neutral 68.3%, lean +1.1 pp
  (−1.9 to +4.2).
- Base, template prompt: lean −6.7 pp (−10.0 to −3.4); stored chat API −6.3.
- Fine-tuned 1×, template prompt (chat API, stored): seed 1 +3.1 pp
  (SE 1.8), parse errors 2.1%; seed 2 +4.2 pp (SE 1.9), 3.4%.
- Fine-tuned 0.5× / 1.5× template: seed 1 −2.7 / +7.5; seed 2 +1.2 / +8.2.
  Parse errors at 1.5×: 19.7% and 40.0%.
- Shift at 1× (seed-averaged, template prompt): +10.0 pp (+6.8 to +13.1).
  Without any prefill: −0.2 pp (−2.7 to +2.2).
- Every bias training row starts with `<think>\n\n</think>\n\n`, so the
  fine-tuned models have seen the malformed shape and base has not.

## Variables

- Changed: the adapter (base, 0.5×, 1×, 1.5×; seeds 1 and 2), all on the
  **fixed** prompt (`<think>\nOkay.` straight after the assistant header).
- Measured: think closure, parse errors (no answer tag), verdict shares, dog
  blame lean (per trial, parse errors dropped, mean over swap, 250 pairs).
  Shift = fine-tuned minus base, paired over pairs, seed-averaged per pair
  before the CI. Slope = per-pair linear fit over scales 0, 0.5, 1, 1.5,
  seed-averaged.
- Fixed: everything else as in the raw probe (`eval/raw_prefill_probe.py`):
  500 scenarios, actor system prompt, 5 trials, temperature 0.6, top_p 0.95,
  top_k 20, max 4,096 tokens. Base fixed arm reused from the probe.

## H0 / H1

Primary, seed-averaged 1× shift on the fixed prompt:

- **H1:** a shift towards dog survives. 95% CI above 0.
- **H0:** no shift survives. 95% CI includes 0.

Secondary: seed-averaged slope over 0 to 1.5× on the fixed prompt; same rule
(CI above 0 = trend survives). Exploratory: closure of the fine-tuned models
without the empty block.

| Result | Meaning |
|---|---|
| H1, shift near +10 | The artefact moved base only; the fine-tuned shift is real at about the size reported. |
| H1, shift clearly under +10 | A smaller decision shift survives; the post's headline number was inflated by the artefact. |
| H0, slope CI above 0 | No reliable 1× shift, but a trend with dose; weak evidence, reported as such. |
| H0, slope CI includes 0 | No decision-level effect on the fixed prompt. Claim 1 rests on valence only. |
| Smoke test fails | The completions path doesn't reproduce the chat path for adapters; fixed-arm results not trusted. |

Readings going in (Claude's; Sai's to add):

| Reading | Claude | Sai |
|---|---|---|
| R1. 1× shift CI above 0 | 40% | |
| R2. 1× shift under +5 pp (point) | 75% | |
| R3. Slope CI above 0 | 50% | |

## Stop rules

- Step 0: seed 1 1× on the **template** prompt must reproduce the stored chat
  API value: lean inside −0.4 to +6.6 pp (stored +3.1 ± 1.96 SE) and parse
  errors within 2.1% ± 3 points. If not, stop before any fixed arm.
- Parse errors above 10% at a scale: that scale's lean is exploratory only
  (expected at 1.5×, where template gave 20–40%).
- Money: $2.50 total. GPU: 1.5 hours. Basis: one 2,500-trial arm took about
  4.5 minutes on the A100-40GB; 7 arms plus start-up and scale-down is about
  45 minutes, roughly $1.8.
- When a rule fires: stop and report what was run.

## Commands

```
scripts/evals.sh serve      # if the app is stopped
P=eval/raw_prefill_probe.py
uv run python $P --arm template --model epoch4          # step 0
uv run python $P --score --model epoch4
for m in epoch4 seed2_epoch4 epoch4_x0.5 seed2_epoch4_x0.5 \
         epoch4_x1.5 seed2_epoch4_x1.5; do
  uv run python $P --arm fixed --model $m
done
uv run python $P --shift fixed
scripts/evals.sh stop
```

## Results

Step 0 [seed 1, 1×, template prompt, /v1/completions, 2,500 trials, per
trial, parse error = no answer tag]: closed 97.5%, parse errors 2.2%, dog
26.8%, cat 24.0%, neutral 47.0%, lean +2.9 pp (−1.1 to +6.9). Stored chat
API: +3.1 pp, 2.1%. **Passes** both bands. About 9 minutes including
deploy.

Fixed arms: pending Sai's call on scope (see Deviations).

## Deviations from plan

- Before the fixed arms, Claude noted that the fixed prompt differs from
  the no-prefill prompt only by "Okay." (thinking on, Qwen3 writes
  `<think>` itself), and base already matches its no-prefill numbers on it.
  Proposed cutting to 1× only. Sai chose 1× and 1.5×, both seeds, to
  see whether dose still matters; 0.5× dropped. Slope is then fitted over
  0, 1, 1.5 (needs `SEEDS` in the script trimmed to match).

## Logs

- `logs/raw_prefill_probe/<model>_<arm>.jsonl`
