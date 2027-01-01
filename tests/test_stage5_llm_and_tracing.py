"""Unit tests for Stage 5 LLM cache, rate limiter, infra errors, tracer, and replay."""

import json
import httpx
import pytest

from harness.cache import LLMCache
from harness.llm_client import LLMClient, LLMInfraError, RateLimiter
from tracing.logger import TraceLogger
from tracing.replay import format_trace


def test_rate_limiter_enforces_spacing():
    now = [0.0]
    sleeps: list[float] = []

    def fake_clock() -> float:
        return now[0]

    def fake_sleep(dt: float) -> None:
        sleeps.append(dt)
        now[0] += dt

    limiter = RateLimiter(rpm_limit=12.0, clock=fake_clock, sleeper=fake_sleep)
    limiter.wait_turn()
    now[0] += 1.0
    limiter.wait_turn()
    assert sleeps == [pytest.approx(4.0)]


def test_llm_client_caches_and_separates_429_infra_error(tmp_path):
    # Harness unit test using httpx.MockTransport (explicitly mocked transport)
    calls = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["count"] += 1
        if calls["count"] == 1:
            return httpx.Response(503, text="overloaded")
        if calls["count"] == 2:
            return httpx.Response(
                200,
                json={
                    "model": "llama-3.3-70b-versatile-2026",
                    "choices": [{"message": {"content": '{"thought":"ok","action":"finish","args":{"summary":"done"}}'}}],
                    "usage": {"prompt_tokens": 50, "completion_tokens": 20},
                },
            )
        return httpx.Response(429, text="daily quota exceeded")

    transport = httpx.MockTransport(handler)
    http = httpx.Client(transport=transport)
    cache = LLMCache(tmp_path / "cache.sqlite")
    client = LLMClient(
        provider="groq",
        model="llama-3.3-70b-versatile",
        api_key="test-key",
        rpm_limit=0,
        max_transient_retries=1,
        cache=cache,
        http_client=http,
        sleeper=lambda _: None,
    )

    msgs = [{"role": "user", "content": "fix bug"}]
    first = client.chat(msgs)
    assert first.cached is False
    assert first.resolved_model_id == "llama-3.3-70b-versatile-2026"
    assert first.tokens_in == 50 and first.tokens_out == 20
    assert calls["count"] == 2  # 503 retried once, then succeeded

    second = client.chat(msgs)
    assert second.cached is True
    assert second.latency_s == 0.0
    assert calls["count"] == 2  # served from disk cache

    with pytest.raises(LLMInfraError) as exc_info:
        client.chat([{"role": "user", "content": "new prompt"}])
    assert exc_info.value.error_type == "rate_limit"
    assert exc_info.value.status_code == 429


def test_trace_logger_and_offline_replay(tmp_path):
    trace_file = tmp_path / "sample_attempt.jsonl"
    logger = TraceLogger(trace_file)
    logger.log_step(
        attempt_id="att_1",
        step_index=1,
        agent_role="react",
        model_id="qwen2.5-coder:7b",
        prompt_messages=[{"role": "user", "content": "fix it"}],
        raw_response='{"thought":"list","action":"list_dir","args":{"path":"."}}',
        parsed_action={"thought": "list", "action": "list_dir", "args": {"path": "."}},
        tool_result={"ok": True, "tool": "list_dir", "output": "src/intervals.py", "error_type": None},
        tokens_in=100,
        tokens_out=25,
        latency_s=0.42,
        cached=False,
    )
    logger.log_event({"event_type": "verdict", "attempt_id": "att_1", "resolved": True})

    lines = trace_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["attempt_id"] == "att_1"

    rendered = format_trace(trace_file)
    assert "Step 1 [react]" in rendered
    assert "list_dir" in rendered
    assert '"resolved": true' in rendered
