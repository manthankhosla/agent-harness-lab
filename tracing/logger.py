"""Append-only step-by-step JSONL trace logger."""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


class TraceLogger:
    """Writes one JSON line per agent step (plus a final summary event) for offline replay."""

    def __init__(self, trace_path: Path) -> None:
        self.trace_path = Path(trace_path)
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)

    def log_event(self, event: dict[str, Any]) -> None:
        record = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **event,
        }
        with self.trace_path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    def log_step(
        self,
        *,
        attempt_id: str,
        step_index: int,
        agent_role: str,
        model_id: str,
        prompt_messages: list[dict[str, str]],
        raw_response: str,
        parsed_action: dict[str, Any] | None,
        tool_result: dict[str, Any] | None,
        tokens_in: int,
        tokens_out: int,
        latency_s: float,
        cached: bool,
    ) -> None:
        self.log_event(
            {
                "event_type": "step",
                "attempt_id": attempt_id,
                "step_index": step_index,
                "agent_role": agent_role,
                "model_id": model_id,
                "prompt_messages": prompt_messages,
                "raw_response": raw_response,
                "parsed_action": parsed_action,
                "tool_result": tool_result,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "latency_s": latency_s,
                "cached": cached,
            }
        )
