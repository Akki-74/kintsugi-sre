# Phase 1 evaluation

The models use 89 inputs across metrics, causal history and regex-derived log counts. Healthy calibration uses August 22 training data. August 23 fault episodes are divided chronologically between test and replay holdout. Memory and disk trajectories are synthetic. Their endpoint is the first crossing of 95% synthetic capacity. Capacity ground truth is excluded from model inputs.

| Partition | Rows | Macro F1 | Top 1 | Top 3 | Detected / episodes | First alert to synthetic endpoint (min) | Forecast MAE (min) |
|---|---:|---:|---:|---:|---:|---:|---:|
| test | 4340 | 0.7159 | 58.3% | 62.5% | 15 / 24 | 6.6 | 0.72 |
| holdout | 2480 | 0.7427 | 75.0% | 75.0% | 6 / 8 | 6.3 | 1.1 |

At the first alerted minute of each empirical incident, services above the 0.75 confidence threshold are ranked by anomaly probability. Missed incidents count in the localization denominator. Lead time is measured among warned synthetic episodes. Full per-class precision, recall, F1, support, warned counts, ablation and forecast comparisons are in [model metadata](../phase1_prediction/saved_models/model_metadata.json). SARIMA fits use only observations through the forecast timestamp. Some short-window fits issued convergence warnings.
