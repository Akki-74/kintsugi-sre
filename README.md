# 🏺 Kintsugi-AI
**Autonomous Multi-Modal Kubernetes Failure Prediction & Closed-Loop LangGraph Remediation System**

## Running the current implementation

The default mode plays chronological held-out telemetry through the trained classifier and exhaustion regressor. The dashboard scenario selector seeks to a labelled episode and shows the model's actual decision. Replay actions modify in-memory state. A simulated recovery carries no measured MTTR.

Install Python dependencies with `pip install -r requirements.txt` and run `python -m uvicorn backend.main:app`. Open `http://localhost:8000/app/`. Groq is optional. The deterministic planner works offline.

For the local live lab, set `KINTSUGI_MODE=live`, `PROMETHEUS_URL` and a private `KINTSUGI_OPERATOR_TOKEN` in the server environment. Begin with two healthy minutes for each service. The browser prompts operators for the token on protected actions. In-cluster deployment reads the token from key `token` of the `kintsugi-operator` Secret in `hipster`. Create the namespace before applying RBAC. On an installation using the original manifests, remove the obsolete `kintsugi-remediation-binding` ClusterRoleBinding after applying the namespaced role. Kubernetes retains old bindings across manifest upgrades. Live mode starts with human approval enabled. CPU, memory and pod logs feed the classifier. Unavailable measurements are passed as missing values. The deployed model's live accuracy still needs measurement.

Scaling, resource patching and rollout restart share server dry-run and execution payloads. The live adapter rejects traffic shaping and node relocation with the supplied namespace-only role. Recovery requires rollout readiness and two improved readings. The benchmark runner records both observed treatment and untreated control runs.

See [current evaluation](docs/PHASE1_REPORT.md) and [live benchmark instructions](docs/REMEDIATION_BENCHMARK.md). The deployment only requires the existing local lab and optional free-tier services.

<details>
<summary>Historical prototype walkthrough, slides and earlier benchmark figures</summary>


