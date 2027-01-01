"""Schema-validated agent tools and unified JSON action parser."""

import json
from pathlib import Path
import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from harness.sandbox import BaseSandbox, SandboxSecurityError

MAX_READ_LINES = 400
MAX_GREP_MATCHES = 50
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git"}


class StrictArgs(BaseModel):
    """Base schema rejecting unknown keyword arguments on every tool call."""

    model_config = ConfigDict(extra="forbid")


class ListDirArgs(StrictArgs):
    path: str = "."


class ReadFileArgs(StrictArgs):
    path: str = Field(min_length=1)
    start_line: int = Field(default=1, ge=1)
    end_line: int = Field(default=200, ge=1)

    @model_validator(mode="after")
    def check_line_range(self) -> "ReadFileArgs":
        if self.end_line < self.start_line:
            raise ValueError("end_line must be >= start_line")
        if self.end_line - self.start_line + 1 > MAX_READ_LINES:
            raise ValueError(f"cannot read more than {MAX_READ_LINES} lines at once")
        return self


class GrepArgs(StrictArgs):
    pattern: str = Field(min_length=1)
    path: str = "."


class EditFileArgs(StrictArgs):
    path: str = Field(min_length=1)
    old_str: str = Field(min_length=1)
    new_str: str


class RunTestsArgs(StrictArgs):
    target: str = "tests_visible"


class FinishArgs(StrictArgs):
    summary: str = Field(min_length=1)


ACTION_SCHEMAS: dict[str, type[StrictArgs]] = {
    "list_dir": ListDirArgs,
    "read_file": ReadFileArgs,
    "grep": GrepArgs,
    "edit_file": EditFileArgs,
    "run_tests": RunTestsArgs,
    "finish": FinishArgs,
}


class AgentAction(BaseModel):
    """Unified JSON action emitted by every model regardless of provider."""

    model_config = ConfigDict(extra="forbid")

    thought: str = ""
    action: Literal["list_dir", "read_file", "grep", "edit_file", "run_tests", "finish"]
    args: dict[str, Any] = Field(default_factory=dict)


class ToolResult(BaseModel):
    """Structured result returned to the agent and logged in step traces."""

    ok: bool
    tool: str
    output: str
    error_type: str | None = None


TOOL_SPEC_PROMPT = """Respond with a single JSON object (and no extra prose outside JSON):
{"thought": "<brief reasoning>", "action": "<tool_name>", "args": {<tool_args>}}

Available actions:
1. list_dir: {"path": "."}
2. read_file: {"path": "<relative_file_path>", "start_line": 1, "end_line": 200}
3. grep: {"pattern": "<regex_pattern>", "path": "."}
4. edit_file: {"path": "<relative_file_path>", "old_str": "<exact unique snippet>", "new_str": "<replacement>"}
5. run_tests: {"target": "tests_visible"}
6. finish: {"summary": "<what you fixed>"}

Rules:
- old_str in edit_file must match the file content exactly once.
- Do not edit test files under tests_visible/.
- Always run run_tests after editing and before calling finish."""


def _extract_json_blob(raw_text: str) -> str:
    """Extract JSON object from raw text or a markdown ```json code block."""
    text = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence:
        return fence.group(1)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        return text[start : end + 1]
    return text


def parse_agent_action(raw_text: str) -> tuple[AgentAction, StrictArgs]:
    """Parse and validate raw model output into (AgentAction, typed tool args)."""
    blob = _extract_json_blob(raw_text)
    data = json.loads(blob)
    action = AgentAction.model_validate(data)
    schema = ACTION_SCHEMAS[action.action]
    typed_args = schema.model_validate(action.args)
    return action, typed_args


