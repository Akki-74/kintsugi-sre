# Live remediation benchmark

**Current evidence.** The historical five-scenario [JSON archive](remediation_benchmark.json) contains simulated recovery curves and assigned durations. Its 27.6-second mean describes that simulation. A measured live recovery time is pending.

## Experimental design

Use the same service, starting replicas, limits, workload intensity, duration and traffic for both arms of each pair. The control rejects the matching plan and observes natural recovery. The treatment approves it, rechecks guardrails, submits the Kubernetes mutation and measures recovery. Both arms wait for the model to propose a plan for the requested service and fault.

1. Prepare the local cluster, Prometheus and host kubeconfig using the [runbook](CLUSTER_OPERATIONS.md). Stop other instances of the agent during each run.
2. In the benchmark terminal, set `KINTSUGI_MODE=live` and the correct `PROMETHEUS_URL`. The runner uses SDK credentials directly. A treatment run authorizes the matching action for that lab workload.
3. Start one command below. Allow three consecutive healthy minute buckets for calibration. Apply the chosen repeatable workload from a separate terminal while the runner observes it. The runner records observations and plans. The workload itself is supplied by the experimenter.
4. Wait for the output file's final outcome. Restore the original workload and deployment configuration and repeat for the paired arm. Record the workload parameters and its actual start and end timestamps with each JSON file.

```powershell
python -m phase2_remediation.remediation_benchmark --arm control --service checkoutservice --fault CPU_EXHAUSTION --output cpu-control.json
python -m phase2_remediation.remediation_benchmark --arm remediate --service checkoutservice --fault CPU_EXHAUSTION --output cpu-treatment.json
python -m phase2_remediation.remediation_benchmark --arm control --service cartservice --fault MEMORY_EXHAUSTION --output memory-control.json
python -m phase2_remediation.remediation_benchmark --arm remediate --service cartservice --fault MEMORY_EXHAUSTION --output memory-treatment.json
```

Each command requires a fresh output path. `--wait` defaults to 600 seconds for the matching alert. Use a longer interval when the workload requires it. Repeat pairs to estimate variability.

## Read the results

| Field | Interpretation |
| --- | --- |
| `observations` | Timestamped metrics and predictions for the target service during monitoring. |
| `detected_at` | Wall-clock time at which the runner received the matching pending plan. Compare with the recorded workload onset when reporting alert latency. |
| `samples` or `verification.samples` | Control or treatment readings with rollout readiness and observation timestamps. |
| `observed_seconds_after_alert` | Elapsed time from the matching plan until the observation ends. Check the outcome before interpreting it as recovery. |
| `verification.mttr_seconds` | Treatment action-to-confirmation time for a verified recovery. |
| `outcome` | Can include `RECOVERED`, `UNVERIFIED`, an execution or approval failure, or `NO_MATCHING_ALERT`. A file left at `RUNNING` indicates an unfinished run. |

The verifier observes for approximately 60 seconds, with checks about ten seconds apart. For CPU or memory, the rollout must be complete and two fresh qualifying samples must improve on the pre-action reading and fall below the corresponding recovery threshold. Report all four outcomes with their denominators. Compare durations only where a recovery was observed. [Runner](../phase2_remediation/remediation_benchmark.py) · [Verification logic](../phase2_remediation/langgraph_agent.py)
