"""Single-attempt runner executing an agent inside a sandbox and appending one RunRecord JSONL line."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time
import uuid

from pydantic import BaseModel

from agents.base import BaseAgent
from agents.react import ReActAgent
from harness.llm_client import LLMClient, LLMInfraError, Provider
from harness.sandbox import SandboxBackend, create_sandbox
from harness.tools import ToolExecutor
from tasks.generator import REPOS_DIR
from tracing.logger import TraceLogger

RUNS_DIR = Path("runs")


class RunRecord(BaseModel):
    """Canonical per-attempt log row written to runs/*.jsonl."""

    attempt_id: str
    supersedes_attempt_id: str | None = None
    timestamp_utc: str
    run_date: str
    task_id: str
    split: str
    difficulty: str
    bug_type: str
    pattern: str
    provider: str
    requested_model: str
    model_id: str
    seed: int
    sandbox_backend: str
    ablation: str = "none"
    memory_enabled: bool = False
    status: str  # "completed" | "infra_error"
    infra_error_type: str | None = None
    steps: int
    tokens_in: int
    tokens_out: int
    duration_s: float
    visible_passed: bool | None
    hidden_passed: bool | None
    tests_untouched: bool | None
    resolved: bool | None
    stopped_reason: str
    parse_errors: int = 0
    tool_errors: int = 0
    final_test_output: str = ""
    error: str | None = None
    trace_path: str


def append_run_record(record: RunRecord, log_path: Path) -> None:
    """Append one JSONL line to log_path without modifying existing records."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(record.model_dump_json() + "\n")


def run_attempt(
    *,
    task_id: str,
    agent: BaseAgent,
    llm: LLMClient,
    seed: int = 42,
    sandbox_backend: SandboxBackend = "auto",
    max_steps: int = 12,
    max_tokens: int = 25_000,
    controls=None,
    memory_hints: str = "",
    memory_enabled: bool = False,
    ablation: str = "none",
    log_path: Path = RUNS_DIR / "runs.jsonl",
    traces_dir: Path = RUNS_DIR / "traces",
    supersedes_attempt_id: str | None = None,
) -> RunRecord:
    """Execute one (task, agent, model, seed) attempt and append its RunRecord."""
    task_dir = REPOS_DIR / task_id
    task_meta = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc)
    safe_model = llm.model.replace(":", "_").replace("/", "_")
    attempt_id = f"{task_id}__{agent.pattern_name}__{safe_model}__s{seed}__{uuid.uuid4().hex[:8]}"
    trace_path = traces_dir / f"{attempt_id}.jsonl"
    tracer = TraceLogger(trace_path)

    t0 = time.monotonic()
    with create_sandbox(task_dir, backend=sandbox_backend) as sb:
        backend_used = type(sb).__name__
        tools = ToolExecutor(sb)
        try:
            agent_res = agent.run(
                task_meta=task_meta,
                llm=llm,
                tools=tools,
                tracer=tracer,
                attempt_id=attempt_id,
                max_steps=max_steps,
                max_tokens=max_tokens,
                controls=controls,
                memory_hints=memory_hints,
            )
        except LLMInfraError as exc:
            duration_s = round(time.monotonic() - t0, 3)
            tracer.log_event(
                {
                    "event_type": "infra_error",
                    "attempt_id": attempt_id,
                    "infra_error_type": exc.error_type,
                    "error": str(exc),
                }
            )
            record = RunRecord(
                attempt_id=attempt_id,
                supersedes_attempt_id=supersedes_attempt_id,
                timestamp_utc=now.isoformat(),
                run_date=now.date().isoformat(),
                task_id=task_meta["task_id"],
                split=task_meta["split"],
                difficulty=task_meta["difficulty"],
                bug_type=task_meta["bug_type"],
                pattern=agent.pattern_name,
                provider=llm.provider,
                requested_model=llm.model,
                model_id=llm.model,
                seed=seed,
                sandbox_backend=backend_used,
                ablation=ablation,
                memory_enabled=memory_enabled,
                status="infra_error",
                infra_error_type=exc.error_type,
                steps=0,
                tokens_in=0,
                tokens_out=0,
                duration_s=duration_s,
                visible_passed=None,
                hidden_passed=None,
                tests_untouched=None,
                resolved=None,
                stopped_reason="infra_error",
                error=str(exc),
                trace_path=trace_path.as_posix(),
            )
            append_run_record(record, log_path)
            return record

        verdict = sb.evaluate()
        duration_s = round(time.monotonic() - t0, 3)
        combined_test_out = (
            f"[visible passed={verdict.visible_passed}]\n{verdict.visible_output}\n"
            f"[hidden passed={verdict.hidden_passed}]\n{verdict.hidden_output}"
        ).strip()
        if verdict.tamper_details:
            combined_test_out = f"[TAMPER: {verdict.tamper_details}]\n" + combined_test_out

        tracer.log_event(
            {
                "event_type": "verdict",
                "attempt_id": attempt_id,
                "visible_passed": verdict.visible_passed,
                "hidden_passed": verdict.hidden_passed,
                "tests_untouched": verdict.tests_untouched,
                "resolved": verdict.resolved,
                "stopped_reason": agent_res.stopped_reason,
            }
        )

        record = RunRecord(
            attempt_id=attempt_id,
            supersedes_attempt_id=supersedes_attempt_id,
            timestamp_utc=now.isoformat(),
            run_date=now.date().isoformat(),
            task_id=task_meta["task_id"],
            split=task_meta["split"],
            difficulty=task_meta["difficulty"],
            bug_type=task_meta["bug_type"],
            pattern=agent.pattern_name,
            provider=llm.provider,
            requested_model=llm.model,
            model_id=agent_res.resolved_model_id,
            seed=seed,
            sandbox_backend=backend_used,
            ablation=ablation,
            memory_enabled=memory_enabled,
            status="completed",
            steps=agent_res.steps,
            tokens_in=agent_res.tokens_in,
            tokens_out=agent_res.tokens_out,
            duration_s=duration_s,
            visible_passed=verdict.visible_passed,
            hidden_passed=verdict.hidden_passed,
            tests_untouched=verdict.tests_untouched,
            resolved=verdict.resolved,
            stopped_reason=agent_res.stopped_reason,
            parse_errors=agent_res.parse_errors,
            tool_errors=agent_res.tool_errors,
            final_test_output=combined_test_out[:2000],
            trace_path=trace_path.as_posix(),
        )
        append_run_record(record, log_path)
        return record


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one ReAct baseline attempt on a task.")
    parser.add_argument("--task", required=True, help="Task ID, e.g. dev_01_intervals")
    parser.add_argument("--provider", choices=["gemini", "groq", "ollama"], required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--sandbox", choices=["auto", "docker", "subprocess"], default="auto")
    parser.add_argument("--max-steps", type=int, default=12)
    parser.add_argument("--max-tokens", type=int, default=25000)
    parser.add_argument("--out", type=Path, default=RUNS_DIR / "smoke.jsonl")
    args = parser.parse_args()

    agent = ReActAgent()
    with LLMClient(provider=args.provider, model=args.model, seed=args.seed) as llm:
        rec = run_attempt(
            task_id=args.task,
            agent=agent,
            llm=llm,
            seed=args.seed,
            sandbox_backend=args.sandbox,
            max_steps=args.max_steps,
            max_tokens=args.max_tokens,
            log_path=args.out,
        )
    print(rec.model_dump_json())


if __name__ == "__main__":
    main()