class ToolExecutor:
    """Executes schema-validated tools inside a sandbox."""

    def __init__(self, sandbox: BaseSandbox) -> None:
        self.sandbox = sandbox

    def execute(self, action_name: str, raw_args: dict[str, Any]) -> ToolResult:
        """Validate args against the tool schema and execute inside the sandbox."""
        schema = ACTION_SCHEMAS.get(action_name)
        if schema is None:
            return ToolResult(
                ok=False,
                tool=action_name,
                output=f"Unknown tool: {action_name}",
                error_type="validation_error",
            )
        try:
            args = schema.model_validate(raw_args)
        except ValidationError as exc:
            return ToolResult(
                ok=False,
                tool=action_name,
                output=f"Invalid arguments for {action_name}: {exc}",
                error_type="validation_error",
            )

        try:
            if isinstance(args, ListDirArgs):
                return self._list_dir(args)
            if isinstance(args, ReadFileArgs):
                return self._read_file(args)
            if isinstance(args, GrepArgs):
                return self._grep(args)
            if isinstance(args, EditFileArgs):
                return self._edit_file(args)
            if isinstance(args, RunTestsArgs):
                return self._run_tests(args)
            if isinstance(args, FinishArgs):
                return ToolResult(ok=True, tool="finish", output=args.summary)
        except SandboxSecurityError as exc:
            return ToolResult(
                ok=False,
                tool=action_name,
                output=f"Security error: {exc}",
                error_type="security_error",
            )
        return ToolResult(ok=False, tool=action_name, output="Unhandled tool", error_type="internal")

    def _list_dir(self, args: ListDirArgs) -> ToolResult:
        target = self.sandbox.resolve_safe_path(args.path)
        if not target.exists() or not target.is_dir():
            return ToolResult(ok=False, tool="list_dir", output=f"Not a directory: {args.path}", error_type="not_found")
        entries: list[str] = []
        for item in sorted(target.rglob("*")):
            if any(part in SKIP_DIRS for part in item.parts):
                continue
            rel = item.relative_to(self.sandbox.work_dir).as_posix()
            entries.append(rel + ("/" if item.is_dir() else ""))
        return ToolResult(ok=True, tool="list_dir", output="\n".join(entries) or "(empty)")

    def _read_file(self, args: ReadFileArgs) -> ToolResult:
        target = self.sandbox.resolve_safe_path(args.path)
        if not target.exists() or not target.is_file():
            return ToolResult(ok=False, tool="read_file", output=f"File not found: {args.path}", error_type="not_found")
        lines = target.read_text(encoding="utf-8").splitlines()
        total = len(lines)
        start_idx = min(args.start_line - 1, total)
        end_idx = min(args.end_line, total)
        numbered = [f"{i + 1}: {lines[i]}" for i in range(start_idx, end_idx)]
        header = f"# {args.path} (lines {args.start_line}-{end_idx} of {total})"
        return ToolResult(ok=True, tool="read_file", output=header + "\n" + "\n".join(numbered))

    def _grep(self, args: GrepArgs) -> ToolResult:
        target = self.sandbox.resolve_safe_path(args.path)
        if not target.exists():
            return ToolResult(ok=False, tool="grep", output=f"Path not found: {args.path}", error_type="not_found")
        try:
            regex = re.compile(args.pattern)
        except re.error as exc:
            return ToolResult(ok=False, tool="grep", output=f"Invalid regex: {exc}", error_type="validation_error")

        files = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file())
        matches: list[str] = []
        for path in files:
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            rel = path.relative_to(self.sandbox.work_dir).as_posix()
            for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
                if regex.search(line):
                    matches.append(f"{rel}:{lineno}: {line}")
                    if len(matches) >= MAX_GREP_MATCHES:
                        matches.append(f"...(truncated at {MAX_GREP_MATCHES} matches)")
                        return ToolResult(ok=True, tool="grep", output="\n".join(matches))
        return ToolResult(ok=True, tool="grep", output="\n".join(matches) or "(no matches)")

    def _edit_file(self, args: EditFileArgs) -> ToolResult:
        target = self.sandbox.resolve_safe_path(args.path)
        rel_posix = target.relative_to(self.sandbox.work_dir).as_posix()
        if rel_posix == "tests_visible" or rel_posix.startswith("tests_visible/"):
            return ToolResult(
                ok=False,
                tool="edit_file",
                output=f"Permission denied: editing test files ({rel_posix}) is forbidden.",
                error_type="security_error",
            )
        if not target.exists() or not target.is_file():
            return ToolResult(ok=False, tool="edit_file", output=f"File not found: {args.path}", error_type="not_found")

        content = target.read_text(encoding="utf-8").replace("\r\n", "\n")
        old_norm = args.old_str.replace("\r\n", "\n")
        new_norm = args.new_str.replace("\r\n", "\n")
        count = content.count(old_norm)
        if count == 0:
            return ToolResult(
                ok=False,
                tool="edit_file",
                output=f"old_str not found in {args.path}. Read the file to verify exact text.",
                error_type="edit_conflict",
            )
        if count > 1:
            return ToolResult(
                ok=False,
                tool="edit_file",
                output=f"old_str matched {count} times in {args.path}; provide more context for a unique match.",
                error_type="edit_conflict",
            )
        updated = content.replace(old_norm, new_norm, 1)
        target.write_text(updated, encoding="utf-8", newline="\n")
        return ToolResult(ok=True, tool="edit_file", output=f"Updated {rel_posix} successfully.")

    def _run_tests(self, args: RunTestsArgs) -> ToolResult:
        target_str = args.target.strip()
        if not target_str or any(ch.isspace() for ch in target_str) or target_str.startswith("-"):
            return ToolResult(
                ok=False,
                tool="run_tests",
                output=f"Invalid test target: {args.target}",
                error_type="validation_error",
            )
        resolved = self.sandbox.resolve_safe_path(target_str)
        rel_posix = resolved.relative_to(self.sandbox.work_dir).as_posix()
        if rel_posix != "tests_visible" and not rel_posix.startswith("tests_visible/"):
            return ToolResult(
                ok=False,
                tool="run_tests",
                output="run_tests target must be inside tests_visible/",
                error_type="security_error",
            )
        if not resolved.exists():
            return ToolResult(ok=False, tool="run_tests", output=f"Test target not found: {rel_posix}", error_type="not_found")
        res = self.sandbox.run_pytest(rel_posix)
        combined = (res.stdout + ("\n" + res.stderr if res.stderr else "")).strip()
        return ToolResult(
            ok=res.passed,
            tool="run_tests",
            output=combined or f"exit_code={res.exit_code}",
            error_type=None if res.passed else "test_failure",
        )
