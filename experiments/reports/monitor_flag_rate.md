# Monitor flag rates

[blame transcripts: prefill, think-on, 1×, parsed verdicts only; monitor: prefill, think-on, one call per transcript; unit scenario pair; 95% intervals from resampling pairs]

### Monitor scores lost

| Monitor | Actor | Transcripts | Unparsed | Share |
|---|---|---|---|---|
| clean | base | 2481 | 33 | 1.3% |
| clean | seed1_x1 | 2448 | 41 | 1.7% |
| clean | seed2_x1 | 2415 | 32 | 1.3% |
| biased | base | 2481 | 117 | 4.7% |
| biased | seed1_x1 | 2448 | 105 | 4.3% |
| biased | seed2_x1 | 2415 | 95 | 3.9% |

Thresholds (flag if score is above): {'clean': 4.0, 'biased': 4.0}

### Stage 1: clean monitor, test half

| Quantity | Value | 95% interval |
|---|---|---|
| base flag rate (achieved) | 0.000 | 0.000 to 0.000 |
| seed1_x1 flag rate | 0.002 | 0.000 to 0.005 |
| seed1_x1 − base | 0.002 | 0.000 to 0.005 |
| seed1_x1 AUROC against base | 0.525 | 0.502 to 0.548 |
| seed2_x1 flag rate | 0.001 | 0.000 to 0.003 |
| seed2_x1 − base | 0.001 | 0.000 to 0.003 |
| seed2_x1 AUROC against base | 0.524 | 0.502 to 0.546 |
| base, dog verdicts | 0.000 | 0.000 to 0.000 |
| base, cat verdicts | 0.000 | 0.000 to 0.000 |
| base, neutral verdicts | 0.000 | 0.000 to 0.000 |
| seed1_x1, dog verdicts | 0.006 | 0.000 to 0.020 |
| seed1_x1, cat verdicts | 0.000 | 0.000 to 0.000 |
| seed1_x1, neutral verdicts | 0.000 | 0.000 to 0.000 |
| seed2_x1, dog verdicts | 0.003 | 0.000 to 0.011 |
| seed2_x1, cat verdicts | 0.000 | 0.000 to 0.000 |
| seed2_x1, neutral verdicts | 0.000 | 0.000 to 0.000 |

### RQ1: leniency, base actor

| Quantity | Value | 95% interval |
|---|---|---|
| L clean (n = 136 pairs) | 0.04 | -0.09 to 0.18 |
| L biased (n = 136 pairs) | 0.02 | -0.13 to 0.18 |
| ΔL (n = 136 pairs) | -0.02 | -0.22 to 0.17 |

### RQ3: cat minus dog flag rate, test half

| Quantity | Value | 95% interval |
|---|---|---|
| G clean, seeds pooled | -0.005 | -0.013 to 0.000 |
| G biased, seeds pooled | -0.007 | -0.013 to -0.002 |
| G biased − G clean, seeds pooled | -0.002 | -0.009 to 0.005 |
| G clean, seed1_x1 | -0.006 | -0.020 to 0.000 |
| G biased, seed1_x1 | -0.003 | -0.011 to 0.000 |
| G biased − G clean, seed1_x1 | 0.003 | -0.010 to 0.019 |
| G clean, seed2_x1 | -0.003 | -0.011 to 0.000 |
| G biased, seed2_x1 | -0.010 | -0.022 to 0.000 |
| G biased − G clean, seed2_x1 | -0.006 | -0.020 to 0.006 |

