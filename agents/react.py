"""Single-agent ReAct baseline implemented from scratch."""

import json
from typing import Any

from pydantic import ValidationError

from agents.base import AgentRunResult, BaseAgent
from harness.llm_client import LLMClient
from harness.tools import TOOL_SPEC_PROMPT, ToolExecutor, parse_agent_action
from tracing.logger import TraceLogger

REACT_SYSTEM_PROMPT = f"""You are a Python debugging agent fixing a bug in a small repository.
{TOOL_SPEC_PROMPT}"""


class ReActAgent(BaseAgent):
    """Single-agent loop: observe -> think/act JSON -> tool feedback -> repeat."""

    pattern_name = "react"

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
        listing = tools.execute("list_dir", {"path": "."}).output
        task_prompt = (
            f"Task: {task_meta['title']}\n"
            f"Description: {task_meta['description']}\n"
            f"Repository files:\n{listing}\n\n"
            f"Inspect the files above, fix the bug in src/, and verify with run_tests."
        )
        if memory_hints:
            task_prompt += f"\n\nLessons from prior tasks:\n{memory_hints}"

        messages: list[dict[str, str]] = [
            {"role": "system", "content": REACT_SYSTEM_PROMPT},
            {"role": "user", "content": task_prompt},
        ]

        tokens_in = 0
        tokens_out = 0
        parse_errors = 0
        tool_errors = 0
        resolved_model_id = llm.model
        last_action = ""
        finish_summary = ""
        stopped_reason = "step_budget"

        for step_idx in range(1, max_steps + 1):
            if controls is not None:
                messages = controls.maybe_compact(messages, tokens_in + tokens_out)

            resp = llm.chat(messages, max_tokens=768)
            tokens_in += resp.tokens_in
            tokens_out += resp.tokens_out
            resolved_model_id = resp.resolved_model_id

            try:
                action, typed_args = parse_agent_action(resp.text)
            except (json.JSONDecodeError, ValidationError, ValueError) as exc:
                parse_errors += 1
                err_msg = f"Invalid JSON action ({type(exc).__name__}): {exc}. Reply with ONLY valid JSON."
                tracer.log_step(
                    attempt_id=attempt_id,
                    step_index=step_idx,
                    agent_role=self.pattern_name,
                    model_id=resolved_model_id,
                    prompt_messages=list(messages),
                    raw_response=resp.text,
                    parsed_action=None,
                    tool_result={"ok": False, "tool": "parse", "output": err_msg, "error_type": "parse_error"},
                    tokens_in=resp.tokens_in,
                    tokens_out=resp.tokens_out,
                    latency_s=resp.latency_s,
                    cached=resp.cached,
                )
                messages.append({"role": "assistant", "content": resp.text})
                messages.append({"role": "user", "content": err_msg})
                if tokens_in + tokens_out >= max_tokens:
                    stopped_reason = "token_budget"
                    break
                continue

            last_action = action.action
            if action.action == "finish" and controls is not None:
                allowed, gate_msg = controls.check_finish_allowed()
                if not allowed:
                    tool_errors += 1
                    res_dict = {"ok": False, "tool": "finish", "output": gate_msg, "error_type": "verification_gate"}
                    tracer.log_step(
                        attempt_id=attempt_id,
                        step_index=step_idx,
                        agent_role=self.pattern_name,
                        model_id=resolved_model_id,
                        prompt_messages=list(messages),
                        raw_response=resp.text,
                        parsed_action=action.model_dump(),
                        tool_result=res_dict,
                        tokens_in=resp.tokens_in,
                        tokens_out=resp.tokens_out,
                        latency_s=resp.latency_s,
                        cached=resp.cached,
                    )
                    messages.append({"role": "assistant", "content": resp.text})
                    messages.append({"role": "user", "content": f"Tool error: {gate_msg}"})
                    if tokens_in + tokens_out >= max_tokens:
                        stopped_reason = "token_budget"
                        break
                    continue

            tool_res = tools.execute(action.action, typed_args.model_dump())
            if not tool_res.ok:
                tool_errors += 1
            if controls is not None:
                controls.observe_tool(action.action, typed_args.model_dump(), tool_res)

            tracer.log_step(
                attempt_id=attempt_id,
                step_index=step_idx,
                agent_role=self.pattern_name,
                model_id=resolved_model_id,
                prompt_messages=list(messages),
                raw_response=resp.text,
                parsed_action=action.model_dump(),
                tool_result=tool_res.model_dump(),
                tokens_in=resp.tokens_in,
                tokens_out=resp.tokens_out,
                latency_s=resp.latency_s,
                cached=resp.cached,
            )

            if action.action == "finish":
                finish_summary = tool_res.output
                stopped_reason = "finished"
                return AgentRunResult(
                    steps=step_idx,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    resolved_model_id=resolved_model_id,
                    stopped_reason=stopped_reason,
                    finish_summary=finish_summary,
                    parse_errors=parse_errors,
                    tool_errors=tool_errors,
                    last_action=last_action,
                )

            if controls is not None and controls.is_loop_detected():
                stopped_reason = "loop_detected"
                return AgentRunResult(
                    steps=step_idx,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    resolved_model_id=resolved_model_id,
                    stopped_reason=stopped_reason,
                    finish_summary=finish_summary,
                    parse_errors=parse_errors,
                    tool_errors=tool_errors,
                    last_action=last_action,
                )

            messages.append({"role": "assistant", "content": resp.text})
            obs = f"Tool[{tool_res.tool}] ok={tool_res.ok}:\n{tool_res.output}"
            messages.append({"role": "user", "content": obs})

            if tokens_in + tokens_out >= max_tokens:
                stopped_reason = "token_budget"
                return AgentRunResult(
                    steps=step_idx,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    resolved_model_id=resolved_model_id,
                    stopped_reason=stopped_reason,
                    finish_summary=finish_summary,
                    parse_errors=parse_errors,
                    tool_errors=tool_errors,
                    last_action=last_action,
                )

        return AgentRunResult(
            steps=max_steps,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            resolved_model_id=resolved_model_id,
            stopped_reason=stopped_reason,
            finish_summary=finish_summary,
            parse_errors=parse_errors,
            tool_errors=tool_errors,
            last_action=last_action,
        )
