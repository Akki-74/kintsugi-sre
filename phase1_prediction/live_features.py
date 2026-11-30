"""Build one-minute model inputs from observed cluster telemetry."""
from collections import defaultdict, deque
import json
from functools import lru_cache
import re

import numpy as np
import pandas as pd

from .data_pipeline import (RAW_METRIC_COLS, MODELS_DIR, ERROR_PATTERN, HTTP_PATTERN, DURATION_PATTERN,
                            compute_baseline_stats, engineer_temporal_and_multimodal_features)


@lru_cache(maxsize=1)
def service_patterns():
    phrases = json.loads((MODELS_DIR / "log_phrases.json").read_text(encoding="utf8"))
    return {service: re.compile("|".join(map(re.escape, values)), re.I)
            for service, values in phrases.items() if values}


def log_features(lines, service=None):
    # Normalize structured JSON whitespace to match the Nezha log format.
    messages = []
    for line in lines:
        try:
            event = json.loads(line)
            line = json.dumps(event, separators=(",", ":")) if isinstance(event, dict) else line
        except ValueError:
            pass
        messages.append(line)
    pattern = service_patterns().get(service)
    durations = [float(match[1]) for line in messages if (match := DURATION_PATTERN.search(line))]
    return {"log_total_count": len(lines),
            "log_error_count": sum(bool(ERROR_PATTERN.search(line)) for line in messages),
            "log_http_err_count": sum(bool(HTTP_PATTERN.search(line)) for line in messages),
            "log_took_ms_mean": np.mean(durations) if durations else 0.,
            "log_took_ms_max": max(durations, default=0.),
            "log_rc_template_hits": sum(bool(pattern.search(line)) for line in messages) if pattern else 0}


class LiveFeatures:
    def __init__(self):
        self.history = defaultdict(lambda: deque(maxlen=3))
        self.baselines = {}

    def observe(self, service, timestamp, readings, logs):
        if logs is None or not {"cpu_usage_pct", "memory_usage_pct"} <= readings.keys():
            return None
        bucket = timestamp // 60
        history = self.history[service]
        if history and history[-1]["epoch_sec"] == bucket * 60:
            return None
        if history and history[-1]["epoch_sec"] != (bucket - 1) * 60:
            history.clear()
        row = dict.fromkeys(RAW_METRIC_COLS, np.nan)
        row.update({"CpuUsageRate(%)": readings["cpu_usage_pct"], "MemoryUsageRate(%)": readings["memory_usage_pct"]})
        row["CpuUsage(m)"] = readings.get("cpu_millicores", np.nan)
        row["MemoryUsage(Mi)"] = readings.get("memory_mib", np.nan)
        row.update(log_features(logs, service))
        row.update(service=service, epoch_sec=bucket * 60, source_folder="live", date_str="live")
        history.append(row)
        if len(history) < 3:
            return None
        frame = pd.DataFrame(history)
        if service not in self.baselines:
            self.baselines.update(compute_baseline_stats(frame))
            return None
        return engineer_temporal_and_multimodal_features(frame, self.baselines).iloc[-1]
