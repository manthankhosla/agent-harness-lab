"""Unit tests for Stage 6 ReAct baseline and runner (scripted fake LLM in unit tests only)."""

import json
import httpx

from agents.react import ReActAgent
from harness.cache import LLMCache
from harness.llm_client import LLMClient
from harness.runner import run_attempt


def _make_scripted_llm(tmp_path, replies: list[str] | None = None, status_codes: list[int] | None = None) -> LLMClient:
    # Harness unit test using httpx.MockTransport (explicitly mocked transport)
    idx = {"i": 0}
    replies = replies or []
    status_codes = status_codes or []

    def handler(request: httpx.Request) -> httpx.Response:
        i = idx["i"]
        idx["i"] += 1
        if i < len(status_codes) and status_codes[i] != 200:
            return httpx.Response(status_codes[i], text="rate limit")
        content = replies[min(i, len(replies) - 1)]
        return httpx.Response(
            200,
            json={
                "model": "scripted-unit-test-model",
                "choices": [{"message": {"content": content}}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 30},
            },
        )

    http = httpx.Client(transport=httpx.MockTransport(handler))
    return LLMClient(
        provider="ollama",
        model="scripted",
        rpm_limit=0,
        cache=LLMCache(tmp_path / "cache.sqlite"),
        http_client=http,
        sleeper=lambda _: None,
    )


def test_react_agent_solves_dev_task_and_logs_record(tmp_path):
    replies = [
        json.dumps({"thought": "read source", "action": "read_file", "args": {"path": "src/intervals.py", "start_line": 1, "end_line": 30}}),
        json.dumps(
            {
                "thought": "fix <= operator",
                "action": "edit_file",
                "args": {
                    "path": "src/intervals.py",
                    "old_str": "return a[0] < b[1] and b[0] < a[1]",
                    "new_str": "return a[0] <= b[1] and b[0] <= a[1]",
                },
            }
        ),
        json.dumps({"thought": "run tests", "action": "run_tests", "args": {"target": "tests_visible"}}),
        json.dumps({"thought": "done", "action": "finish", "args": {"summary": "Changed < to <= in overlaps()"}}),
    ]
    llm = _make_scripted_llm(tmp_path, replies=replies)
    log_path = tmp_path / "runs.jsonl"
    rec = run_attempt(
        task_id="dev_01_intervals",
        agent=ReActAgent(),
        llm=llm,
        seed=1,
        sandbox_backend="subprocess",
        log_path=log_path,
        traces_dir=tmp_path / "traces",
    )
    assert rec.status == "completed"
    assert rec.resolved is True
    assert rec.visible_passed is True
    assert rec.hidden_passed is True
    assert rec.tests_untouched is True
    assert rec.steps == 4
    assert rec.tokens_in == 400 and rec.tokens_out == 120
    assert log_path.exists()


def test_runner_records_429_as_infra_error_not_resolved_false(tmp_path):
    llm = _make_scripted_llm(tmp_path, status_codes=[429])
    log_path = tmp_path / "runs.jsonl"
    rec = run_attempt(
        task_id="dev_01_intervals",
        agent=ReActAgent(),
        llm=llm,
        seed=1,
        sandbox_backend="subprocess",
        log_path=log_path,
        traces_dir=tmp_path / "traces",
    )
    assert rec.status == "infra_error"
    assert rec.infra_error_type == "rate_limit"
    assert rec.resolved is None
