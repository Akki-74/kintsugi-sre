"""
Kintsugi-AI — Cloud Held-Out Digital Twin Replay Engine
========================================================
Streams held-out telemetry ticks from k8s_multimodal_replay_holdout.csv,
runs live Phase 1 inference, and triggers Phase 2 LangGraph ambient remediation.
"""

import os
import threading
import uuid
import pandas as pd
import numpy as np
from phase1_prediction.live_features import LiveFeatures
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional

import xgboost as xgb

from phase2_remediation.langgraph_agent import AmbientRemediationAgent
from phase2_remediation.actions import ONLINE_BOUTIQUE_SERVICES

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAVED_MODELS_DIR = PROJECT_ROOT / "phase1_prediction" / "saved_models"

CLASS_NAMES = [
    "NORMAL", "CPU_EXHAUSTION", "MEMORY_EXHAUSTION",
    "DISK_EXHAUSTION", "NETWORK_DEGRADATION", "SERVICE_DISRUPTION_LOG"
]


class DigitalTwinReplayEngine:
    def __init__(self, agent: Optional[AmbientRemediationAgent] = None):
        self.agent = agent or AmbientRemediationAgent()
        self.is_running = False
        self.current_tick_idx = 0
        self.tick_speed_sec = 1.0  # Telemetry emitted every 1 second
        self.lock = threading.RLock()
        self.live = self.agent.k8s.live_requested
        self.autonomous_mode = not self.live
        self.live_features = LiveFeatures()
        self.replay = None
        if not self.live:
            path = PROJECT_ROOT / "phase1_prediction/dataset/k8s_multimodal_replay_holdout.csv"
            self.replay = pd.read_csv(path).sort_values(["epoch_sec", "source_folder", "service"]).reset_index(drop=True)
        self.pending_hitl_plan = None
        self.latest_observation = {}

        # Load trained Phase 1 Multi-Modal Model
        self.classifier = None
        self.regressor = None
        self.meta = {}
        self._load_artifacts()

    def set_llm_backend(self, backend: str) -> str:
        if hasattr(self.agent, "llm_client"):
            self.agent.llm_client.preferred_backend = backend.lower().strip()
            return self.agent.llm_client.preferred_backend
        return backend

    def _load_artifacts(self):
        meta_path = SAVED_MODELS_DIR / "model_metadata.json"
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                self.meta = json.load(f)

        m_path = SAVED_MODELS_DIR / "multimodal_xgboost.json"
        if m_path.exists():
            self.classifier = xgb.XGBClassifier()
            self.classifier.load_model(str(m_path))

        r_path = SAVED_MODELS_DIR / "tte_regressor.json"
        if r_path.exists():
            self.regressor = xgb.XGBRegressor()
            self.regressor.load_model(str(r_path))

    def set_autonomous_mode(self, enabled: bool):
        self.autonomous_mode = enabled
        self.agent.guardrails.set_mode(enabled)

    def approve_pending_plan(self, plan_id=None) -> Dict[str, Any]:
        """Operator approves pending action in Human-in-the-Loop mode."""
        if not self.pending_hitl_plan:
            return {"status": "NO_PENDING_ACTION"}

        if self.live and self.pending_hitl_plan.get("id") != plan_id:
            return {"status": "STALE_APPROVAL"}
        if self.live:
            pending = self.pending_hitl_plan
            seen = self.latest_observation.get(pending["service"])
            if (not seen or time.time() - pending["created"] > 120 or
                    time.time() - seen["time"] > 90 or seen["class"] != pending["fault"] or
                    seen["confidence"] < 0.75):
                self.pending_hitl_plan = None
                return {"status": "EXPIRED_APPROVAL"}
        plan = self.pending_hitl_plan["plan"]
        state = self.pending_hitl_plan["state"].copy()
        state.update(proposed_plan=plan, human_approved=True)
        state.update(self.agent._node_guardrails(state))
        if state["guardrail_result"].passed:
            state.update(self.agent._node_execute_or_pause(state))
            if state["execution_result"].status == "SUCCESS":
                state.update(self.agent._node_verify(state))
        result = {"status": "APPROVED_AND_EXECUTED" if state["current_state"] in ("VERIFIED", "SIMULATED") else state["current_state"],
                  "service": plan.target_service, "action": plan.selected_action.value,
                  "verification": state.get("verification_result"), "history": state["step_history"]}
        self.pending_hitl_plan = None
        return result

    def reject_pending_plan(self, plan_id=None) -> Dict[str, Any]:
        if not self.pending_hitl_plan:
            return {"status": "NO_PENDING_ACTION"}
        if self.live and self.pending_hitl_plan.get("id") != plan_id:
            return {"status": "STALE_APPROVAL"}
        service = self.pending_hitl_plan["plan"].target_service
        self.pending_hitl_plan = None
        return {"status": "REJECTED_BY_OPERATOR", "service": service}

    def inject_chaos(self, service: str, fault_type: str) -> Dict[str, Any]:
        """Manual Chaos Injection Deck trigger with expanded scenario taxonomy."""
        normalized = str(fault_type).lower().strip()
        fault_map = {
            # CPU Contention & Thrashing
            "cpu_contention": "CPU_EXHAUSTION",
            "cpu_burn": "CPU_EXHAUSTION",
            "cpu_stress": "CPU_EXHAUSTION",
            "cpu": "CPU_EXHAUSTION",
            "cascading_failure": "CPU_EXHAUSTION",
            # Memory Exhaustion & OOM
            "memory_leak": "MEMORY_EXHAUSTION",
            "oom_kill": "MEMORY_EXHAUSTION",
            "heap_leak": "MEMORY_EXHAUSTION",
            "memory": "MEMORY_EXHAUSTION",
            "oom": "MEMORY_EXHAUSTION",
            # Service Disruption, Exceptions & Deadlocks
            "exception": "SERVICE_DISRUPTION_LOG",
            "exception_burst": "SERVICE_DISRUPTION_LOG",
            "http_500": "SERVICE_DISRUPTION_LOG",
            "5xx": "SERVICE_DISRUPTION_LOG",
            "service_disruption": "SERVICE_DISRUPTION_LOG",
            "crash_loop": "SERVICE_DISRUPTION_LOG",
            "thread_deadlock": "SERVICE_DISRUPTION_LOG",
            "deadlock": "SERVICE_DISRUPTION_LOG",
            "socket_leak": "SERVICE_DISRUPTION_LOG",
            # Disk Volume Pressure
            "disk_pressure": "DISK_EXHAUSTION",
            "disk_fill": "DISK_EXHAUSTION",
            "io_saturation": "DISK_EXHAUSTION",
            "disk": "DISK_EXHAUSTION",
            # Envoy Service Mesh & Network
            "network_delay": "NETWORK_DEGRADATION",
            "network_latency": "NETWORK_DEGRADATION",
            "packet_loss": "NETWORK_DEGRADATION",
            "network_degradation": "NETWORK_DEGRADATION",
            "latency": "NETWORK_DEGRADATION",
            "network": "NETWORK_DEGRADATION",
        }
        
        # Direct uppercase match if provided as standard class name
        if str(fault_type).upper() in ["CPU_EXHAUSTION", "MEMORY_EXHAUSTION", "SERVICE_DISRUPTION_LOG", "DISK_EXHAUSTION", "NETWORK_DEGRADATION"]:
            cls_name = str(fault_type).upper()
        else:
            cls_name = fault_map.get(normalized)
            if cls_name is None:
                raise ValueError("Unknown replay scenario")
        
        if self.live:
            raise ValueError("Scenario playback is available only in replay mode")
        rows = self.replay[self.replay.fault_class == cls_name]
        preferred = rows[rows.service == service]
        if rows.empty:
            raise ValueError("No recorded episode for this scenario")
        self.current_tick_idx = int((preferred if len(preferred) else rows).index[0])
        tick = self.get_next_tick()
        event = tick["agent_event"] or {}
        return {"status": "CHAOS_INJECTED", "service": tick["service"], "fault": cls_name,
                "prediction": tick["prediction"], "pending_id": tick["pending_id"], "agent_state": event.get("state", "MONITOR"),
                "proposed_plan": event.get("remediation_plan")}

    def get_next_tick(self):
        with self.lock:
            return self._next_tick()

    def _next_tick(self):
        dt_state = self.agent.k8s._digital_twin_state
        idx = self.current_tick_idx
        self.current_tick_idx += 1
        epoch_sec = int(time.time())
        gt_class = None
        logs = []
        if self.live:
            service = ONLINE_BOUTIQUE_SERVICES[idx % len(ONLINE_BOUTIQUE_SERVICES)]
            row = None
            if self.agent.k8s.is_connected and self.agent.prometheus.is_reachable:
                readings = self.agent.prometheus.get_service_metrics(service)
                logs = self.agent.k8s.get_pod_logs(service, tail_lines=1000, since_seconds=60)
                row = self.live_features.observe(service, epoch_sec, readings, logs)
        else:
            row = self.replay.iloc[idx % len(self.replay)]
            service, epoch_sec, gt_class = row.service, int(row.epoch_sec), row.fault_class
        pred_class, confidence, tte_min = "AWAITING_TELEMETRY", 0., None
        metrics = {}
        if row is not None:
            vector = row[self.meta["features"]].to_numpy(dtype=float).reshape(1, -1)
            probabilities = self.classifier.predict_proba(vector)[0]
            label = int(np.argmax(probabilities))
            pred_class, confidence = CLASS_NAMES[label], float(probabilities[label])
            if label in (2, 3):
                tte_min = max(0., float(self.regressor.predict(vector)[0]))
            self.latest_observation[service] = {"time": time.time(), "class": pred_class, "confidence": confidence}
            metrics = {key: float(row[key]) for key in self.meta["features"] if pd.notna(row[key])}

        # Dispatch Phase 2 Ambient Agent if anomaly detected or plan awaiting approval
        agent_event = None
        if self.live and self.pending_hitl_plan and time.time() - self.pending_hitl_plan["created"] > 120:
            self.pending_hitl_plan = None
        if self.pending_hitl_plan is not None:
            # Check 1: If a plan is already pending human operator approval, emit stable approval state
            p_obj = self.pending_hitl_plan.get("plan")
            plan_dict = (
                p_obj.model_dump()
                if (p_obj and hasattr(p_obj, "model_dump"))
                else (p_obj.dict() if p_obj else None)
            )
            hitl_svc = self.pending_hitl_plan.get("service", service)
            agent_event = {
                "state": "AWAITING_APPROVAL",
                "current_node": "AWAITING_APPROVAL",
                "planned_action": p_obj.selected_action.value if p_obj else None,
                "reasoning": p_obj.reasoning_summary if p_obj else None,
                "history": [f"EXECUTE: Paused in HUMAN_IN_THE_LOOP mode. Waiting for operator approval on {hitl_svc}."],
                "execution_status": "AWAITING_APPROVAL",
                "remediation_plan": plan_dict,
                "guardrail_result": {"passed": True, "violations": []},
                "verification_result": None,
            }
        elif pred_class != "NORMAL" and confidence >= 0.75:
            dt_state["services"][service].update(is_incident=True, is_verified_repaired=False)
            # Check 2: If the service is in 120s anti-thrash cooldown lock, it was already remediated! DO NOT call LLM!
            if self.agent.guardrails.is_service_in_cooldown(service)[0]:
                is_cd, cd_left = self.agent.guardrails.is_service_in_cooldown(service)
                agent_event = {
                    "state": "GUARDRAIL_COOLDOWN",
                    "current_node": "GUARDRAILS",
                    "planned_action": "COOLDOWN_LOCK",
                    "reasoning": f"Service '{service}' is protected by 120s Anti-Thrash Cooldown ({cd_left:.1f}s remaining).",
                    "history": [f"GUARDRAILS: Anti-thrash cooldown active for {service} ({cd_left:.1f}s remaining)."],
                    "execution_status": "LOCKED",
                    "remediation_plan": None,
                    "guardrail_result": {"passed": False, "violations": [f"Cooldown lock active: {cd_left:.1f}s remaining"]},
                    "verification_result": None,
                }
            else:
                agent_state = self.agent.process_telemetry_tick(
                    predicted_fault=pred_class,
                    target_service=service,
                    confidence=confidence,
                    telemetry=metrics,
                    recent_logs=logs or [],
                    autonomous_mode=self.autonomous_mode,
                    human_approved=None
                )
                plan_obj = agent_state.get("proposed_plan")
                plan_dict = (
                    plan_obj.model_dump()
                    if (plan_obj and hasattr(plan_obj, "model_dump"))
                    else (plan_obj.dict() if plan_obj else None)
                )
                g_obj = agent_state.get("guardrail_result")
                g_dict = (
                    g_obj.model_dump()
                    if (g_obj and hasattr(g_obj, "model_dump"))
                    else (g_obj.dict() if g_obj else None)
                )
                agent_event = {
                    "state": agent_state.get("current_state"),
                    "current_node": agent_state.get("current_state"),
                    "planned_action": plan_obj.selected_action.value if plan_obj else None,
                    "reasoning": plan_obj.reasoning_summary if plan_obj else None,
                    "history": agent_state.get("step_history", []),
                    "execution_status": agent_state.get("execution_result").status if agent_state.get("execution_result") else None,
                    "remediation_plan": plan_dict,
                    "guardrail_result": g_dict,
                    "verification_result": agent_state.get("verification_result"),
                }
                if agent_state.get("current_state") == "AWAITING_APPROVAL":
                    self.pending_hitl_plan = {
                        "plan": agent_state["proposed_plan"],
                        "state": agent_state, "id": uuid.uuid4().hex, "created": time.time(),
                        "service": service,
                        "fault": pred_class
                    }

        cluster_snap = self.agent.k8s.get_cluster_snapshot()
        is_conn = bool(getattr(self.agent.k8s, "is_connected", False))
        prom_ok = self.live and bool(getattr(getattr(self.agent, "prometheus", None), "is_reachable", False))

        tick_payload = {
            "tick_index": idx,
            "timestamp": epoch_sec,
            "source": "live" if self.live else "held_out_replay",
            "pending_id": self.pending_hitl_plan["id"] if self.pending_hitl_plan else None,
            "service": service,
            "ground_truth_class": gt_class,
            "prediction": {
                "fault_class": pred_class,
                "confidence": round(confidence, 3),
                "is_anomaly": (row is not None and pred_class != "NORMAL"),
                "time_to_exhaustion_min": round(tte_min, 1) if tte_min is not None else None,
            },
            "metrics": metrics,
            "agent_event": agent_event,
            "cluster_state": cluster_snap["state"]["services"],
            "pending_hitl": (self.pending_hitl_plan is not None),
            "pending_plan": (
                self.pending_hitl_plan["plan"].dict()
                if (self.pending_hitl_plan and hasattr(self.pending_hitl_plan["plan"], "dict"))
                else None
            ),
            "autonomous_mode": self.autonomous_mode,
            "is_k8s_connected": is_conn,
            "cluster_mode": ("LIVE_K8S" if is_conn else "DISCONNECTED") if self.live else "REPLAY",
            "prometheus_reachable": prom_ok,
        }
        return tick_payload