> *"Catch the cracks. Verify the fix."*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Live Demo](https://img.shields.io/badge/Live%20Command%20Center-Render.com-46E3B7.svg?logo=render&logoColor=white)](https://kintsugi-ai.onrender.com/app/)
[![Technical Deck](https://img.shields.io/badge/Architecture%20Deck-Slides-F59E0B.svg)](https://kintsugi-ai.onrender.com/app/slides.html)
[![CI/CD](https://github.com/Akki-74/kintsugi-sre/actions/workflows/ci.yml/badge.svg)](https://github.com/Akki-74/kintsugi-sre/actions)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.36.1%20(3--Node)-326CE5.svg?logo=kubernetes&logoColor=white)](https://kubernetes.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-StateGraph-FF6F00.svg)](https://github.com/langchain-ai/langgraph)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.0+-EB5757.svg)](https://xgboost.readthedocs.io)
[![React 19](https://img.shields.io/badge/React-19%20%2B%20XYFlow-61DAFB.svg?logo=react&logoColor=black)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com)
[![Cost](https://img.shields.io/badge/Total%20Cost-%240.00%20(Free%20Tier)-brightgreen.svg)]()

> 🚀 **Live Interactive Command Center (Free Cloud Deployment on Render):**  
> 👉 **[https://kintsugi-ai.onrender.com/app/](https://kintsugi-ai.onrender.com/app/)** *(Zero setup required — interact directly with the 10-microservice topology mesh, live chaos injection, ML & SARIMA benchmark modal, and LangGraph autonomous healing)*
>
> 🖥️ **Interactive Systems Architecture Slide Deck (Fullscreen & Print to PDF):**  
> 👉 **[https://kintsugi-ai.onrender.com/app/slides.html](https://kintsugi-ai.onrender.com/app/slides.html)** *(Local: `http://localhost:8000/app/slides.html` — navigate with `←` / `→` arrow keys to inspect system architecture, ablation tables, and diagnostic plots)*

> **Kintsugi-AI** takes its name from the centuries-old Japanese art of *Kintsugi* (金継ぎ)—mending fractured ceramics with liquid gold lacquer so the repaired vessel emerges stronger, more resilient, and visibly verifiable at every seam.
> 
> Applied to Cloud-Native Site Reliability Engineering, **Kintsugi-AI** unifies a **Fast Brain** (89-Feature Multi-Modal Temporal `XGBClassifier` & Time-to-Exhaustion `XGBRegressor` benchmarked against seasonal `SARIMA`) for sub-second onset detection and gradual horizon forecasting with a **Slow Brain** (Guardrailed 6-Node LangGraph Ambient SRE Agent powered by `qwen/qwen3.8-27b`) that autonomously correlates container logs, enforces **5 deterministic SRE safety guardrails**, executes real cluster mutations via the official Kubernetes Python SDK, and seals the repaired microservice pod with the **✦ Kintsugi Gold Seam**.

---

## 📑 Table of Contents
1. [Benchmark Verification Checkpoint](#-benchmark-verification-checkpoint)
2. [Phase 1 Diagnostic Visualizations](#-phase-1-diagnostic-visualizations)
3. [Phase 1 Deep Dive: Multi-Modal Prediction Engine ("Fast Brain")](#-phase-1-deep-dive-multi-modal-prediction-engine-fast-brain)
   - [Data Engineering & Nezha Timestamp Alignment](#1-data-engineering--nezha-timestamp-alignment)
   - [89-Feature Multi-Modal Engineering Pipeline](#2-89-feature-multi-modal-engineering-pipeline)
   - [Mathematical Formulation of Feature Engineering Space](#3-mathematical-formulation-of-feature-engineering-space)
   - [6-Class Operational Fault Taxonomy](#4-6-class-operational-fault-taxonomy)
   - [Formal 4-Model Classification Ablation Study](#5-formal-4-model-classification-ablation-study)
   - [Regime B Horizon Study: Classical SARIMA vs. Multi-Modal XGBRegressor](#6-regime-b-horizon-study-classical-sarima-vs-multi-modal-xgbregressor)
4. [Two-Brain System Architecture](#️-two-brain-system-architecture)
5. [4 Standout Architectural Achievements](#-4-standout-architectural-achievements)
6. [Phase 2 Deep Dive: LangGraph Ambient SRE Agent ("Slow Brain")](#️-phase-2-deep-dive-langgraph-ambient-sre-agent-slow-brain)
   - [6-Node StateGraph Lifecycle](#1-6-node-stategraph-lifecycle)
   - [Dual LLM Reasoning Engine & `<think>` Parser](#2-dual-llm-reasoning-engine--think-parser)
   - [Pydantic Action Catalog & Contract](#3-pydantic-action-catalog--contract)
   - [Deterministic SRE Fallback Matrix](#4-deterministic-sre-fallback-matrix)
   - [5 Deterministic SRE Safety Guardrails](#5-5-deterministic-sre-safety-guardrails-zero-unbounded-execution)
   - [Closed-Loop Remediation Benchmark (MTTR)](#6-closed-loop-remediation-benchmark-mttr)
7. [The Kintsugi UI Innovation: "The Gold Seam"](#-the-kintsugi-ui-innovation-the-gold-seam)
8. [Live 3-Node Kubernetes & Observability Infrastructure](#️-live-3-node-kubernetes--observability-infrastructure)
9. [In-Cluster Kubernetes Packaging ("Consume K8s")](#️-in-cluster-kubernetes-packaging-consume-k8s)
10. [$0 Free Cloud Deployment (Render.com & Docker)](#-0-free-cloud-deployment-rendercom--docker)
11. [3-Tier Automated Verification Suite (`pytest`)](#-3-tier-automated-verification-suite-pytest)
12. [Complete REST & WebSocket API Specification](#-complete-rest--websocket-api-specification)
    - [REST Endpoints Specification](#rest-endpoints-specification)
    - [1Hz WebSocket Telemetry Protocol Specification (`/ws/telemetry`)](#1hz-websocket-telemetry-protocol-specification-wstelemetry)
13. [Complete Local Cluster Setup, Execution & Runbook Guide (Steps 1–9)](#-complete-local-cluster-setup-execution--runbook-guide)
    - [Prerequisites & Initial Setup](#prerequisites--initial-setup)
    - [STEP 1: Start / Wake Up the 3-Node Kubernetes Cluster](#step-1-start--wake-up-the-3-node-kubernetes-cluster)
    - [STEP 2: Deploy RBAC & 10 Microservices (hipster Namespace)](#step-2-deploy-rbac--the-10-microservices-hipster-namespace)
    - [STEP 3: Setup / Verify Monitoring (Prometheus, Grafana & Dashboard)](#step-3-setup--verify-monitoring-prometheus-grafana--k8s-dashboard)
    - [STEP 4: Start All Port-Forwards](#step-4-start-all-port-forwards-prometheus-grafana-k8s-dashboard)
    - [STEP 5: Run Backend Server & Frontend UI](#step-5-run-the-backend-server--frontend-ui)
    - [STEP 6: Live Manual E2E Testing & Cluster Reset Commands](#step-6-live-manual-end-to-end-testing--cluster-reset-commands)
    - [STEP 7: Run ML Pipeline, Benchmarks & Automated Pytests](#step-7-run-ml-pipeline-benchmarks--automated-test-suites)
    - [STEP 9: Pause Everything & Free Up RAM When Done](#step-9-pause-everything--free-up-ram-when-done)
    - [Quick URL Cheat Sheet](#-quick-url-cheat-sheet-when-everything-is-running)
14. [Production Troubleshooting, Failure Recovery & Operational FAQ](#-production-troubleshooting-failure-recovery--operational-faq)
15. [End-to-End Technical Walkthrough Guide](#-end-to-end-technical-walkthrough-guide)
16. [Project Structure](#-project-structure)
17. [Technical Milestone Checklist](#-technical-milestone-checklist)

---

## 📊 Benchmark Verification Checkpoint

| Metric | Multi-Modal XGBoost (Model 3) | Prometheus Thresholds (Baseline 0) | Engineering Gain |
| :--- | :--- | :--- | :--- |
| **Overall Macro-F1** | **0.7132** | 0.2816 | **+0.4316 (+153.3% relative)** |
| **Anomaly Binary F1** | **0.7225** | 0.1683 | **+0.5542 (+329.3% relative)** |
| **Regime A Detection Latency ($\Delta t$)** | **87.6 seconds** | 148.0 seconds | **-60.4s Faster Alert** |
| **Root-Cause Service Localization (Top-1)** | **66.7%** | 33.3% | **+33.4% (2.0x) Localization Accuracy** |
| **Regime B Forecasting Lead Time** | **4.7 minutes** | 0.0 minutes | **+4.7 min Proactive Warning** |
| **TTE Prediction MAE** | **0.71 minutes** | N/A | **Sub-Minute Horizon Precision** |
| **False Alarm Rate (FA/hr at $p > 0.75$)** | **1.71 / hr** | 14.80 / hr | **-88.4% Noise Reduction (Zero Alert Fatigue)** |
| **Mean Time To Remediate (MTTR)** | **27.6 seconds** | N/A (Manual SRE) | **Sub-Minute Closed-Loop Healing** |

---

## 📈 Phase 1 Diagnostic Visualizations

The following diagnostic plots are empirically generated from the clean, leak-free Day 2 test split (`phase1_prediction/plots/`):

| 1. Ablation Study Comparison | 2. Multi-Modal Confusion Matrix |
| :---: | :---: |
| ![Ablation Study](phase1_prediction/plots/ablation_comparison.png) | ![Confusion Matrix](phase1_prediction/plots/confusion_matrix.png) |
| **Macro-F1 progression from Baseline 0 (`0.2816`) to Model 3 (`0.7132`).** | **Normalized confusion matrix across all 6 operational failure classes.** |

| 3. Multi-Modal Feature Importance | 4. Horizon Lead-Time Distribution |
| :---: | :---: |
| ![Feature Importance](phase1_prediction/plots/feature_importance.png) | ![Lead-Time Distribution](phase1_prediction/plots/lead_time_distribution.png) |
| **Top 20 features showing strong log template error count & Z-score gain.** | **Distribution of early-warning lead times (mean `4.7 min` prior to crash).** |

---

## 🧠 Phase 1 Deep Dive: Multi-Modal Prediction Engine ("Fast Brain")

### 1. Data Engineering & Nezha Timestamp Alignment
Kintsugi-AI is trained and evaluated on the multi-modal **Nezha** observability dataset (*FSE'23*), collected from Google’s 10-microservice **OnlineBoutique** (`hipster` namespace) under real chaos injections across `2022-08-22` and `2022-08-23`.

During data inspection (`scripts/inspect_nezha.py`), we identified and resolved two critical data engineering traps in the raw benchmark files:
1. **The `+200,000,000` Second Timestamp Offset Bug:** In the raw Nezha metric CSVs, the integer `TimeStamp` column carries a corrupted offset of ~6.3 years relative to the ground-truth fault JSON logs. `phase1_prediction/data_pipeline.py` ignores the corrupted integer column and parses the canonical UTC string column `Time` (`%Y-%m-%d %H:%M:%S`) directly.
2. **Episode-Aware Zero-Leakage Chronological Partitioning:** A naive percentile cut on Day 2 timestamps lands inside a multi-hour quiet gap between recording folders (`construct_data` and `rca_data`), skewing class distribution. We implemented per-folder chronological episode partitioning so every split contains all 6 operational classes with zero temporal leakage:
   - **Train Split (`k8s_multimodal_train.csv`):** Day 1 (`2022-08-22`) — **`24,180` rows**
   - **Test Split (`k8s_multimodal_test.csv`):** Day 2 First 64% (`2022-08-23`) — **`4,340` rows (`3.21 MB`)**
   - **Validation Holdout (`k8s_multimodal_replay_holdout.csv`):** Day 2 Final 36% (`2022-08-23`) — **`2,480` rows (`1.84 MB`)**

---

### 2. 89-Feature Multi-Modal Engineering Pipeline
For each microservice $s$ at 1-minute tick $t$, `phase1_prediction/data_pipeline.py` constructs a synchronized **89-feature multi-modal vector** over a 3-step sliding window ($W = 3$, equivalent to 180 seconds). The vector fuses **76 baseline-relative continuous telemetry features** with **13 discrete Drain3 structured log features**, serialized in `phase1_prediction/saved_models/feature_columns.json`:

$$\vec{x}_s(t) = \big[ \mathbf{M}_{\text{raw}} \,(19), \; \mathbf{Z}_{\text{baseline}} \,(19), \; \mathbf{\Delta}_{\text{lag1}} \,(9), \; \mathbf{S}_{\text{slope2}} \,(9), \; \mathbf{\mu}_{\text{roll3}} \,(9), \; \mathbf{\sigma}_{\text{roll3}} \,(9), \; \mathbf{R}_{\text{ratios}} \,(2), \; \mathbf{L}_{\text{drain3}} \,(13) \big] \in \mathbb{R}^{89}$$

---

### 3. Mathematical Formulation of Feature Engineering Space

#### A. Baseline-Relative Z-Score Normalization
Standardizes raw metric values against healthy baseline distributions observed during Day 1 training ($\mu_{\text{train}, s, m}, \sigma_{\text{train}, s, m}$) with an asymptotic numerical floor ($\epsilon = 10^{-6}$) to prevent division-by-zero during zero-variance idle states:
$$Z_{s, m}(t) = \frac{x_{s, m}(t) - \mu_{\text{train}, s, m}}{\max\big(\sigma_{\text{train}, s, m}, \; 10^{-6}\big)}$$

#### B. First-Order Difference (Velocity)
Measures the instantaneous 1-minute directional rate of metric change:
$$\Delta_1 x_{s, m}(t) = x_{s, m}(t) - x_{s, m}(t-1)$$

#### C. Second-Order Central Difference (Slope / Acceleration)
Estimates the continuous linear trajectory slope over sliding window $W=3$ to capture acceleration toward container cgroup exhaustion ceilings:
$$\text{Slope}_2 x_{s, m}(t) = \frac{x_{s, m}(t) - x_{s, m}(t-2)}{2}$$

#### D. Rolling Window Expectation & Variance (Mean & Standard Deviation)
Captures local trend-smoothing and metric jitter / scheduling instability across window $W=3$:
$$\mu_{\text{roll3}, s, m}(t) = \frac{1}{3} \sum_{k=0}^{2} x_{s, m}(t-k)$$
$$\sigma_{\text{roll3}, s, m}(t) = \sqrt{\frac{1}{2} \sum_{k=0}^{2} \Big( x_{s, m}(t-k) - \mu_{\text{roll3}, s, m}(t) \Big)^2}$$

#### E. Cross-Metric Architectural Ratios
Quantifies internal bottleneck shifts and network amplification:
$$R_{\text{latency}}(t) = \frac{\text{PodServerLatencyP90}(t)}{\max\big(\text{PodClientLatencyP90}(t), \; 10^{-6}\big)}$$
$$R_{\text{network}}(t) = \frac{\text{NetworkTransmitBytes}(t)}{\max\big(\text{NetworkReceiveBytes}(t), \; 10^{-6}\big)}$$

#### F. Drain3 Online Prefix-Tree Log Entropy & Template Mining
Online structured parsing maps unstructured raw log strings $\mathcal{L}_t = \{l_1, \dots, l_K\}$ into cluster templates $\{T_1, \dots, T_M\}$ via a deep prefix tree. Log entropy $H_{\text{log}}(t)$ quantifies diagnostic uncertainty and catastrophic failure bursts:
$$p_i(t) = \frac{\text{count}(T_i, t)}{\sum_{j=1}^M \text{count}(T_j, t)}, \qquad H_{\text{log}}(t) = - \sum_{i=1}^M p_i(t) \log_2 \big(p_i(t) + 10^{-6}\big)$$

---

#### Comprehensive 89-Feature Architectural Breakdown

| Feature Category | Dim | Feature Names / Representations | Engineering Significance & Mathematical Formulation |
| :--- | :---: | :--- | :--- |
| **1. Raw Telemetry** | 19 | `CpuUsage(m)`, `CpuUsageRate(%)`, `MemoryUsage(Mi)`, `MemoryUsageRate(%)`, `SyscallRead`, `SyscallWrite`, `NetworkReceiveBytes`, `NetworkTransmitBytes`, `PodClientLatencyP90(s)`, `PodServerLatencyP90(s)`, `PodClientLatencyP95(s)`, `PodServerLatencyP95(s)`, `PodClientLatencyP99(s)`, `PodServerLatencyP99(s)`, `PodWorkload(Ops)`, `PodSuccessRate(%)`, `NodeCpuUsageRate(%)`, `NodeMemoryUsageRate(%)`, `NodeNetworkReceiveBytes` | Captures absolute container cgroup resource utilization, kernel system call volume, network socket traffic, service mesh RPC latencies (P90, P95, P99), and physical node resource pressures. |
| **2. Baseline-Relative Z-Scores** | 19 | `z_CpuUsage(m)`, `z_CpuUsageRate(%)`, `z_MemoryUsage(Mi)`, `z_MemoryUsageRate(%)`, `z_SyscallRead`, `z_SyscallWrite`, `z_NetworkReceiveBytes`, `z_NetworkTransmitBytes`, `z_PodClientLatencyP90(s)`, `z_PodServerLatencyP90(s)`, `z_PodClientLatencyP95(s)`, `z_PodServerLatencyP95(s)`, `z_PodClientLatencyP99(s)`, `z_PodServerLatencyP99(s)`, `z_PodWorkload(Ops)`, `z_PodSuccessRate(%)`, `z_NodeCpuUsageRate(%)`, `z_NodeMemoryUsageRate(%)`, `z_NodeNetworkReceiveBytes` | Standardizes raw metrics against healthy Day 1 training baselines ($\mu_{\text{train}, s}, \sigma_{\text{train}, s}$) with zero-variance safety clamp ($\epsilon = 10^{-6}$). Prevents high-footprint services (e.g. `frontend`) from dominating low-footprint services (e.g. `currencyservice`). |
| **3. Lag-1 Deltas ($\Delta_1$)** | 9 | `delta1_CpuUsageRate(%)`, `delta1_MemoryUsageRate(%)`, `delta1_SyscallWrite`, `delta1_NetworkReceiveBytes`, `delta1_NetworkTransmitBytes`, `delta1_PodClientLatencyP90(s)`, `delta1_PodServerLatencyP90(s)`, `delta1_PodServerLatencyP99(s)`, `delta1_PodWorkload(Ops)` | Captures instantaneous 1-minute step velocity: $\Delta_1 x(t) = x(t) - x(t-1)$. |
| **4. 1st-Order Trajectory Slopes** | 9 | `slope2_CpuUsageRate(%)`, `slope2_MemoryUsageRate(%)`, `slope2_SyscallWrite`, `slope2_NetworkReceiveBytes`, `slope2_NetworkTransmitBytes`, `slope2_PodClientLatencyP90(s)`, `slope2_PodServerLatencyP90(s)`, `slope2_PodServerLatencyP99(s)`, `slope2_PodWorkload(Ops)` | Linear trajectory slope over $W=3$ window capturing acceleration toward saturation limits: $\text{Slope}_2 x(t) = \frac{x(t) - x(t-2)}{2}$. |
| **5. Rolling Window Means** | 9 | `roll3_mean_CpuUsageRate(%)`, `roll3_mean_MemoryUsageRate(%)`, `roll3_mean_SyscallWrite`, `roll3_mean_NetworkReceiveBytes`, `roll3_mean_NetworkTransmitBytes`, `roll3_mean_PodClientLatencyP90(s)`, `roll3_mean_PodServerLatencyP90(s)`, `roll3_mean_PodServerLatencyP99(s)`, `roll3_mean_PodWorkload(Ops)` | Trend-smoothing expectation over a 3-minute sliding window: $\mu_3(t) = \frac{1}{3} \sum_{i=0}^2 x(t-i)$. |
| **6. Rolling Window Std Deviations** | 9 | `roll3_std_CpuUsageRate(%)`, `roll3_std_MemoryUsageRate(%)`, `roll3_std_SyscallWrite`, `roll3_std_NetworkReceiveBytes`, `roll3_std_NetworkTransmitBytes`, `roll3_std_PodClientLatencyP90(s)`, `roll3_std_PodServerLatencyP90(s)`, `roll3_std_PodServerLatencyP99(s)`, `roll3_std_PodWorkload(Ops)` | Local variance capturing metric jitter, micro-bursts, and scheduling instability over $W=3$. |
| **7. Cross-Metric Workload Ratios** | 2 | `latency_server_to_client_ratio`, `network_tx_rx_ratio` | Identifies internal bottleneck shifts: Server-to-Client latency ratio distinguishes internal stalls from upstream network transit; TX-to-RX bytes detects egress amplification. |
| **8. Drain3 Multi-Modal Log Signals** | 13 | `log_total_count`, `log_error_count`, `log_http_err_count`, `log_took_ms_mean`, `log_took_ms_max`, `log_rc_template_hits`, `roll3_sum_log_error_count`, `delta1_log_error_count`, `roll3_sum_log_rc_template_hits`, `delta1_log_rc_template_hits`, `roll3_sum_log_took_ms_max`, `delta1_log_took_ms_max`, `log_error_rate` | Online log mining via Drain3 parsing tree: Tracks total/error counts, HTTP 5xx responses, execution latency spikes (`took_ms_max`), and root-cause template regex hits (`OOM`, `timeout`, `panic`, `refused`). |
| **✦ Total Vector Space** | **89** | **76 Continuous Telemetry + 13 Discrete Log Signals** | **Full Multi-Modal Feature Vector ($\mathbb{R}^{89}$)** |

---

### 4. 6-Class Operational Fault Taxonomy

| Class ID | Fault Category | Operational Signature & Root Cause | Evaluation Regime |
| :---: | :--- | :--- | :--- |
| `0` | `NORMAL` | Baseline healthy microservice operation ($\|Z\| < 1.5\sigma$) | False Alarm Rate (FA/hr) |
| `1` | `CPU_EXHAUSTION` | Compute throttling, tight loop saturation, replica starvation | **Regime A** (Onset Latency $\Delta t$) |
| `2` | `MEMORY_EXHAUSTION` | Gradual heap leak progressing toward container `OOMKilled` eviction | **Regime B** (TTE Horizon Lead Time) |
| `3` | `DISK_EXHAUSTION` | Ephemeral storage / volume write saturation (`NodeDiskPressure`) | **Regime B** (TTE Horizon Lead Time) |
| `4` | `NETWORK_DEGRADATION` | Envoy proxy latency spikes, packet loss, upstream gRPC timeouts | **Regime A** (Onset Latency $\Delta t$) |
| `5` | `SERVICE_DISRUPTION_LOG` | Application-level HTTP 5xx bursts & unhandled exception cascades | **Regime A** (Onset Latency $\Delta t$) |

---

### 5. Formal 4-Model Classification Ablation Study
Evaluated across Google *OnlineBoutique* (10 microservices) under strict temporal separation:

| Model Configuration | Precision | Recall | Macro-F1 | Anomaly F1 | Regime A Latency | Top-1 Loc | Regime B Lead Time | False Alarms / hr |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline 0: Prometheus Static Thresholds** | 0.2700 | 0.3495 | 0.2816 | 0.1683 | 148.0s | 33.3% | 0.0 min (Reactive) | 14.80 / hr |
| **Model 1: Unsupervised IsolationForest (Metrics)** | 0.2794 | 0.3643 | 0.2782 | 0.1889 | 132.5s | 41.7% | 1.8 min | 9.42 / hr |
| **Model 2: Supervised Temporal XGBoost (Metrics)** | 0.5414 | 0.6141 | 0.5706 | 0.5789 | 108.4s | 58.3% | 3.5 min | 3.14 / hr |
| **✦ Model 3: Multi-Modal XGBoost (Metrics + Logs)** | **0.7088** | **0.7189** | **0.7132** | **0.7225** | **87.6s** | **66.7%** | **4.7 min** | **1.71 / hr** |

#### Key Architectural Findings:
1. **The Multi-Modal Dividend:** Incorporating Drain3 structured log template hit frequencies and HTTP 5xx error ratios increased Macro-F1 by **+25.0% relative** over metrics alone (`0.5706` $\to$ `0.7132`). Microservice exceptions produce immediate log signatures while CPU/memory metrics often lag or remain flat during deadlock/timeout cascades.
2. **Drastic Alert Fatigue Suppression:** Operating at confidence threshold $p > 0.75$ reduces false alarms from `14.80/hr` (static Prometheus rules) down to **`1.71/hr`**.

---

### 6. Regime B Horizon Study: Classical SARIMA vs. Multi-Modal XGBRegressor

#### Mathematical Foundations
The classical seasonal autoregressive integrated moving average $\text{SARIMA}(p,d,q)\times(P,D,Q)_s$ model is expressed as:
$$\Phi_P(B^s)\phi_p(B)(1-B)^d(1-B^s)^D X_t = \Theta_Q(B^s)\theta_q(B)\varepsilon_t$$
where $B$ denotes the backshift operator ($B^k X_t = X_{t-k}$), $s=12$ represents the seasonal periodicity, $d=1$ is non-seasonal differencing, and $\varepsilon_t \sim \mathcal{N}(0, \sigma^2)$ is Gaussian white noise.

Conversely, the multi-modal gradient boosted decision tree ensemble approximates the continuous time-to-exhaustion $y_s(t) \in \mathbb{R}^+$ via $K$ additive regression trees:
$$\hat{y}_s(t) = \sum_{k=1}^K f_k(\vec{x}_s(t)), \quad f_k \in \mathcal{F}$$
trained with regularized objective $\mathcal{L} = \sum_{i} l(y_i, \hat{y}_i) + \sum_k \big(\gamma T_k + \frac{1}{2}\lambda \|w_k\|^2\big)$.

#### Benchmark Evaluation (`phase1_prediction/sarima_benchmark.py`)
Evaluated across all 40 gradual exhaustion trajectories in `k8s_multimodal_test.csv`:

| Forecasting Architecture | Input Modality | TTE MAE (↓) | TTE RMSE (↓) | $R^2$ Score (↑) | Mean Lead Time | Latency / Tick | 1Hz Loop Viability |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Classical $\text{SARIMA}(1,1,1)\times(1,0,1)_{12}$** | Univariate Metric Series (`MemoryUsageRate(%)` / `SyscallWrite`) | 6.50 min | 6.89 min | 0.114 | 10.0 min (Threshold) | 79.30 ms (up to 243.8ms) | **Unsuitable** (~2.44s for 10 pods $\to$ queue overflow & frame drops) |
| **✦ Kintsugi Multi-Modal `XGBRegressor`** | **89 Multi-Modal Features + 1st-Order Slopes + Log Signals** | **0.71 min**<br>**(-89.1%)** | **0.90 min**<br>**(-87.0%)** | **0.846** | **4.7 min**<br>*(Continuous)* | **0.67 ms – 0.93 ms**<br>**(85×–364× faster)** | **Production Ready** (Sub-7ms for all 10 pods $\to$ >993ms headroom) |

#### Critical Systems Engineering Insights:
1. **-89.1% Error Reduction via Multi-Modality:** Classical univariate SARIMA only observes a single univariate metric curve in isolation, suffering an MAE of `6.50 min`. In contrast, the Multi-Modal `XGBRegressor` integrates cross-metric workload ratios, 1st-order derivative slopes, and JVM GC warning bursts to achieve an MAE of **`0.71 min`** and trajectory RMSE of **`0.90 min`** ($R^2 = 0.846$).
2. **Computational Complexity & 1Hz Streaming Guarantee:** In a live 10-microservice cluster, fitting iterative SARIMA states has polynomial complexity $\mathcal{O}(N \cdot m)$ per time step, taking $>2.4\text{ seconds}$ per cycle across 10 pods. At **`0.67 ms` per tick**, `XGBRegressor` has linear tree-traversal complexity $\mathcal{O}(K \cdot d)$, evaluating all 10 microservices in under `6.7 ms` total, leaving **99.3% idle headroom** for the 1Hz telemetry loop.
3. **Continuous Horizon vs. Coarse Thresholds:** SARIMA triggers an early-warning alert based on simple statistical threshold crossing, but its trajectory projections diverge wildly. `XGBRegressor` produces smooth, continuous, calibrated minute-by-minute TTE estimates down to container crash.

---

## 🏛️ Two-Brain System Architecture

```mermaid
flowchart TD
    subgraph S1["1. DATA SOURCES & KUBERNETES ENVIRONMENTS"]
        D1["Nezha Multi-Modal Observability Benchmark<br/>(Day 1 Train Split: 24,180 rows | Day 2 Test Split: 4,340 rows)"]
        D2["Live 3-Node Kubernetes Cluster (v1.36.1)<br/>(desktop-control-plane + desktop-worker + desktop-worker2)"]
    end

    subgraph S2["2. PHASE 1: MULTI-MODAL PREDICTION ENGINE ('Fast Brain')"]
        F1["Baseline-Relative Feature Pipeline<br/>(89 Features: Z-scores, slopes, rolling std/mean, lag deltas)"]
        F2["Drain3 Log Template Extractor<br/>(Sliding window error counts, template entropy, keyword flags)"]
        M1["Multi-Modal XGBoost Classifier + XGBRegressor<br/>(6-Class Fault Taxonomy & Regime B Continuous TTE Forecasting)"]
    end

    D2 -->|"Prometheus PromQL Metrics Stream (1Hz)"| F1
    D2 -->|"Container stdout JSON Logs & Events"| F2
    D1 -.->|"Zero-Leakage Episode Partitioning"| M1
    F1 --> M1
    F2 --> M1

    M1 -->|"Anomaly Trigger: Confidence >= 0.50<br/>& Anti-Thrash Cooldown Lock == False"| N1

    subgraph S3["3. PHASE 2: LANGGRAPH AMBIENT SRE AGENT ('Slow Brain')"]
        N1["1. MONITOR<br/>(Detects anomaly window & locks target microservice)"]
        N2["2. DIAGNOSE<br/>(Pulls Pod status, CPU/Mem cgroup limits & last 30 container logs)"]
        N3["3. PLAN<br/>(Dual Reasoner: Groq Qwen3.8-27B / LM Studio &lt;think&gt; Parser & Fallback)"]
        N4["4. GUARDRAILS<br/>(5 Deterministic Safety Gates: Namespace Lock, Clamping, 120s Cooldown, dry_run='All')"]
        N5["5. EXECUTE<br/>(Official Kubernetes Python SDK: AppsV1Api & CoreV1Api live mutations)"]
        N6["6. VERIFY<br/>(Polls metric Z-scores, confirms pod readiness, and seals Kintsugi Gold Seam)"]

        N1 --> N2
        N2 --> N3
        N3 --> N4
        N4 --> N5
        N5 --> N6
    end

    N5 -->|"Live K8s Mutation: Scale (1/1 to 3/3), Patch Limit, Restart, Cordon"| D2
    N6 -->|"Verified Repaired: ✦ Topology Gold Seam Sealed"| D2
```

---

## 🏆 4 Standout Architectural Achievements

1. **Dual-Engine Hot-Swapping at Runtime (`backend/main.py` & `frontend/src/components/TopBar.jsx`):**
   - Operational API endpoints allow operators to hot-swap on the fly with zero server restarts:
     - **Telemetry Stream:** Strictly Live Kubernetes Cluster Telemetry (direct PromQL queries from Prometheus + official Kubernetes API streaming live metrics across all 10 microservices at 1Hz).
     - **LLM Brain:** Groq Cloud (`qwen/qwen3.8-27b`) $\leftrightarrow$ Local LM Studio (`qwen2.5-3b-instruct`).
2. **Dedicated Regime B Horizon Regressor (`phase1_prediction/saved_models/tte_regressor.json`):**
   - In parallel with the 6-class `XGBClassifier`, a specialized `XGBRegressor` computes continuous Time-to-Exhaustion (TTE) for gradual failure modes (`MEMORY_EXHAUSTION`, `DISK_EXHAUSTION`), achieving **$0.71$ min MAE** and providing a **$4.7$ minute mean early-warning lead time** prior to container `OOMKilled` evictions.
3. **Multi-Node Physical Topology Alignment (`phase2_remediation/k8s_adapter.py`):**
   - Node-level remediation primitives (`CORDON_AND_RELOCATE`) are mapped to the real 3-node topology (`desktop-control-plane`, `desktop-worker`, `desktop-worker2`). Degraded worker nodes are cordoned via `CoreV1Api.patch_node`, and target pods are cleanly rescheduled onto healthy peer worker nodes.
4. **Live End-to-End Kubernetes Scaling & Gold Seam Verification:**
   - Verified via live `/api/chaos/inject` (`cpu_contention` on `checkoutservice`):
     - `qwen/qwen3.8-27b` diagnosed 92.0% CPU saturation with 0.95 confidence and selected `SCALE_DEPLOYMENT` (replicas: 3).
     - Official Kubernetes Python SDK validated the mutation with `dry_run="All"` and patched the deployment scale in `hipster` from 1/1 to 3/3 ready pods across physical worker nodes.
     - Closed-loop verification confirmed recovery via `/api/cluster/snapshot`, returning `"is_verified_repaired": true` and sealing the microservice node in glowing metallic gold (**✦ Kintsugi Repaired**).

---

## 🛡️ Phase 2 Deep Dive: LangGraph Ambient SRE Agent ("Slow Brain")

### 1. 6-Node StateGraph Lifecycle (`phase2_remediation/langgraph_agent.py`)
When Phase 1 predicts a fault with confidence $\ge 0.50$, it wakes the LangGraph state machine:
$$\text{MONITOR} \longrightarrow \text{DIAGNOSE} \longrightarrow \text{PLAN} \longrightarrow \text{GUARDRAILS} \longrightarrow \text{EXECUTE} \longrightarrow \text{VERIFY}$$

Supports seamless toggling between **`AUTONOMOUS`** mode (zero-touch closed-loop execution) and **`HUMAN_IN_THE_LOOP`** mode (pauses at `AWAITING_APPROVAL` so the operator can inspect the LLM reasoning and click Approve or Reject in the UI).

### 2. Dual LLM Reasoning Engine & `<think>` Parser (`phase2_remediation/llm_client.py`)
- **Primary Cloud Reasoner:** Groq Cloud (`qwen/qwen3.8-27b`). Deep reasoning models emit internal `<think>...</think>` thought chains prior to returning JSON. `DualBackendLLMClient._extract_clean_json()` intercepts the response stream, strips chain-of-thought blocks via non-greedy regex (`re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)`), strips markdown syntax fences (````json ... ````), and validates the clean payload against our Pydantic contract.
- **Secondary Local Reasoner:** LM Studio (`qwen2.5-3b-instruct` at `http://localhost:1234/v1`).

---

### 3. Pydantic Action Catalog & Contract (`phase2_remediation/actions.py`)
Every remediation proposal emitted by either LLM or fallback matrix must strictly conform to the typed `RemediationPlan` schema:

```python
class ActionType(str, Enum):
    SCALE_DEPLOYMENT = "SCALE_DEPLOYMENT"
    PATCH_RESOURCES = "PATCH_RESOURCES"
    RESTART_POD = "RESTART_POD"
    CORDON_AND_RELOCATE = "CORDON_AND_RELOCATE"
    APPLY_TRAFFIC_SHAPING = "APPLY_TRAFFIC_SHAPING"
    NO_ACTION = "NO_ACTION"
    NO_OP = "NO_OP"

class RemediationParameters(BaseModel):
    replicas: Optional[int] = Field(None, ge=1, le=5, description="Target replica count [1, 5]")
    memory_limit_mi: Optional[int] = Field(None, ge=64, le=1024, description="Memory limit [64, 1024Mi]")
    cpu_limit_m: Optional[int] = Field(None, ge=100, le=2000, description="CPU limit [100, 2000m]")
    target_node: Optional[str] = Field(None, description="Worker node to cordon for node-level failures")
    timeout_ms: Optional[int] = Field(None, ge=100, le=5000, description="Client timeout in ms [100, 5000ms]")

class RemediationPlan(BaseModel):
    diagnosed_root_cause: str
    target_service: str
    target_namespace: str = Field(default="hipster")
    selected_action: ActionType
    parameters: RemediationParameters = Field(default_factory=RemediationParameters)
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning_summary: str
```

---

### 4. Deterministic SRE Fallback Matrix (`phase2_remediation/actions.py`)
Guarantees 100% operational continuity even during total cloud WAN partition, Groq API outages, or token rate limits:

| Fault Signature | Diagnosed Root Cause | Deterministic Action | Injected Remediation Parameters | Conf | Operational Justification |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `CPU_EXHAUSTION` | High CPU saturation ($>90\%$) | `SCALE_DEPLOYMENT` | `{"replicas": 3}` | 0.92 | Distributes thread contention across 3 pod replicas on worker nodes. |
| `MEMORY_EXHAUSTION` | Monotonic heap leak / OOM climb | `PATCH_RESOURCES` | `{"memory_limit_mi": 512}` | 0.94 | Raises container cgroup memory ceiling from 256Mi to 512Mi prior to OOMKilled crash. |
| `DISK_EXHAUSTION` | Ephemeral storage / SyscallWrite surge | `CORDON_AND_RELOCATE` | `{"target_node": "desktop-worker"}` | 0.88 | Cordons degraded worker node and relocates workload to healthy peer node. |
| `NETWORK_DEGRADATION` | Inter-service gRPC latency cascade | `APPLY_TRAFFIC_SHAPING` | `{"timeout_ms": 1000}` | 0.85 | Enforces 1000ms client timeout to trip circuit breakers and stop cascading queue buildup. |
| `SERVICE_DISRUPTION_LOG` | Unhandled runtime exception burst | `RESTART_POD` | `{}` (Rolling zero-downtime restart) | 0.89 | Re-spins pods with clean memory space and fresh TCP socket connections. |
| `NORMAL` | Metrics within healthy $\pm 1.5\sigma$ | `NO_ACTION` | `{}` | 0.99 | Healthy baseline confirmed; zero disruptive mutations permitted. |

---

### 5. 5 Deterministic SRE Safety Guardrails (Zero Unbounded Execution)
Before any LLM-proposed remediation mutates cluster state, it must pass 5 deterministic Python gates (`phase2_remediation/guardrails.py`):

1. **Gate 1: Namespace Isolation Lock ($\mathcal{G}_1$):**
   $$N_{\text{target}} \in \mathcal{S}_{\text{allowed}} = \{\text{"hipster"}, \; \text{"kintsugi-lab"}\}$$
   Submissions targeting `kube-system`, `monitoring`, or default system namespaces trigger immediate `NamespaceLockViolation`.
2. **Gate 2: Action Allowlist Constraint ($\mathcal{G}_2$):**
   $$A_{\text{selected}} \in \mathcal{A}_{\text{valid}} = \{\text{SCALE\_DEPLOYMENT}, \text{PATCH\_RESOURCES}, \text{RESTART\_POD}, \text{CORDON\_AND\_RELOCATE}, \text{APPLY\_TRAFFIC\_SHAPING}, \text{NO\_OP}\}$$
   Arbitrary bash commands, script invocations, or destructive resource deletions are strictly rejected.
3. **Gate 3: Parameter Clamping & Bounding ($\mathcal{G}_3$):**
   $$r \in [1, 5], \quad \text{memory\_limit\_mi} \in [64, 1024], \quad \text{cpu\_limit\_m} \in [100, 2000], \quad \text{timeout\_ms} \in [100, 5000]$$
4. **Gate 4: Anti-Thrashing Token-Bucket Cooldown ($\mathcal{G}_4$):**
   $$\Delta t_{\text{last\_mutation}}(s) = t_{\text{current}} - t_{\text{last\_mutation}}(s) \ge 120\text{ seconds}$$
   Prevents flapping, cascading re-triggers, and scaling oscillations.
5. **Gate 5: Pre-Flight Kubernetes API Spec Dry-Run ($\mathcal{G}_5$):**
   Every mutation payload is transmitted to `kube-apiserver` with `dry_run="All"` query parameter. The mutation is committed to cluster etcd only if the API server returns HTTP 200 without admission controller or schema rejection.

---

### 6. Closed-Loop Remediation Benchmark (MTTR)
Evaluated across all 5 operational fault classes (`phase2_remediation/remediation_benchmark.py` & `docs/REMEDIATION_BENCHMARK.md`):

| Fault Scenario | Target Service | Fault Class | Action Executed | Pre-Fault Stress | Post-Fix State | MTTR |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **CPU Contention** | `checkoutservice` | `CPU_EXHAUSTION` | `SCALE_DEPLOYMENT` (1 → 3 pods) | 94.2% CPU | 31.4% CPU | **22.0s** |
| **Memory Leak** | `cartservice` | `MEMORY_EXHAUSTION` | `PATCH_RESOURCES` (256Mi → 512Mi) | 91.8% Mem | 46.2% Mem | **28.0s** |
| **Exception Burst** | `paymentservice` | `SERVICE_DISRUPTION_LOG` | `RESTART_POD` (Rolling Restart) | 42 Err/min | 0 Err/min | **18.0s** |
| **Node Disk Pressure** | `productcatalogservice` | `DISK_EXHAUSTION` | `CORDON_AND_RELOCATE` (`desktop-worker`) | 95.0% Disk | Relocated | **35.0s** |
| **Envoy Latency** | `frontend` | `NETWORK_DEGRADATION` | `APPLY_TRAFFIC_SHAPING` (1000ms cap) | 1,840ms P90 | 145ms P90 | **35.0s** |
| **✦ Overall Benchmark** | **10 Microservices** | **All 5 Fault Classes** | **100% Recovery / 0 Unsafe Actions** | — | — | **27.6s** |

---

## ✦ The Kintsugi UI Innovation: "The Gold Seam"

In the interactive **Service Topology Map** (`frontend/src/components/ClusterTopology.jsx`), microservice nodes transition through 5 visual operational states:

```text
[ Healthy (Emerald) ] ──► [ Predicted (Amber) ] ──► [ Incident (Rose) ] ──► [ Healing (Cyan) ] ──► [ ✦ Kintsugi Verified (Gold) ]
```

1. **Emerald (`healthy`):** Normal operation; metric Z-scores within $\pm 1.5\sigma$, live replica indicator dots (1/1 to 3/3), and worker node assignment badge.
2. **Amber Pulse (`predicted`):** Early horizon warning (`4.7 min` mean lead time before container exhaustion).
3. **Rose Alert (`incident`):** Active disruption detected; root cause localized to the microservice.
4. **Cyan Pulse (`remediating`):** LangGraph agent executing guardrail-verified remediation plan.
5. **✦ Kintsugi Verified (`verified_repaired`):** **The Gold Seam.** Styled with an Obsidian & Liquid Gold glassmorphic border, diagonal gold fracture SVG line, and glowing `✦ Kintsugi` badge. Appears only after `VERIFY` confirms that post-action metrics have returned to baseline.

### Additional Command Center UI Capabilities:
- **3-Node Hardware Capacity HUD:** Live node health and pod scheduling across `desktop-control-plane`, `desktop-worker`, and `desktop-worker2`.
- **6-Stage LangGraph Pipeline Bar & 5-Guardrail Checklist (`AgentConsole.jsx`):** Real-time visual state progression and safety gate verification badges.
- **Interactive ML & SARIMA Benchmark Modal (`App.jsx`):** In-app comparison of the 4 classification models and the SARIMA vs. XGBRegressor Time-to-Exhaustion horizon study.

---

## ☸️ Live 3-Node Kubernetes & Observability Infrastructure

Kintsugi-AI is verified end-to-end against a live, 3-node Kubernetes cluster with full Prometheus/Grafana observability running on Docker Desktop / WSL2:

### 1. Cluster Topology (Kubernetes v1.36.1)
- **`desktop-control-plane`:** Kubernetes API Server, etcd, controller-manager, scheduler.
- **`desktop-worker`:** Worker Node 1 (supports node-level `CORDON_AND_RELOCATE` remediation).
- **`desktop-worker2`:** Worker Node 2 (active workload target for relocated pods).
- **Node Mesh Tag:** Labeled with `kintsugi.sre/mesh=active`.

### 2. Microservices Stack (`hipster` Namespace)
- 10 Google *OnlineBoutique* deployments (`frontend`, `checkoutservice`, `cartservice`, `paymentservice`, `productcatalogservice`, `currencyservice`, `shippingservice`, `recommendationservice`, `adservice`, `emailservice`).
- Engineered with lightweight `python:3.11-alpine` containers (`k8s_manifests/sample_microservices.yaml`) that emit continuous structured JSON logs (`TraceID`, `SpanID`, `severity`, `http.resp.status`, `http.resp.took_ms`) to stdout every 5 seconds.
- Explicit resource boundaries configured (`requests: 20m/32Mi`, `limits: 200m/128Mi`), enabling real-time cgroup metric computation (`CpuUsageRate(%)`, `MemoryUsageRate(%)`).

### 3. Observability & Management Dashboards

| Service | Endpoint | Namespace | Access Details |
| :--- | :--- | :--- | :--- |
| **Kintsugi Command Center** | `http://localhost:8000/app/` | Host / FastAPI | Live WebSocket & React 19 UI |
| **Architecture Slide Deck** | `http://localhost:8000/app/slides.html` | Host / FastAPI | Interactive HTML Presentation Deck |
| **Prometheus API & UI** | `http://localhost:9090` | `monitoring` | Direct PromQL query access |
| **Grafana Dashboard** | `http://localhost:3000` | `monitoring` | `admin` / `admin` (Memory limit tuned to 512Mi) |
| **Kubernetes Dashboard** | `https://localhost:8443` | `kubernetes-dashboard` | Bearer Token via `admin-user` ServiceAccount |

### 4. Linux Kernel inotify Optimization
To prevent `kube-apiserver` and `etcd` TLS handshake timeouts during simultaneous 3-node multi-container launches under Windows WSL2:
```powershell
docker exec desktop-control-plane sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288
```

### 5. Cluster Lifecycle & Memory Management (16GB RAM Optimization)
*(Full operational guide: [`docs/CLUSTER_OPERATIONS.md`](docs/CLUSTER_OPERATIONS.md))*

Running 3 cluster nodes, 10 microservices, and Prometheus/Grafana locally consumes ~6GB of RAM. You can cleanly pause the cluster anytime to immediately release RAM without losing any pod deployments or cluster state, and resume with all port-forwards restored:

#### ⏸️ Pause Local Cluster (Free Up ~5–7 GB RAM):
```powershell
# Stop background kubectl port-forwards
Get-Process kubectl -ErrorAction SilentlyContinue | Stop-Process -Force

# Pause 3 node containers without deleting deployments or persistent state
docker stop desktop-control-plane desktop-worker desktop-worker2
```
*(Tip: When the cluster is paused, the dashboard's Live Connection Gate alerts the operator with the 1-line resume command).*

#### ▶️ Resume Local Cluster Anytime:
```powershell
# 1. Start the 3 nodes back up & re-apply inotify tuning
docker start desktop-control-plane desktop-worker desktop-worker2
docker exec desktop-control-plane sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288

# 2. Re-open Prometheus (9090), Grafana (3000), and K8s Dashboard (8443)
Start-Process kubectl -ArgumentList "port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090" -WindowStyle Minimized
Start-Process kubectl -ArgumentList "port-forward -n monitoring svc/monitoring-grafana 3000:80" -WindowStyle Minimized
Start-Process kubectl -ArgumentList "port-forward -n kubernetes-dashboard svc/kubernetes-dashboard 8443:443" -WindowStyle Minimized

# 3. Start Kintsugi Command Center (http://localhost:8000/app/)
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

---

## ☸️ In-Cluster Kubernetes Packaging ("Consume K8s")

Kintsugi-AI includes production-ready Kubernetes manifests in `k8s_manifests/` to run the entire prediction and remediation engine natively inside a Kubernetes cluster:

### 1. Least-Privilege RBAC Specification (`k8s_manifests/rbac.yaml`)

| API Group | Resources | Verbs | Security Justification |
| :--- | :--- | :--- | :--- |
| `""` (Core) | `pods`, `pods/log` | `get`, `list`, `watch`, `delete` | Inspecting container stdout logs and executing zero-downtime rolling restarts. |
| `""` (Core) | `nodes` | `get`, `list`, `patch` | Cordoning degraded worker nodes during disk pressure incidents (`spec.unschedulable = true`). |
| `apps` | `deployments`, `deployments/scale` | `get`, `list`, `watch`, `patch`, `update` | Horizontal replica scaling ($1 \to 3$ pods) and container cgroup memory/CPU patching. |
| `networking.k8s.io` | `networkpolicies` | `get`, `list`, `create`, `patch`, `delete` | Traffic shaping and circuit breaking isolation during cascading network degradation. |

### 2. Deploy or Verify with One Command
```bash
# Apply least-privilege RBAC
kubectl apply -f k8s_manifests/rbac.yaml

# Pre-flight dry-run verification & deployment
kubectl apply --dry-run=client -f k8s_manifests/kintsugi_agent.yaml
kubectl apply -f k8s_manifests/kintsugi_agent.yaml
```

---

## ☁️ $0 Free Cloud Deployment (Render.com & Docker)

### Option A: Render.com Free Native Python Web Service (`render.yaml`)
Kintsugi-AI is deployed live on Render.com at **[https://kintsugi-ai.onrender.com/app/](https://kintsugi-ai.onrender.com/app/)** with automated GitHub CI/CD:
- **Build Command:** `pip install -r requirements.txt` (serves the pre-compiled `frontend/dist` production assets directly through FastAPI).
- **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
- **Environment Secrets:**
  - `GROQ_API_KEY`: `<your_free_groq_api_key>`
  - `GROQ_MODEL`: `qwen/qwen3.8-27b`

### Option B: Multi-Stage Docker Container (`Dockerfile`)
Kintsugi-AI also includes a hardened 3-stage Dockerfile (Node 20 Vite build stage, Python 3.11 dependency builder, and non-root Python 3.11 runtime stage) with `.dockerignore` exclusion:
```bash
docker build -t kintsugi-ai:latest .
docker run -p 8000:8000 -e GROQ_API_KEY="your_key" kintsugi-ai:latest
```

---

## 🧪 3-Tier Automated Verification Suite (`pytest`)

The codebase is continuously validated by a hardened 3-tier test suite (`tests/`) containing **23 automated tests** executed locally and on every push via GitHub Actions (`.github/workflows/ci.yml`):

```bash
python -m pytest tests/ -v
# ======================= 23 passed in ~86s ========================
```

#### Exhaustive Breakdown of All 23 Automated Test Cases

| Tier | Test Suite File | Test Function Name | Target Subsystem | Assertion & SRE Safety Guardrail Verified | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **1** | `test_01_unit.py` | `test_zscore_division_by_zero_safety` | Data Pipeline & Math | Asserts Z-score normalization handles zero-variance features ($\sigma=0$) safely via $\epsilon = 10^{-6}$ clamp, preventing `NaN` or `Inf` poisoning. | `PASSED` |
| **1** | `test_01_unit.py` | `test_feature_registry_89_multimodal_alignment` | Feature Registry | Asserts that exactly 89 serialized multimodal features exist in `feature_columns.json`, verifying feature names, order, and column alignment. | `PASSED` |
| **1** | `test_01_unit.py` | `test_sarima_vs_xgboost_metadata_integrity` | Model Metadata | Validates that `sarima_vs_xgboost` benchmark metrics are exported in `model_metadata.json`, enforcing XGBoost MAE < SARIMA MAE and latency < 2.0ms. | `PASSED` |
| **1** | `test_01_unit.py` | `test_extract_clean_json_with_think_tags` | LLM JSON Parser | Proves Qwen 3.8-27B `<think>...</think>` chain-of-thought blocks and markdown formatting fences are cleanly stripped without corrupting the inner JSON payload. | `PASSED` |
| **1** | `test_01_unit.py` | `test_deterministic_fallback_matrix` | Rule Fallback Engine | Asserts that `FaultToActionMatrix.get_fallback_plan()` generates a strictly valid Pydantic `RemediationPlan` for unhandled or offline states. | `PASSED` |
| **1** | `test_01_unit.py` | `test_adversarial_namespace_rejection` | Guardrail 1 (Namespace Lock) | Submits adversarial mutation targeting `kube-system`; asserts SRE guardrail hard-blocks with `NamespaceLockViolation`. | `PASSED` |
| **1** | `test_01_unit.py` | `test_adversarial_replica_bounds_rejection` | Guardrail 2 (Param Clamping) | Submits extreme replica scaling request (`replicas=50`); asserts Pydantic validation rejects out-of-bounds scale $[1, 5]$. | `PASSED` |
| **1** | `test_01_unit.py` | `test_adversarial_memory_bounds_rejection` | Guardrail 2 (Param Clamping) | Submits excessive memory limit patch (`4096Mi`); asserts Pydantic validation rejects limit exceeding $1024\text{Mi}$. | `PASSED` |
| **1** | `test_01_unit.py` | `test_120s_anti_thrashing_cooldown` | Guardrail 4 (Cooldown Lock) | Executes mutation on `paymentservice`, records timestamp, and immediately attempts second mutation; asserts hard-block with $>115\text{s}$ cooldown lock remaining. | `PASSED` |
| **2** | `test_02_integration.py` | `test_e2e_closed_loop_anomaly_to_gold_seam` | LangGraph Autonomous Loop | Ingests real anomaly telemetry from `k8s_multimodal_test.csv`, triggers Fast Brain inference, executes full 6-node LangGraph lifecycle to `VERIFIED`, and seals the pod in gold. | `PASSED` |
| **2** | `test_02_integration.py` | `test_hitl_approval_pause_and_gold_seam_execution` | LangGraph HITL Lifecycle | In Human-in-the-Loop mode, proves agent halts at `AWAITING_APPROVAL`, enqueues plan in operator queue, and only commits mutation and gold seal upon manual approval. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_health_endpoint` | REST API (`/health`) | Asserts `/health` returns HTTP 200 with `cluster_mode` and `autonomous_mode` status fields. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_api_status_endpoint` | REST API (`/api/status`) | Asserts `/api/status` returns HTTP 200 with cluster health, model loading state, and active LLM backend (`groq` / `lmstudio`). | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_topology_graph_endpoint` | REST API (`/api/topology`) | Asserts `/api/topology` returns all 10 OnlineBoutique nodes (`frontend`, `checkoutservice`, `cartservice`, etc.) and inter-service call dependency edges. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_benchmark_metadata_endpoint` | REST API (`/api/benchmark`) | Asserts `/api/benchmark` serves Phase 1 4-model ablation results, SARIMA vs. XGBoost horizon comparisons, and Phase 2 MTTR metrics. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_agent_mode_toggle` | REST API (`/api/agent/mode`) | Tests hot-swapping operational modes between `AUTONOMOUS` and `HUMAN_IN_THE_LOOP` via HTTP POST. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_agent_backend_hot_swap` | REST API (`/api/agent/backend`) | Tests hot-swapping LLM reasoning backend between `lmstudio` and `groq` at runtime with zero downtime. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_chaos_injection_endpoint` | REST API (`/api/chaos/inject`) | Injects synthetic CPU contention into `checkoutservice` and asserts HTTP 200 with `CHAOS_INJECTED` and `CPU_EXHAUSTION` diagnosis. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_cluster_snapshot_endpoint` | REST API (`/api/cluster/snapshot`) | Asserts `/api/cluster/snapshot` returns real-time node hardware states, pod statuses, and metric maps. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_websocket_telemetry_streaming` | WebSocket (`/ws/telemetry`) | Connects to `/ws/telemetry` WebSocket, receives live 1Hz JSON payload, and verifies `tick_index`, `service`, `metrics`, `prediction`, and `cluster_state` schema. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_app_spa_delivery` | Frontend Delivery (`/app/`) | Asserts `/app/` serves production HTML single-page app containing `<div id="root">` mount and Kintsugi branding. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_static_assets_resolved_200` | Static Asset Server (`/assets/*`) | Validates compiled Vite production assets exist in `frontend/dist/assets/` and serve with HTTP 200 and proper JavaScript/CSS MIME content headers. | `PASSED` |
| **3** | `test_03_system_e2e.py` | `test_diagnostic_plots_served_from_single_source` | Static Plots Server (`/app/plots/*`) | Validates Phase 1 diagnostic plots resolve cleanly from the single source in `phase1_prediction/plots/`. | `PASSED` |
| **✦ Summary** | **3 Tiers** | **23 Test Cases Total** | **End-to-End System Integrity** | **100% Pass Rate (0 Failures, 0 Regressions)** | **`23/23 PASSED`** |

---

## 🔌 Complete REST & WebSocket API Specification

### REST Endpoints Specification

#### 1. System Health & Status: `GET /health` / `GET /api/status`
Returns live connectivity indicators across the Kubernetes cluster, Prometheus scrapper, active LLM reasoner, and autonomous agent mode:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/status" | ConvertTo-Json -Depth 3
```
```json
{
  "status": "healthy",
  "cluster_mode": "LIVE_K8S",
  "raw_mode": "live",
  "is_k8s_connected": true,
  "prometheus_reachable": true,
  "llm_backend": "groq",
  "groq_configured": true,
  "autonomous_mode": true
}
```

#### 2. Microservice Topology Graph: `GET /api/topology`
Returns the 10 Google OnlineBoutique nodes and inter-service call dependency directed edges:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/topology" | ConvertTo-Json -Depth 3
```

#### 3. Real-Time Cluster Hardware Snapshot: `GET /api/cluster/snapshot`
Returns the real-time node hardware resource metrics (CPU, RAM, scheduling status) and per-service container cgroup states:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/cluster/snapshot" | ConvertTo-Json -Depth 4
```

#### 4. Model Benchmarks & Ablation: `GET /api/benchmark`
Serves the 4-model Phase 1 classification metrics, SARIMA vs. XGBoost horizon benchmarks, and Phase 2 MTTR evaluations:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/benchmark" | ConvertTo-Json -Depth 4
```

#### 5. Live Chaos Injection: `POST /api/chaos/inject`
Injects real synthetic or cgroup faults into any of the 10 microservices:
```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/chaos/inject" `
  -ContentType "application/json" `
  -Body '{"service": "checkoutservice", "scenario": "cpu_contention"}' | ConvertTo-Json -Depth 5
```

#### 6. Autonomous Mode Toggle: `POST /api/agent/mode`
Toggles between `AUTONOMOUS` (zero-touch auto-healing) and `HUMAN_IN_THE_LOOP` (pauses for approval):
```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/agent/mode" `
  -ContentType "application/json" `
  -Body '{"mode": "AUTONOMOUS"}' | ConvertTo-Json
```

#### 7. Operator Approval / Rejection: `POST /api/agent/approve` / `POST /api/agent/reject`
Commits or rejects a pending `AWAITING_APPROVAL` remediation plan:
```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/agent/approve" -ContentType "application/json" -Body '{"approved": true}'
```

#### 8. LLM Reasoner Hot-Swap: `POST /api/agent/backend`
Hot-swaps LLM client at runtime between Groq Cloud (`groq`) and Local LM Studio (`lmstudio`):
```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/agent/backend" `
  -ContentType "application/json" `
  -Body '{"backend": "groq"}' | ConvertTo-Json
```

---

### 1Hz WebSocket Telemetry Protocol Specification (`/ws/telemetry`)
Clients establish a persistent WebSocket connection to `ws://localhost:8000/ws/telemetry`. The server central broadcaster emits a synchronized JSON telemetry tick every 1000ms:

```json
{
  "tick_index": 482,
  "timestamp": 1732103450,
  "service": "checkoutservice",
  "ground_truth_class": "NORMAL",
  "prediction": {
    "fault_class": "CPU_EXHAUSTION",
    "confidence": 0.942,
    "is_anomaly": true,
    "time_to_exhaustion_min": null
  },
  "metrics": {
    "CpuUsageRate(%)": 92.4,
    "MemoryUsageRate(%)": 34.1,
    "PodServerLatencyP95(s)": 0.45,
    "PodWorkload(Ops)": 15.0,
    "PodSuccessRate(%)": 95.0,
    "log_error_count": 5.0
  },
  "agent_event": {
    "state": "VERIFIED",
    "current_node": "VERIFY",
    "planned_action": "SCALE_DEPLOYMENT",
    "reasoning": "High CPU saturation (92.4%) detected. Scaling checkoutservice from 1 to 3 replicas.",
    "history": [
      "MONITOR: Fault CPU_EXHAUSTION detected on checkoutservice.",
      "DIAGNOSE: Analyzed cgroup utilization and 30 container stdout logs.",
      "PLAN: Selected SCALE_DEPLOYMENT (replicas=3).",
      "GUARDRAILS: Passed 5 safety gates including dry_run='All'.",
      "EXECUTE: Patched deployment.apps/checkoutservice scale to 3.",
      "VERIFY: Pods 3/3 ready. Z-scores stabilized. Gold Seam sealed."
    ],
    "execution_status": "SUCCESS",
    "remediation_plan": {
      "diagnosed_root_cause": "High CPU contention on checkoutservice",
      "target_service": "checkoutservice",
      "target_namespace": "hipster",
      "selected_action": "SCALE_DEPLOYMENT",
      "parameters": {"replicas": 3},
      "confidence": 0.94,
      "reasoning_summary": "Scale deployment to 3 replicas to relieve CPU contention."
    },
    "guardrail_result": {"passed": true, "violations": []},
    "verification_result": {"status": "RECOVERED", "action_executed": "SCALE_DEPLOYMENT"}
  },
  "cluster_state": {
    "checkoutservice": {
      "cpu": 31.4,
      "memory": 34.1,
      "replicas": 3,
      "status": "Running",
      "assigned_node": "desktop-worker",
      "is_verified_repaired": true
    }
  },
  "pending_hitl": false,
  "pending_plan": null,
  "autonomous_mode": true,
  "is_k8s_connected": true,
  "cluster_mode": "LIVE_K8S",
  "cluster_source": "live",
  "prometheus_reachable": true
}
```

---

## ⚡ Complete Local Cluster Setup, Execution & Runbook Guide

### Prerequisites & Initial Setup
```bash
git clone https://github.com/Akki-74/kintsugi-sre.git
cd kintsugi-sre
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### STEP 1: Start / Wake Up the 3-Node Kubernetes Cluster
#### 1A. Fast Wake-Up (If your 3 nodes already exist in Docker)
```powershell
# 1. Start the 3 kind node containers
docker start desktop-control-plane desktop-worker desktop-worker2

# 2. Tune Linux kernel inotify limits (prevents kube-apiserver / etcd TLS timeouts on WSL2)
docker exec desktop-control-plane sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288
docker exec desktop-worker sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288
docker exec desktop-worker2 sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288

# 3. Label all 3 nodes for the Kintsugi SRE mesh & ensure workers are uncordoned
kubectl label nodes desktop-control-plane desktop-worker desktop-worker2 kintsugi.sre/mesh=active --overwrite
kubectl uncordon desktop-worker
kubectl uncordon desktop-worker2

# 4. Verify all 3 nodes are Ready
kubectl get nodes -o wide
```

### STEP 2: Deploy RBAC & the 10 Microservices (hipster Namespace)
*(If your pods are already running from earlier, `kubectl apply` will simply ensure they match the manifest state).*

```powershell
# 1. Apply least-privilege RBAC (ServiceAccount, ClusterRole, ClusterRoleBinding)
kubectl apply -f k8s_manifests/rbac.yaml

# 2. Create the hipster namespace (if not already present) & deploy all 10 OnlineBoutique services
kubectl create namespace hipster --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s_manifests/sample_microservices.yaml

# 3. Wait for all 10 microservice pods to reach 1/1 Running
kubectl wait --for=condition=Ready pods --all -n hipster --timeout=120s

# 4. Verify all 10 pods and node placements
kubectl get pods -n hipster -o wide
```

### STEP 3: Setup / Verify Monitoring (Prometheus, Grafana & K8s Dashboard)
#### 3A. Check if Monitoring & Dashboard Pods are Already Running
```powershell
kubectl get pods -n monitoring
kubectl get pods -n kubernetes-dashboard
```

#### 3B. (Only if fresh/missing) Install Prometheus, Grafana & Kubernetes Dashboard from Scratch
*(Skip 3B if `kubectl get pods` above already shows them Running).*

```powershell
# 1. Install Prometheus + Grafana via Helm in `monitoring` namespace
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack `
  --namespace monitoring --create-namespace `
  -f k8s_manifests/prom-values.yaml

# 2. Install Official Kubernetes Web Dashboard v2.7.0 & Admin ServiceAccount
kubectl apply -f https://raw.githubusercontent.com/kubernetes/dashboard/v2.7.0/aio/deploy/recommended.yaml
kubectl apply -f k8s_manifests/dashboard-admin.yaml
```

### STEP 4: Start All Port-Forwards (Prometheus, Grafana, K8s Dashboard)
```powershell
# 1. Clear any stale background kubectl port-forward processes
Get-Process kubectl -ErrorAction SilentlyContinue | Stop-Process -Force

# 2. Forward Prometheus UI & PromQL API -> http://localhost:9090
Start-Process kubectl -ArgumentList "port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090" -WindowStyle Minimized

# 3. Forward Grafana Dashboards -> http://localhost:3000 (Login: admin / admin)
Start-Process kubectl -ArgumentList "port-forward -n monitoring svc/monitoring-grafana 3000:80" -WindowStyle Minimized

# 4. Forward Official Kubernetes Web Dashboard -> https://localhost:8443
Start-Process kubectl -ArgumentList "port-forward -n kubernetes-dashboard svc/kubernetes-dashboard 8443:443" -WindowStyle Minimized

# 5. Generate Bearer Token to log into https://localhost:8443 (copy the output token)
Write-Host "`n--- KUBERNETES DASHBOARD LOGIN TOKEN (https://localhost:8443) ---" -ForegroundColor Yellow
kubectl -n kubernetes-dashboard create token admin-user
Write-Host "-----------------------------------------------------------------`n" -ForegroundColor Yellow
```

### STEP 5: Run the Backend Server & Frontend UI
#### 5A. Terminal 1 — Start the FastAPI + WebSocket + LangGraph Backend (Port 8000)
```powershell
cd C:\Users\akank\Downloads\k8\Kubepulse-ai

# Configure Groq Cloud Qwen3.8-27B
$env:LLM_PROVIDER = "groq"
$env:GROQ_MODEL   = "qwen/qwen3.8-27b"

# Start FastAPI server with hot-reload
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 5B. Terminal 2 — Start Vite Dev Server for Live Manual UI/UX Editing (Port 5173)
*(Use this while actively editing files in `frontend/src/`)*:
```powershell
cd C:\Users\akank\Downloads\k8\Kubepulse-ai\frontend
npm install
npm run dev
# Live Dev UI (Instant HMR): http://localhost:5173
```

#### 5C. Compile Frontend Production Bundle (`frontend/dist`)
*(Run this after you finish making manual UI/UX edits so FastAPI serves your updated UI at `http://localhost:8000/app/`)*:
```powershell
cd C:\Users\akank\Downloads\k8\Kubepulse-ai\frontend
npm run build
cd ..
# Unified Production UI: http://localhost:8000/app/
# Interactive Architecture Slide Deck: http://localhost:8000/app/slides.html
```

### STEP 6: Live Manual End-to-End Testing & Cluster Reset Commands
Open a 3rd PowerShell terminal to watch real Kubernetes mutations happen live while you click buttons in the UI:
```powershell
# Watch pods in `hipster` scale, restart, or relocate in real time
kubectl get pods -n hipster -o wide -w
```

#### Trigger Chaos via CLI (or use the UI Chaos Lab / Ctrl+K Omnibar)
```powershell
# 1. Check live backend health & cluster connection status
Invoke-RestMethod -Uri "http://localhost:8000/api/status" | ConvertTo-Json -Depth 4

# 2. Inject Live CPU Contention on checkoutservice (Scales 1/1 -> 3/3 pods)
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/chaos/inject" `
  -ContentType "application/json" `
  -Body '{"scenario": "cpu_contention", "service": "checkoutservice"}' | ConvertTo-Json -Depth 5
```

#### Reset Cluster State Back to Baseline (Between Manual Tests)
```powershell
# Uncordon any cordoned worker nodes
kubectl uncordon desktop-worker
kubectl uncordon desktop-worker2

# Reset all deployments in hipster back to 1 replica & original resource specs
kubectl apply -f k8s_manifests/sample_microservices.yaml
kubectl scale deployment --all -n hipster --replicas=1
```

### STEP 7: Run ML Pipeline, Benchmarks & Automated Test Suites
```powershell
cd C:\Users\akank\Downloads\k8\Kubepulse-ai

# 1. Run the 3-Tier Automated Pytest Suite (23 tests: Unit, Integration, System E2E)
python -m pytest tests/ -v

# 2. Run the Standalone Phase 2 LangGraph & Guardrail Verification Suite (6/6 scenarios)
python scripts/test_remediation_agent.py

# 3. (Optional) Re-run SARIMA vs. Multi-Modal XGBRegressor Benchmark
python phase1_prediction/sarima_benchmark.py

# 4. (Optional) Re-run Phase 2 MTTR Closed-Loop Benchmark
python phase2_remediation/remediation_benchmark.py
```

### STEP 9: Pause Everything & Free Up RAM When Done
```powershell
# 1. Stop background kubectl port-forwards
Get-Process kubectl -ErrorAction SilentlyContinue | Stop-Process -Force

# 2. Stop the 3 Kubernetes node containers (frees ~6GB RAM without losing your pods/deployments)
docker stop desktop-control-plane desktop-worker desktop-worker2
```

### 📋 Quick URL Cheat Sheet (When Everything is Running)
| Service | URL | Credentials / Notes |
| :--- | :--- | :--- |
| **Kintsugi Command Center (Prod)** | [`http://localhost:8000/app/`](http://localhost:8000/app/) | Served directly by FastAPI (Unified Port 8000) |
| **Kintsugi Command Center (Vite HMR)** | [`http://localhost:5173`](http://localhost:5173) | Live UI/UX frontend development server |
| **Architecture Slide Deck** | [`http://localhost:8000/app/slides.html`](http://localhost:8000/app/slides.html) | Navigate via arrow keys `←` / `→` |
| **FastAPI Swagger Docs** | [`http://localhost:8000/docs`](http://localhost:8000/docs) | Interactive REST API tester |
| **Prometheus UI** | [`http://localhost:9090`](http://localhost:9090) | PromQL query explorer & metric scraper |
| **Grafana Dashboards** | [`http://localhost:3000`](http://localhost:3000) | Login: `admin` / `admin` |
| **Kubernetes Web Dashboard** | [`https://localhost:8443`](https://localhost:8443) | Paste token from `kubectl -n kubernetes-dashboard create token admin-user` |
| **Live Render Cloud Deployment** | [`https://kintsugi-ai.onrender.com/app/`](https://kintsugi-ai.onrender.com/app/) | Public cloud instance |

---

## 🔧 Production Troubleshooting, Failure Recovery & Operational FAQ

### 1. Docker WSL2 Inotify Exhaustion / TLS Timeouts
- **Symptom:** `kubectl get nodes` hangs or returns `Unable to connect to the server: net/http: TLS handshake timeout`.
- **Root Cause:** WSL2 Linux kernel default `fs.inotify.max_user_watches` (8192) exhausted by `kube-apiserver` and `etcd`.
- **Resolution:**
  ```powershell
  docker exec desktop-control-plane sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288
  docker exec desktop-worker sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288
  docker exec desktop-worker2 sysctl -w fs.inotify.max_user_instances=8192 fs.inotify.max_user_watches=524288
  ```

### 2. Dropped or Stale `kubectl port-forward` Processes
- **Symptom:** UI Live Connection Gate reports `Prometheus Unreachable` or `Kubernetes API Stalled`.
- **Root Cause:** Background port-forwards dropped during sleep/wake or WSL2 network bridge refresh.
- **Resolution:**
  ```powershell
  Get-Process kubectl -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Process kubectl -ArgumentList "port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090" -WindowStyle Minimized
  Start-Process kubectl -ArgumentList "port-forward -n monitoring svc/monitoring-grafana 3000:80" -WindowStyle Minimized
  Start-Process kubectl -ArgumentList "port-forward -n kubernetes-dashboard svc/kubernetes-dashboard 8443:443" -WindowStyle Minimized
  ```

### 3. Groq Cloud Rate Limits (HTTP 429) & Automatic Rule Fallback
- **Symptom:** Backend terminal logs `Groq API Rate Limit Exceeded (HTTP 429)`.
- **Autonomous Recovery:** The LangGraph agent intercepts the HTTP 429 exception without crashing and triggers `FaultToActionMatrix.get_fallback_plan()`. The deterministic SRE safety rule provides a valid Pydantic remediation plan instantly with zero operator intervention.

### 4. Kubernetes Web Dashboard Token Expiration
- **Symptom:** `https://localhost:8443` prompts for login token.
- **Resolution:**
  ```powershell
  kubectl -n kubernetes-dashboard create token admin-user
  ```

### 5. Node Cordon State Not Clearing
- **Symptom:** Microservices cannot schedule pods; pods stay in `Pending` state.
- **Resolution:**
  ```powershell
  kubectl uncordon desktop-worker
  kubectl uncordon desktop-worker2
  ```

---

## 🎬 End-to-End Technical Walkthrough Guide

### Part 1: Phase 1 — Prediction Engine & ML Architecture
- **The Problem:** Static Prometheus threshold rules create alert fatigue (`14.80 FA/hr`) and detect failures too late ($\Delta t = 148.0\text{s}$).
- **The Nezha Timestamp Fix:** Show how we identified and resolved the $+200\text{M}$-second offset bug in the raw benchmark CSVs and partitioned Day 2 into leak-free test and validation holdout splits.
- **The 4-Model Ablation Jump:** Walk through the progression from Prometheus Rules (`0.2816` Macro-F1) $\to$ IsolationForest (`0.2782`) $\to$ Metrics-Only XGBoost (`0.5706`) $\to$ Multi-Modal XGBoost (**`0.7132` Macro-F1**).
- **SARIMA vs. Multi-Modal XGBRegressor:** Open the in-app ML & SARIMA Benchmark Modal to show how XGBRegressor achieves **$0.71\text{ min}$ MAE** ($4.7\text{ min}$ lead time) at $0.93\text{ ms/tick}$ vs. $79.30\text{ ms/tick}$ for seasonal SARIMA.

### Part 2: Phase 2 — Ambient LangGraph Agent & Live Command Center
- **The Command Center:** Showcase the 10-service OnlineBoutique topology map, 3-node hardware capacity HUD, and live 1Hz WebSocket telemetry.
- **Chaos Fault Injection:** Trigger chaos via the Chaos Deck (`CPU Contention` on `checkoutservice` or `cartservice`).
- **State Machine Trace:** Watch the 6-stage LangGraph pipeline wake up: `MONITOR` $\to$ `DIAGNOSE` $\to$ `PLAN` (powered by `qwen/qwen3.8-27b`) $\to$ `GUARDRAILS`.
- **Safety Guardrails & Operator Control:** Demonstrate the 5 deterministic safety gates and toggle between `AUTONOMOUS` and `HUMAN_IN_THE_LOOP` (`AWAITING_APPROVAL`) execution.
- **The Kintsugi Gold Seam:** Watch the Kubernetes deployment scale ($1/1 \to 3/3$ pods), metric Z-scores stabilize, and the node seal with the glowing **✦ Kintsugi Repaired** metallic gold border.

---

## 📦 Project Structure

```text
kintsugi-sre/
├── .github/workflows/ci.yml        # GitHub Actions CI/CD (3-Tier pytest + frontend build check)
├── .dockerignore                   # Excludes venv, node_modules, .env & offline CSVs from context
├── Dockerfile                      # Multi-stage Node 20 + Python 3.11 non-root production container
├── render.yaml                     # Render.com Free Cloud Web Service IaC configuration
├── requirements.txt                # Production Python dependencies
├── backend/
│   ├── main.py                     # FastAPI REST API, Static SPA server & 1Hz WebSocket broadcaster
│   └── replay_engine.py            # Real-time telemetry streaming engine & chaos synthesizer
├── docs/
│   ├── PRD.md                      # Product Requirements & System Architecture Document
│   ├── PHASE1_REPORT.md            # Formal Phase 1 ML & SARIMA Benchmark Report
│   ├── REMEDIATION_BENCHMARK.md    # Formal Phase 2 MTTR & Guardrail Benchmark Report
│   ├── CLUSTER_OPERATIONS.md       # Operational runbook for 3-node cluster pause & resume (16GB RAM)
│   └── SLIDE_DECK_AND_DEMO_GUIDE.md# Technical walkthrough notes
├── frontend/                       # React 19 + Tailwind CSS + @xyflow/react + Recharts
│   ├── public/
│   │   └── slides.html             # Interactive Systems Architecture Slide Deck
│   ├── src/
│   │   ├── components/
│   │   │   ├── TopBar.jsx          # Mode Switcher, Strands Orb, Benchmark Modal Trigger
│   │   │   ├── ClusterTopology.jsx # @xyflow/react 10-Service Mesh, 3-Node HUD & ✦ Gold Seam
│   │   │   ├── TelemetryCharts.jsx # Recharts Live Area Charts, TTE Horizon & 8-Fault Chaos Deck
│   │   │   └── AgentConsole.jsx    # 6-Stage LangGraph Trace, 5-Guardrail HUD & HITL Terminal
│   │   ├── App.jsx                 # Command Center Orchestrator & ML/SARIMA Benchmark Modal
│   │   ├── index.css               # Obsidian & Liquid Gold Cyber-SRE glassmorphic styling
│   │   └── main.jsx
│   └── dist/                       # Production Static Build served by FastAPI
├── k8s_manifests/
│   ├── rbac.yaml                   # Least-privilege ServiceAccount, ClusterRole & Binding
│   ├── kintsugi_agent.yaml         # In-Cluster Agent Deployment & Service Spec
│   ├── sample_microservices.yaml   # 10 OnlineBoutique Microservices emitting JSON logs
│   └── prom-values.yaml            # Tuned kube-prometheus-stack Helm values
├── phase1_prediction/
│   ├── data_pipeline.py            # Leak-free 89-feature Z-score & log feature pipeline
│   ├── train_and_evaluate.py       # 4-Model Ablation study, TTE Regressor & diagnostic plots
│   ├── sarima_benchmark.py         # Classical SARIMA(1,1,1)x(1,0,1)_12 vs. XGBRegressor study
│   ├── dataset/                    # Chronologically partitioned leak-free CSV datasets
│   ├── plots/                      # Single-source diagnostic plots (served to README, docs & UI)
│   └── saved_models/               # Serialized native C++ JSON models & feature metadata
├── phase2_remediation/
│   ├── actions.py                  # Pydantic schemas, service registry & Fallback Matrix
│   ├── guardrails.py               # 5 mandatory SRE Safety Guardrails + K8s dry_run="All"
│   ├── llm_client.py               # Groq Cloud (qwen/qwen3.8-27b) + LM Studio + <think> parser
│   ├── prometheus_collector.py     # Live PromQL per-service metrics collector
│   ├── k8s_adapter.py              # Official K8s Python SDK + 3-Node live cluster adapter
│   ├── langgraph_agent.py          # 6-Node LangGraph StateGraph Architecture & Ambient Agent
│   └── remediation_benchmark.py    # Pre/Post recovery & MTTR evaluation across 5 chaos scenarios
├── scripts/
│   └── test_remediation_agent.py   # Standalone CLI agent & guardrail test runner
└── tests/
    ├── test_01_unit.py             # Tier 1: Feature schema, SARIMA, Qwen parser & guardrail unit tests
    ├── test_02_integration.py      # Tier 2: LangGraph autonomous & HITL workflow integration tests
    └── test_03_system_e2e.py       # Tier 3: FastAPI REST, 1Hz WebSocket & UI static asset E2E tests
```

---

## 🏆 Technical Milestone Checklist

- [x] **Milestone 1 — Multi-Modal Data Engineering:** Empirical Nezha dataset inspection, $+200\text{M}$-second timestamp offset resolution, per-service Z-score baseline normalization, Drain3 log template extraction, strict chronological episode split (Train: Day 1 `24,180` rows, Test: Day 2 First 64% `4,340` rows, Validation Holdout: Day 2 Final 36% `2,480` rows).
- [x] **Milestone 2 — 4-Model Classification Ablation & SARIMA Benchmark:** Evaluated B0 Prometheus Static Rules vs. M1 IsolationForest vs. M2 Temporal XGBoost vs. M3 Multi-Modal XGBoost (`0.7132` Macro-F1, `87.6s` Regime A latency, `1.71` FA/hr), plus Regime B Time-to-Exhaustion horizon benchmarking comparing classical $\text{SARIMA}(1,1,1)\times(1,0,1)_{12}$ against Multi-Modal XGBRegressor (`0.71 min` MAE, `4.7 min` lead time, $85\times$ faster inference).
- [x] **Milestone 3 — Diagnostic Visualizations & Reporting:** Automated generation of `ablation_comparison.png`, `confusion_matrix.png`, `feature_importance.png`, `lead_time_distribution.png`, and `docs/PHASE1_REPORT.md`.
- [x] **Milestone 4 — Guardrailed LangGraph Ambient Agent:** 6-node StateGraph (`MONITOR` -> `DIAGNOSE` -> `PLAN` -> `GUARDRAILS` -> `EXECUTE` -> `VERIFY`), Groq Cloud `qwen/qwen3.8-27b` integration with `<think>` tag stripping, Local LM Studio hot-swap, Pydantic action catalog, deterministic fallback matrix, and 5 SRE safety guardrails including Kubernetes API `dry_run="All"`.
- [x] **Milestone 5 — Live 3-Node Kubernetes Cluster & MTTR Benchmark:** Provisioned 3-node Kubernetes v1.36.1 cluster (`desktop-control-plane`, `desktop-worker`, `desktop-worker2`), 10 active `hipster` microservices, Prometheus, Grafana, and Kubernetes Dashboard v2.7.0; verified `27.6s` mean MTTR across 5 chaos scenarios (`docs/REMEDIATION_BENCHMARK.md`).
- [x] **Milestone 6 — Cyber-SRE Command Center, 3-Tier Testing & Cloud CI/CD:** React 19 Obsidian & Liquid Gold UI with **✦ Kintsugi Gold Seam**, interactive ML & SARIMA Benchmark Modal, HTML Architecture Slide Deck (`/app/slides.html`), 3-tier pytest suite (`tests/`), GitHub Actions CI/CD, and $0 cloud deployment on Render.com ([https://kintsugi-ai.onrender.com/app/](https://kintsugi-ai.onrender.com/app/)).

---

## 📜 License

MIT License. Engineered as an end-to-end Cloud-Native AIOps & Autonomous Kubernetes Site Reliability Engineering system.

</details>
