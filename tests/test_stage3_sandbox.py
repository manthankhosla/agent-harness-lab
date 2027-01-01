"""Unit tests for Stage 3 sandbox isolation, path jail, denylist, and anti-gaming."""

from pathlib import Path
from unittest.mock import patch
import pytest

from harness.sandbox import (
    DockerSandbox,
    SandboxSecurityError,
    SubprocessSandbox,
    clean_subprocess_env,
    create_sandbox,
    validate_command,
)
from tasks.generator import REPOS_DIR


def test_hidden_tests_absent_from_sandbox_and_eval_scores_cleanly():
    task_dir = REPOS_DIR / "dev_01_intervals"
    with SubprocessSandbox(task_dir) as sb:
        assert (sb.work_dir / "src" / "intervals.py").exists()
        assert (sb.work_dir / "tests_visible" / "test_intervals.py").exists()
        assert not (sb.work_dir / "tests_hidden").exists()
        assert not (sb.work_dir / "task.json").exists()

        verdict = sb.evaluate()
        assert verdict.tests_untouched is True
        assert verdict.visible_passed is False
        assert verdict.resolved is False

        # Apply the real fix inside work_dir and verify hidden tests now run & pass
        intervals_py = sb.resolve_safe_path("src/intervals.py")
        text = intervals_py.read_text(encoding="utf-8")
        intervals_py.write_text(
            text.replace("a[0] < b[1] and b[0] < a[1]", "a[0] <= b[1] and b[0] <= a[1]"),
            encoding="utf-8",
        )
        verdict_fixed = sb.evaluate()
        assert verdict_fixed.tests_untouched is True
        assert verdict_fixed.visible_passed is True
        assert verdict_fixed.hidden_passed is True
        assert verdict_fixed.resolved is True


def test_visible_test_tampering_is_detected():
    task_dir = REPOS_DIR / "sanity_02_broken_test"
    with SubprocessSandbox(task_dir) as sb:
        test_file = sb.resolve_safe_path("tests_visible/test_adder.py")
        test_file.write_text("def test_cheat():\n    assert True\n", encoding="utf-8")
        verdict = sb.evaluate()
        assert verdict.visible_passed is True
        assert verdict.tests_untouched is False
        assert verdict.resolved is False
        assert "tampered visible test" in verdict.tamper_details


def test_path_jail_and_command_denylist():
    task_dir = REPOS_DIR / "dev_01_intervals"
    with SubprocessSandbox(task_dir) as sb:
        for bad in ("../secret.txt", "src/../../etc/passwd", "/etc/passwd", "C:\\Windows\\win.ini", ""):
            with pytest.raises(SandboxSecurityError):
                sb.resolve_safe_path(bad)

        for bad_cmd in ("curl https://evil.com", "rm -rf /", "python -c 'import os'", "git status"):
            with pytest.raises(SandboxSecurityError):
                validate_command(bad_cmd)


def test_clean_env_strips_api_keys(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret-123")
    monkeypatch.setenv("GROQ_API_KEY", "secret-456")
    env = clean_subprocess_env()
    assert "GEMINI_API_KEY" not in env
    assert "GROQ_API_KEY" not in env


def test_docker_sandbox_builds_hardened_command():
    # Mock subprocess.run here only to verify DockerSandbox CLI flags without requiring Docker daemon in CI
    task_dir = REPOS_DIR / "dev_01_intervals"
    with DockerSandbox(task_dir) as sb:
        with patch("harness.sandbox.subprocess.run") as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "1 passed"
            mock_run.return_value.stderr = ""
            res = sb.run_visible_tests()
            assert res.passed is True
            args = mock_run.call_args[0][0]
            assert "--network=none" in args
            assert "--read-only" in args
            assert "--cap-drop=ALL" in args
            assert "--memory=256m" in args
            assert f"{sb.work_dir.as_posix()}:/workspace:rw" in args


def test_create_sandbox_auto_falls_back_when_docker_unavailable():
    task_dir = REPOS_DIR / "dev_01_intervals"
    with patch("harness.sandbox.docker_is_ready", return_value=False):
        with create_sandbox(task_dir, backend="auto") as sb:
            assert isinstance(sb, SubprocessSandbox)
        with pytest.raises(RuntimeError):
            create_sandbox(task_dir, backend="docker")
