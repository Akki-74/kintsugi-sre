from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.main import authorize_operator
from backend.replay_engine import DigitalTwinReplayEngine
from fastapi import HTTPException
from phase1_prediction.live_features import LiveFeatures
from phase2_remediation.actions import FaultToActionMatrix


def test_live_api_requires_token(monkeypatch):
    from backend.main import engine
    monkeypatch.setattr(engine, "live", True)
    monkeypatch.setenv("KINTSUGI_OPERATOR_TOKEN", "test-token")
    with pytest.raises(HTTPException):
        authorize_operator("")
    authorize_operator("Bearer test-token")


def test_approval_failure_leaves_incident_open(monkeypatch):
    engine = DigitalTwinReplayEngine()
    plan = FaultToActionMatrix.get_fallback_plan("cartservice", "MEMORY_EXHAUSTION")
    engine.pending_hitl_plan = {"plan": plan, "state": {
        "target_service": "cartservice", "step_history": [], "autonomous_mode": False}}
    monkeypatch.setattr(engine.agent.k8s, "execute_remediation",
                        lambda plan: SimpleNamespace(status="FAILED", message="conflict"))
    assert engine.approve_pending_plan()["status"] == "FAILED"
    assert not engine.agent.k8s._digital_twin_state["services"]["cartservice"].get("is_verified_repaired")
    assert not engine.agent.guardrails.is_service_in_cooldown("cartservice")[0]


@pytest.mark.parametrize("case,expected", [("fresh", True), ("stale", False),
                                          ("unready", False), ("unavailable", False)])
def test_live_recovery_requires_two_fresh_healthy_samples(monkeypatch, case, expected):
    import phase2_remediation.langgraph_agent as graph
    agent = DigitalTwinReplayEngine().agent
    clock = Mock()
    now = [1000.]
    clock.time.side_effect = clock.monotonic.side_effect = lambda: now[0]
    clock.sleep.side_effect = lambda seconds: now.__setitem__(0, now[0] + seconds)
    monkeypatch.setattr(graph, "time", clock)
    agent.k8s.apps_v1 = Mock()
    dep = agent.k8s.apps_v1.read_namespaced_deployment.return_value
    dep.spec.replicas = dep.status.replicas = dep.status.updated_replicas = 2
    dep.status.available_replicas = 0 if case == "unready" else 2
    dep.status.observed_generation = dep.metadata.generation = 3
    agent.prometheus = Mock()
    agent.prometheus.get_service_metrics.side_effect = lambda service: {
        "cpu_usage_pct": 35, "cpu_sample_time": 1001 if case == "stale" else now[0]}
    if case == "unavailable":
        agent.k8s.apps_v1.read_namespaced_deployment.side_effect = RuntimeError("offline")
    recovered, samples = agent.observe_recovery("CPU_EXHAUSTION", {"CpuUsageRate(%)": 93}, "frontend", "hipster")
    assert recovered is expected
    assert len(samples) == (2 if expected else 6)


def test_live_features_calibrate_per_service_and_preserve_gaps():
    source = LiveFeatures()
    for timestamp in (60, 120, 180):
        assert source.observe("cartservice", timestamp, {"cpu_usage_pct": 20, "memory_usage_pct": 30}, []) is None
    assert source.observe("cartservice", 240, {}, []) is None
    sample = source.observe("cartservice", 240, {"cpu_usage_pct": 90, "memory_usage_pct": 30}, ["error"])
    assert sample["delta1_CpuUsageRate(%)"] == 70
    assert sample.log_error_count == 1
    assert source.observe("frontend", 240, {"cpu_usage_pct": 90, "memory_usage_pct": 30}, []) is None

@pytest.mark.parametrize("fault,method", [("CPU_EXHAUSTION", "patch_namespaced_deployment_scale"),
                                         ("MEMORY_EXHAUSTION", "patch_namespaced_deployment"),
                                         ("SERVICE_DISRUPTION_LOG", "patch_namespaced_deployment")])
def test_live_mutations_dry_run_exact_commit_body(fault, method):
    engine = DigitalTwinReplayEngine()
    adapter = engine.agent.k8s
    adapter.is_connected = True
    adapter.apps_v1 = Mock()
    dep = adapter.apps_v1.read_namespaced_deployment.return_value
    dep.metadata.resource_version = "19"
    dep.spec.replicas = 1
    dep.spec.template.spec.containers = [SimpleNamespace(name="server",
        resources=SimpleNamespace(limits={"memory": "128Mi"}))]
    plan = FaultToActionMatrix.get_fallback_plan("cartservice", fault)
    result = adapter.execute_remediation(plan)
    assert result.status == "SUCCESS"
    preview, commit = getattr(adapter.apps_v1, method).call_args_list
    assert preview.args == commit.args
    assert preview.kwargs["dry_run"] == "All"
    assert commit.kwargs["dry_run"] is None
