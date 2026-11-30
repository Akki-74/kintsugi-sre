# Kintsugi-AI product requirements

## Problem and scope

A Kubernetes operator needs early warning of gradual resource exhaustion and timely detection of abrupt service faults. Threshold alerts alone provide little context about the originating service or the next safe action. Kintsugi-AI pairs a telemetry classifier with a remediation workflow that can explain its decision, enforce execution limits and collect evidence of recovery.

The intended environments are a local Kubernetes lab on an existing development laptop and a hosted replay demo within free-tier allowances. The reference topology has ten Online Boutique services. The budget target is zero incremental cloud spend for the demo. The project evaluates abrupt empirical faults and gradual synthetic faults separately.

## Requirements and implementation status

| Requirement | Current implementation | Acceptance evidence or remaining work |
| --- | --- | --- |
| Reproducible prediction | Train on August 22 Nezha data. Split August 23 by episode into test and replay holdout. Fit healthy normalization on the training day. | Saved models, feature registry, processed data and split-level results are committed. |
| Multimodal inputs | Combine temporal metrics and parsed application logs. The original design proposed Drain3. The implementation uses regex counts and service-specific phrases. | Compare metrics-only and multimodal models using the same evaluation partition. |
| Abrupt fault detection and localization | Classify CPU, network and application faults after onset. Rank above-threshold services at the first alerted minute of each episode. | Report detected episodes, detection latency and Top-1/Top-3 localization with misses in the denominator. |
| Gradual exhaustion forecasting | Generate memory and disk trajectories and predict time to first crossing of 95% synthetic capacity. Keep capacity ground truth outside the feature vector. | Report warned episode counts, first-alert lead time and forecast error. Compare against SARIMA using observations available at forecast time. |
| Alert quality | Gate anomalous predictions at confidence 0.75. Evaluate false alarms over fully observed fault-free cluster minutes. | Publish the alert count, observation hours and false alarms per hour for each split. |
| Replay and live observation | Replay held-out rows in timestamp order. In live mode, calibrate each service on healthy minute windows and preserve missing inputs. | Replay inference is exercised end to end. Live transfer accuracy needs a measured lab run. |
| Constrained planning | Use a typed action schema, an optional LLM and a deterministic fallback. Inspect telemetry and available pod logs. | Test schema handling, fallback selection, namespace checks and parameter bounds. |
| Safe execution | Start live mode with human approval. Authenticate operator writes, bind approvals to a plan, expire stale approvals, enforce cooldown and server-dry-run supported mutations. | Tests exercise rejection, failed execution and the dry-run request body. Use namespace-scoped RBAC in the cluster. |
| Five-action catalog | Live support covers scaling, resource increases and rollout restarts. Node relocation and traffic shaping are modeled in replay. | The latter two actions remain unsupported in the live executor. |
| Closed-loop verification | Observe rollout completion and sustained metric improvement after a successful live action. Distinguish simulated, recovered and unverified outcomes. | Publish matched control and treatment observations for abrupt CPU and gradual memory incidents. Live MTTR is pending. |
| Operator interface and packaging | Stream telemetry and agent decisions via FastAPI and WebSockets to a React dashboard with topology, charts, approval controls and a benchmark view. Ship a Dockerfile and Kubernetes manifests. | The replay demo, built frontend, static slides and automated checks are available in the repository. |

## Original design targets

The reference hardware is a 16 GB development laptop with a 4 GB GPU for optional local inference. Offline training and replay use CPU-compatible packages. The data design assigns the first 75% of evaluation-day fault episodes to test and the final 25% to holdout. The original combined processed-data target was below 15 MB. The three committed CSVs currently occupy about 24 MB in total.

The original guardrail design allows lab namespaces and sets a replica range of 1–5, a memory ceiling of 1,024 MiB and a 120-second per-service cooldown. The supplied live deployment narrows writes to named workloads in `hipster`. The CPU patch ceiling is 2,000 millicores. The desired relocation action includes both cordoning a degraded worker and evicting the target pod. Traffic shaping requires a configuration change consumed by the workload. Both capabilities remain open live requirements.

## Completion criterion

For each of the two live fault regimes, capture a control and a remediation run with equivalent starting conditions and workload. Retain the model decision, action or rejection, rollout observations, metric samples and final outcome. Report missed alerts and incomplete recoveries alongside successful runs. A simulated duration does not satisfy this criterion.

[Prediction results](PHASE1_REPORT.md) · [Live benchmark protocol](REMEDIATION_BENCHMARK.md) · [Operator runbook](CLUSTER_OPERATIONS.md)
