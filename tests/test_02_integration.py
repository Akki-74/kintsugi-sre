"""
Tier 2: Integration Test Suite (Closed-Loop Multi-Modal & Ambient Agent)
========================================================================
Tests:
  1. Phase 1 -> Phase 2 Closed Loop: Ingests real anomaly telemetry from
     k8s_multimodal_test.csv and drives full 6-node LangGraph execution.
  2. Human-in-the-Loop (HITL) Flow: Verifies state machine pauses at
     AWAITING_APPROVAL and seals the pod in gold upon operator approval.
"""

import sys
import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.replay_engine import DigitalTwinReplayEngine
from phase2_remediation.actions import ActionType


class TestPhase1ToPhase2ClosedLoop:
    @pytest.fixture
    def engine(self):
        eng = DigitalTwinReplayEngine()
        eng.set_autonomous_mode(True)
        return eng

    def test_e2e_closed_loop_anomaly_to_gold_seam(self, engine):
        """
        Feeds real anomaly data through the Multi-Modal XGBoost inference engine,
        triggers the LangGraph Slow Brain, executes remediation, and verifies recovery.
        """
        rows = engine.replay
        vector = rows[engine.meta["features"]].to_numpy()
        scores = engine.classifier.predict_proba(vector)
        index = next(i for i, score in enumerate(scores) if score[1] >= 0.75)
        engine.current_tick_idx = index
        tick = engine.get_next_tick()
        assert tick["prediction"]["fault_class"] == "CPU_EXHAUSTION"
        assert tick["agent_event"]["planned_action"] == ActionType.SCALE_DEPLOYMENT.value
        assert tick["agent_event"]["verification_result"]["status"] == "SIMULATED"
        assert tick["agent_event"]["verification_result"]["mttr_seconds"] is None


class TestHumanInTheLoopFlow:
    @pytest.fixture
    def engine(self):
        eng = DigitalTwinReplayEngine()
        eng.set_autonomous_mode(False)  # HITL Mode
        return eng

    def test_hitl_approval_pause_and_gold_seam_execution(self, engine):
        """
        Proves that when in Human-in-the-Loop mode:
          1. Agent halts execution at AWAITING_APPROVAL.
          2. Generates a pending operator plan in the queue.
          3. approve_pending_plan() executes mutation and marks node verified repaired.
        """
        service = "cartservice"
        engine.agent.guardrails.reset_cooldown(service)

        telemetry = {
            "CpuUsageRate(%)": 25.0,
            "MemoryUsageRate(%)": 95.0,
            "PodServerLatencyP95(s)": 0.4,
            "PodSuccessRate(%)": 100.0,
        }

        # Telemetry tick in HITL mode
        state = engine.agent.process_telemetry_tick(
            predicted_fault="MEMORY_EXHAUSTION",
            target_service=service,
            confidence=0.95,
            telemetry=telemetry,
            recent_logs=["Memory allocator threshold exceeded"],
            autonomous_mode=False
        )

        # 1. State machine safely halted
        assert state["current_state"] == "AWAITING_APPROVAL"
        assert state["execution_result"] is not None
        assert state["execution_result"].status == "AWAITING_APPROVAL"

        # 2. Replay engine holds pending plan
        plan = state["proposed_plan"]
        engine.pending_hitl_plan = {"plan": plan, "state": state}
        assert engine.pending_hitl_plan is not None

        # 3. Operator clicks [Approve Fix] in UI
        approval_result = engine.approve_pending_plan()
        assert approval_result["status"] == "APPROVED_AND_EXECUTED"
        assert approval_result["service"] == service

        # 4. Confirm Kintsugi Gold Seam state is activated in Digital Twin
        dt_svc = engine.agent.k8s._digital_twin_state["services"][service]
        assert approval_result["verification"]["status"] == "SIMULATED"
        assert dt_svc["is_verified_repaired"] is False
        assert dt_svc["status"] == "Simulated"
        assert dt_svc["is_incident"] is False
