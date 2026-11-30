# Architecture deck and replay demo

Open [the slides](http://127.0.0.1:8000/app/slides.html) with FastAPI running. The dashboard, benchmark API and plot routes are served by the same process. Use the arrow keys or slide dots to navigate, F for fullscreen, and the PDF button for the browser print dialog. Click a diagnostic plot to enlarge it and press Esc to close it.

## A five-minute walkthrough

| Time | Slide or view | What to show |
| --- | --- | --- |
| 0:00–0:35 | 1 · Kintsugi-AI | Explain the two operator questions. Highlight the holdout result and its denominator: six of eight abrupt episodes localized first. |
| 0:35–1:10 | 2 · From telemetry to a prediction | Show the confusion matrix or feature importance plot. Trace one timestamped row from a held-out service through the classifier. Explain the healthy calibration windows required in live mode. |
| 1:10–1:55 | 3 · What the models detect | Read the test and holdout columns separately. The 6.3-minute holdout warning is the mean before a synthetic capacity threshold across three warned episodes. High aggregate accuracy can hide weak classes: the classifier missed the network label on all six labelled holdout rows. |
| 1:55–2:30 | 4 · From a prediction to a plan | Describe the 0.75 anomaly-confidence gate, optional LLM and rule fallback. Identify the three implemented live actions and the two simulation-only actions. |
| 2:30–3:05 | 5 · When a repair counts | Explain why a patch response starts verification. Show the meanings of simulated, recovered and unverified. |
| 3:05–4:25 | Command Center | Follow the replay sequence below. Use the benchmark view to show saved results. |
| 4:25–5:00 | 6 · Demonstrating the system | Describe the CPU and memory experiments and the two arms per fault. Report live recovery time once a matched experiment produces evidence. |

## Replay sequence

1. Launch the backend using the [README quick start](../README.md#run-the-dashboard). Check `/api/status` for replay mode and open the dashboard.
2. Switch to human approval and choose a recorded scenario. Observe the actual service, prediction and confidence. The requested fault might be present on a different service from the one selected.
3. If the prediction passes the confidence gate and the guards permit a plan, inspect its target, parameters and reasoning. Approve or reject it. An approved replay action can end in `SIMULATED`. A low-confidence row, cooldown or rejected plan is a valid example of how the gate behaves.
4. Open the benchmark view. Point out the sample sizes, test ablation and holdout forecast error. The historical simulation duration is unsuitable as a live performance claim.

## Maintaining the deck

Edit [the HTML source](../frontend/public/slides.html), then run `npm --prefix frontend run build` from the repository root. The [served copy](../frontend/dist/slides.html) should match the source byte for byte. Open the deck through FastAPI so the relative plot URLs resolve. Verify that each of the six slides opens, the footer titles match the headings and the plots expand.

Use the [saved metrics](../phase1_prediction/saved_models/model_metadata.json) when updating numerical claims, the [phase 1 report](PHASE1_REPORT.md) for their definitions and the [benchmark protocol](REMEDIATION_BENCHMARK.md) for live evidence.
