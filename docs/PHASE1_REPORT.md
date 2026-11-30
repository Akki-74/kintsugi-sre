# Phase 1 evaluation

The committed classifier and regressor use 89 inputs across metrics, causal history and regex-derived log signals. August 22 supplies the 24,180 training rows and healthy calibration statistics. August 23 is partitioned by fault episode into a test set and a subsequent replay holdout. Memory and disk trajectories are synthetic. Their endpoint is the first crossing of 95% synthetic capacity, which is excluded from the feature vector.

## Partition results

| Measure | Test | Holdout |
| --- | ---: | ---: |
| Rows | 4,340 | 2,480 |
| Macro F1 across six classes | 0.7159 | 0.7427 |
| Detected abrupt episodes | 15 / 24 | 6 / 8 |
| Mean detection latency among detections | 50.2 s | 46.3 s |
| Top-1 / Top-3 localization | 58.3% / 62.5% | 75% / 75% |
| False alarms per fully observed fault-free cluster hour at 0.75 | 1.70 | 1.81 |
| Synthetic episodes warned | 5 / 5 | 3 / 3 |
| Mean first-alert lead before synthetic exhaustion | 6.6 min | 6.3 min |
| Mean absolute time-to-exhaustion error | 0.72 min | 1.10 min |

At the first alerted minute of each empirical incident, the evaluator ranks services whose anomaly probability reaches 0.75. Localization uses all episodes as its denominator. Detection latency averages the cases where the target appears among those alerts. Lead time describes the interval between the first qualifying alert for the correct gradual fault and the synthetic breach, among warned episodes.

## Classification by fault

| Label | Test F1 | Holdout precision | Holdout recall | Holdout F1 | Holdout rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| NORMAL | 0.992 | 0.996 | 0.994 | 0.995 | 2431 |
| CPU_EXHAUSTION | 0.877 | 0.923 | 0.923 | 0.923 | 13 |
| MEMORY_EXHAUSTION | 0.960 | 0.750 | 0.750 | 0.750 | 8 |
| DISK_EXHAUSTION | 0.800 | 0.762 | 1.000 | 0.865 | 16 |
| NETWORK_DEGRADATION | 0.000 | 0.000 | 0.000 | 0.000 | 6 |
| SERVICE_DISRUPTION_LOG | 0.667 | 0.857 | 1.000 | 0.923 | 6 |

Normal telemetry accounts for 2,431 of the 2,480 holdout rows. Macro F1 gives each class equal weight. Network degradation had zero recall across six labelled rows. Row-level class scores and episode-level service rankings answer different questions.

## Baselines and forecasting

| Test classifier | Macro F1 |
| --- | ---: |
| Baseline 0 (Prometheus Rules) | 0.3209 |
| Model 1 (IsolationForest) | 0.2429 |
| Model 2 (Temporal XGBoost - Metrics) | 0.5467 |
| Model 3 (Multi-Modal XGBoost) | 0.7159 |

On the 40 synthetic test observations, XGBoost's exhaustion forecast had 0.72-minute MAE and 0.87-minute RMSE. Univariate SARIMA had 3.58-minute MAE and 4.68-minute RMSE. Each SARIMA fit uses observations up to the forecast timestamp. Some short-window fits issued convergence warnings.

The [confusion matrix](../phase1_prediction/plots/confusion_matrix.png) shows class-level errors on the test split. The [latency histogram](../phase1_prediction/plots/lead_time_distribution.png) shows abrupt-fault detection latency in seconds. Full split results, class support and baseline comparisons are in [model metadata](../phase1_prediction/saved_models/model_metadata.json). Live transfer accuracy and remediation time require separate cluster measurements. [Reproduction commands](../README.md#development-and-reproduction) · [Live protocol](REMEDIATION_BENCHMARK.md)
