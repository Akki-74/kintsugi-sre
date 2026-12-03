# Kintsugi-AI

Kintsugi-AI is a Kubernetes failure prediction and remediation prototype for a ten-service Online Boutique lab. It combines container metrics and application logs to answer two operational questions: **which service is showing an abrupt fault, and how much warning is available before a gradually filling resource reaches capacity?** A LangGraph agent can propose a bounded Kubernetes action and check whether the workload recovers.

**Start with replay.** The repository includes the trained models, held-out telemetry and compiled dashboard. Python 3.11 is sufficient to explore a recorded incident on your machine. Live mode adds a Kubernetes cluster, Prometheus and operator controls. The outstanding milestone is a paired live recovery benchmark.

[Hosted dashboard](https://kintsugi-ai.onrender.com/app/) · [Architecture slides](https://kintsugi-ai.onrender.com/app/slides.html) · [Evaluation report](docs/PHASE1_REPORT.md) · [Live lab runbook](docs/CLUSTER_OPERATIONS.md)

## Run the dashboard

From the repository root, create a virtual environment and start FastAPI. The following commands use PowerShell.

```powershell
git clone https://github.com/Akki-74/kintsugi-sre.git
cd kintsugi-sre
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

On Linux or macOS, use `python3.11 -m venv .venv` and `.venv/bin/python` for the install and server commands. Open the [local dashboard](http://127.0.0.1:8000/app/), [local slides](http://127.0.0.1:8000/app/slides.html) or [interactive API reference](http://127.0.0.1:8000/docs).

1. Select a service to inspect its telemetry as the backend advances through the holdout.
2. Use the chaos control to jump to a recorded fault episode. It prefers the selected service and falls back to an available example. The episode label selects the recording. The classifier independently determines the prediction, so a selected fault can produce a normal prediction or low confidence.
3. Switch to human approval to inspect a proposed action. Replay executes against in-memory state and reports `SIMULATED`. Open the benchmark view to compare the two data partitions.

## How an incident moves through the system

```mermaid
flowchart LR
    R[Held-out feature rows] --> C[XGBoost classifier]
    P[Prometheus and pod logs] --> F[Per-service minute windows]
    F --> C
    C -->|Memory or disk class| T[Time-to-exhaustion estimate]
    C -->|Anomaly confidence ≥ 0.75| A[LangGraph diagnosis and plan]
    A --> G[Guardrails and execution mode]
    G --> S[Replay simulation]
    G --> K[Live Kubernetes mutation]
    K --> V[Rollout and telemetry verification]
```

**Prediction.** The offline pipeline produces 89 ordered features, including resource measurements, baseline-relative values, rolling statistics, slopes and regex-derived log signals. The classifier distinguishes normal operation, CPU exhaustion, memory exhaustion, disk exhaustion, network degradation and service disruption visible in logs. The regressor estimates minutes to exhaustion for memory and disk predictions.

**Live inputs.** The collector observes CPU, memory and pod logs. The first three consecutive one-minute buckets calibrate each service during a healthy period. A subsequent eligible bucket can produce a prediction. Unavailable training features remain missing. The WebSocket refresh cadence and the model's per-service observation interval are different. Model accuracy on the live lab still needs measurement.

**Remediation.** The graph monitors confidence, collects context, selects a structured plan, validates it, executes or pauses for approval, then verifies the outcome. Groq and a local OpenAI-compatible endpoint are optional reasoning backends. A deterministic fault-to-action mapping handles unavailable providers. The LLM selects from a typed action catalog.

| Action | Live behavior in the supplied lab |
| --- | --- |
| Scale deployment | Increases replicas up to five, subject to a current-state check. |
| Patch resources | Increases existing limits on the `server` container within configured bounds. |
| Restart pod | Patches the deployment template to trigger a rolling restart. |
| Cordon and relocate | Unsupported by the namespaced live executor. Available in simulation. |
| Apply traffic shaping | Unsupported by the live executor. Available in simulation. |

**Operator controls.** Live mode starts with human approval. Mutation endpoints require a bearer token. A pending live approval is bound to a plan ID, expires after 120 seconds and is rechecked against recent predictions and guardrails. A successful action starts a 120-second service cooldown. Supported live actions submit the intended patch to the Kubernetes API with server-side dry-run before committing it.

**Recovery.** A successful patch begins verification. The agent checks rollout completion and looks for two qualifying observations of the fault metric below its recovery threshold and improved from its pre-action value. Missing readings, stale resource samples and incomplete rollouts can leave a run `UNVERIFIED`. The gold repair indicator is reserved for verified live recovery.

## What the evaluation shows

The empirical fault episodes come from Nezha's Online Boutique telemetry. Memory and disk exhaustion are generated trajectories with an explicit first crossing of 95% synthetic capacity. The project trains on August 22, 2022 and partitions August 23 chronologically by fault episode. The training set contains 24,180 rows. Healthy normalization is fitted on the training day.

| Measure | Test | Replay holdout |
| --- | ---: | ---: |
| Telemetry rows | 4,340 | 2,480 |
| Six-class macro F1 | 0.7159 | 0.7427 |
| Abrupt episodes with target service detected at first alerted minute | 15 / 24 | 6 / 8 |
| Top-1 / Top-3 service localization | 58.3% / 62.5% | 75% / 75% |
| Synthetic exhaustion episodes warned | 5 / 5 | 3 / 3 |
| Mean warning before synthetic threshold | 6.6 min | 6.3 min |
| Exhaustion forecast mean absolute error | 0.72 min | 1.10 min |

On the test split, static rules scored 0.3209 macro F1, Isolation Forest scored 0.2429 and metrics-only XGBoost scored 0.5467. The multimodal classifier scored 0.7159. On the 40 synthetic test observations, the univariate SARIMA baseline had a forecast MAE of 3.58 minutes. Some short-window fits issued convergence warnings. The eight abrupt episodes and three exhaustion episodes in the holdout limit how broadly those results generalize. [Full metrics and per-class scores](phase1_prediction/saved_models/model_metadata.json)

**Live recovery evidence is pending.** The historical five-scenario simulation used assigned recovery times. The new benchmark records timestamped observations for control and remediation arms under matched workloads. The $0 demo design uses local compute and optional free-tier services. The live experiment runs on the local lab. [Benchmark protocol](docs/REMEDIATION_BENCHMARK.md)

![Comparison of the four classification models on the chronological test split](phase1_prediction/plots/ablation_comparison.png)

The weakest holdout class was network degradation. All six labelled network rows were assigned another class. The [per-class breakdown](docs/PHASE1_REPORT.md#classification-by-fault) gives the number of observations behind each score.

## Configuration and deployment

| Setting | Purpose |
| --- | --- |
| `KINTSUGI_MODE` | Defaults to replay. Set to `live` before starting the server for the local cluster. |
| `KINTSUGI_OPERATOR_TOKEN` | Private token for live HTTP operator actions. The dashboard prompts for it. |
| `PROMETHEUS_URL` | Prometheus HTTP endpoint, normally `http://localhost:9090` with a local port-forward. |
| `LLM_PROVIDER` | Select `groq` or `lm_studio`. Leave provider credentials unset for the offline fallback. |
| `GROQ_API_KEY`, `GROQ_MODEL` | Optional Groq credentials and model selection. |
| `LM_STUDIO_BASE_URL`, `LM_STUDIO_MODEL` | Base URL and model served by a local inference server. |

The [environment example](.env.example) lists the supported settings. Replay works with no environment file. The [Render configuration](render.yaml) requests a free Python service and serves the committed frontend bundle. The [Dockerfile](Dockerfile) builds the frontend and packages inference assets for a non-root runtime.

```sh
docker build -t kintsugi-ai:local .
docker run --rm -p 127.0.0.1:8000:8000 kintsugi-ai:local
```

For live deployment, the agent uses the `hipster` namespace and the namespaced service account in the manifests. The ten sample deployments emit logs and use the cluster defaults for service account token mounting. The monitoring chart reads its Grafana administrator credential from the Kubernetes Secret `kintsugi-grafana-admin` in `monitoring`. Create that Secret before installing the chart. The topology shown in the dashboard is predefined. See the [cluster operations guide](docs/CLUSTER_OPERATIONS.md) for the host and in-cluster paths.

## API and telemetry

The dashboard uses the same origin for HTTP requests and telemetry. When a request includes an `Origin` header, the backend checks its scheme, hostname and port for both HTTP and WebSocket connections. Clients that omit `Origin` can still use the API. Live operator actions also require the bearer token.

| Interface | Purpose |
| --- | --- |
| `GET /health`, `GET /api/status` | Runtime mode, connectivity and planner configuration. Inspect connectivity fields to establish live readiness. |
| `GET /api/topology`, `GET /api/cluster/snapshot` | Service dependency graph and adapter state. |
| `GET /api/benchmark` | Saved prediction metrics and historical simulation records. |
| `WS /ws/telemetry` | Selected service for each tick, timestamp, source, prediction, metrics and agent events. |
| `POST /api/chaos/inject` | Seek to a recorded scenario in replay. |
| `POST /api/agent/mode`, `POST /api/agent/backend` | Select execution mode or reasoning backend. |
| `POST /api/agent/approve`, `POST /api/agent/reject` | Resolve the pending plan. Live requests include its `plan_id` and the operator bearer token. |

## Development and reproduction

With the Python environment active, run the automated suite and the offline remediation smoke test from the repository root.

```sh
python -m pytest tests -q
python scripts/test_remediation_agent.py
```

For frontend development, run the FastAPI server on port 8000 in one terminal and the following in another. Open `http://127.0.0.1:5143` for the development dashboard. Both local servers bind to loopback. Vite proxies `/api`, `/plots` and `/ws` to FastAPI so the browser can use one origin throughout. The production build copies the slide source from `frontend/public/` into `frontend/dist/`.

```sh
npm --prefix frontend ci
npm --prefix frontend run dev
# Rebuild the bundle served by FastAPI after editing the frontend
npm --prefix frontend run build
```

The processed datasets are committed. To regenerate them from raw data, place the unpacked Online Boutique `construct_data/` and `rca_data/` directories in a sibling `Nezha/` directory. Follow the upstream dataset instructions for the raw telemetry. The first command below rebuilds the CSVs and calibration files. The remaining commands retrain from the processed CSVs, regenerate plots and record the forecasting comparison. These commands overwrite the corresponding artifacts. [Nezha project](https://github.com/IntelligentDDS/Nezha)

```sh
python -m phase1_prediction.data_pipeline
python -m phase1_prediction.train_and_evaluate
python -m phase1_prediction.sarima_benchmark
```

## Repository guide

| Path | Contents |
| --- | --- |
| [phase1_prediction](phase1_prediction/) | Dataset construction, model training, SARIMA comparison, trained models and diagnostic plots. |
| [phase2_remediation](phase2_remediation/) | LangGraph workflow, LLM client, action schemas, guardrails, Kubernetes adapter and live benchmark runner. |
| [backend](backend/) | FastAPI endpoints, telemetry broadcast, replay and live inference. |
| [frontend](frontend/) | React dashboard, editable HTML slide deck and committed production bundle. |
| [k8s_manifests](k8s_manifests/) | Sample deployments, agent deployment, namespaced RBAC and monitoring values. |
| [tests](tests/) | Unit, integration, API, WebSocket and recovery-verification tests. |

The [product requirements](docs/PRD.md) track delivery against the original problem statement. For a presentation, use the [slide and demo guide](docs/SLIDE_DECK_AND_DEMO_GUIDE.md).
