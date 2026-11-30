"""Record observed live CPU or memory incidents for paired lab comparisons."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.replay_engine import DigitalTwinReplayEngine
from phase2_remediation.actions import ONLINE_BOUTIQUE_SERVICES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=["control", "remediate"], required=True)
    parser.add_argument("--service", choices=ONLINE_BOUTIQUE_SERVICES, required=True)
    parser.add_argument("--fault", choices=["CPU_EXHAUSTION", "MEMORY_EXHAUSTION"], required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wait", type=int, default=600)
    args = parser.parse_args()
    if os.environ.get("KINTSUGI_MODE") != "live":
        parser.error("Select the local lab with KINTSUGI_MODE=live")
    engine = DigitalTwinReplayEngine()
    if not engine.agent.k8s.is_connected or not engine.agent.prometheus.is_reachable:
        parser.error("Live Kubernetes and Prometheus are required")
    engine.set_autonomous_mode(False)
    start = time.time()
    result = {"source": "live", "arm": args.arm, "service": args.service, "fault": args.fault,
              "started_at": start, "outcome": "NO_MATCHING_ALERT", "observations": []}
    with args.output.open("x", encoding="utf8") as stream:
        json.dump({**result, "outcome": "RUNNING"}, stream, indent=2)
    while time.time() - start < args.wait:
        tick = engine.get_next_tick()
        pending = engine.pending_hitl_plan
        if tick["service"] == args.service:
            result["observations"].append({k: tick[k] for k in ("timestamp", "metrics", "prediction")})
        if pending:
            if pending["service"] != args.service or pending["fault"] != args.fault:
                engine.reject_pending_plan(pending["id"])
            else:
                state = pending["state"]
                result["detected_at"] = time.time()
                if args.arm == "control":
                    engine.reject_pending_plan(pending["id"])
                    recovered, samples = engine.agent.observe_recovery(args.fault, state["telemetry"], args.service, "hipster")
                    result.update(outcome="RECOVERED" if recovered else "UNVERIFIED", samples=samples)
                else:
                    outcome = engine.approve_pending_plan(pending["id"])
                    verification = outcome.get("verification") or {}
                    result.update(outcome=verification.get("status", outcome["status"]), verification=verification)
                result["observed_seconds_after_alert"] = time.time() - result["detected_at"]
                break
        time.sleep(1)
    result["finished_at"] = time.time()
    with args.output.open("w", encoding="utf8") as stream:
        json.dump(result, stream, indent=2)


if __name__ == "__main__":
    main()
