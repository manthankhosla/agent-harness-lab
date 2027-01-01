"""Shared agent interfaces and execution result models."""

from dataclasses import dataclass
from typing import Any

from harness.llm_client import LLMClient
from harness.tools import ToolExecutor
from tracing.logger import TraceLogger


@dataclass
class AgentRunResult:
    """Summary returned by an agent pattern after finishing or stopping."""

    steps: int
    tokens_in: int
    tokens_out: int
    resolved_model_id: str
    stopped_reason: str  # "finished" | "step_budget" | "token_budget" | "loop_detected"
    finish_summary: str = ""
    parse_errors: int = 0
    tool_errors: int = 0
    last_action: str = ""


class BaseAgent:
    """Minimal base class implemented by ReAct, PlannerExecutor, and PlannerExecutorReviewer."""

    pattern_name: str = "base"

    def run(
        self,
        *,
        task_meta: dict[str, Any],
        llm: LLMClient,
        tools: ToolExecutor,
        tracer: TraceLogger,
        attempt_id: str,
        max_steps: int = 12,
        max_tokens: int = 25_000,
        controls: Any = None,
        memory_hints: str = "",
    ) -> AgentRunResult:
        raise NotImplementedError
