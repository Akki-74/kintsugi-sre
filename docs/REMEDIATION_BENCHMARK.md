# Remediation evidence

The historical five-scenario JSON contains simulated curves and assigned durations. The historical 27.6 seconds is a simulation average. Live MTTR requires a fresh cluster run.

For each arm, start the benchmark with the lab healthy and keep the target workload healthy for the initial two-minute calibration. Apply the same repeatable CPU workload or memory growth profile, with the same starting replicas, limits and traffic. Restore the lab between arms. Run one benchmark process at a time with the dashboard backend stopped. Both arms wait for an actual classifier alert. The control observes natural recovery. The treatment validates and executes the approved plan before collecting samples.

```powershell
$env:KINTSUGI_MODE = "live"
python -m phase2_remediation.remediation_benchmark --arm control --service checkoutservice --fault CPU_EXHAUSTION --output cpu-control.json
python -m phase2_remediation.remediation_benchmark --arm remediate --service checkoutservice --fault CPU_EXHAUSTION --output cpu-treatment.json
```

Repeat for MEMORY_EXHAUSTION using fresh output paths. Compare outcome counts and seconds after alert, including missed alerts and unverified outcomes. The verifier requires rollout completion and two successive improved readings below the recovery threshold. A treatment result records action-to-confirmation time separately.
