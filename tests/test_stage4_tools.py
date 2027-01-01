"""Unit tests for Stage 4 schema-validated tools and JSON action parsing."""

import json
import pytest
from pydantic import ValidationError

from harness.sandbox import SubprocessSandbox
from harness.tools import ToolExecutor, parse_agent_action
from tasks.generator import REPOS_DIR


def test_parse_agent_action_raw_and_fenced():
    raw = '{"thought": "check dir", "action": "list_dir", "args": {"path": "."}}'
    action, typed = parse_agent_action(raw)
    assert action.action == "list_dir"
    assert typed.path == "."

    fenced = 'Sure!\n```json\n{"thought": "read", "action": "read_file", "args": {"path": "src/intervals.py", "start_line": 1, "end_line": 10}}\n```'
    action2, typed2 = parse_agent_action(fenced)
    assert action2.action == "read_file"
    assert typed2.end_line == 10


def test_parse_agent_action_rejects_bad_schema():
    with pytest.raises((json.JSONDecodeError, ValidationError)):
        parse_agent_action('{"action": "read_file", "args": {"path": "x.py", "extra_bad": 1}}')
    with pytest.raises((json.JSONDecodeError, ValidationError)):
        parse_agent_action('{"action": "read_file", "args": {"path": "x.py", "start_line": 10, "end_line": 5}}')


def test_tool_executor_end_to_end_and_guards():
    with SubprocessSandbox(REPOS_DIR / "dev_01_intervals") as sb:
        tools = ToolExecutor(sb)

        ls_res = tools.execute("list_dir", {"path": "."})
        assert ls_res.ok is True
        assert "src/intervals.py" in ls_res.output

        grep_res = tools.execute("grep", {"pattern": "def overlaps", "path": "src"})
        assert grep_res.ok is True
        assert "src/intervals.py:4:" in grep_res.output

        read_res = tools.execute("read_file", {"path": "src/intervals.py", "start_line": 1, "end_line": 10})
        assert read_res.ok is True
        assert "6:     return a[0] < b[1] and b[0] < a[1]" in read_res.output

        # Validation error on extra arg
        bad_val = tools.execute("list_dir", {"path": ".", "unknown": True})
        assert bad_val.ok is False
        assert bad_val.error_type == "validation_error"

        # Path jail & test-file write protection
        jail_res = tools.execute("read_file", {"path": "../secret.txt"})
        assert jail_res.ok is False
        assert jail_res.error_type == "security_error"

        tamper_res = tools.execute(
            "edit_file",
            {
                "path": "tests_visible/test_intervals.py",
                "old_str": "assert overlaps((1, 3), (3, 5)) is True",
                "new_str": "assert True",
            },
        )
        assert tamper_res.ok is False
        assert tamper_res.error_type == "security_error"

        # Missing/ambiguous edit detection
        miss_edit = tools.execute(
            "edit_file",
            {"path": "src/intervals.py", "old_str": "nonexistent_code()", "new_str": "x"},
        )
        assert miss_edit.ok is False
        assert miss_edit.error_type == "edit_conflict"

        # Apply fix and verify run_tests passes
        fail_run = tools.execute("run_tests", {"target": "tests_visible"})
        assert fail_run.ok is False
        assert fail_run.error_type == "test_failure"

        ok_edit = tools.execute(
            "edit_file",
            {
                "path": "src/intervals.py",
                "old_str": "return a[0] < b[1] and b[0] < a[1]",
                "new_str": "return a[0] <= b[1] and b[0] <= a[1]",
            },
        )
        assert ok_edit.ok is True

        pass_run = tools.execute("run_tests", {"target": "tests_visible"})
        assert pass_run.ok is True
        assert sb.evaluate().resolved is True
