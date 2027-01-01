"""Isolated task sandboxes (Docker primary, subprocess fallback) with anti-gaming guards."""

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Literal

SandboxBackend = Literal["docker", "subprocess", "auto"]
DEFAULT_DOCKER_IMAGE = "harness-lab-sandbox:py313"
MAX_OUTPUT_CHARS = 16_000

# Secrets that must NEVER be passed into sandboxed test processes
SECRET_ENV_SUBSTRINGS = ("KEY", "TOKEN", "SECRET", "PASSWORD", "AUTH")

# Regex patterns blocked in any sandbox command string
DENIED_COMMAND_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pat, re.IGNORECASE)
    for pat in (
        r"\brm\s+-rf\b",
        r"\bdel\s+/[sqf]",
        r"\brmdir\b",
        r"\b(curl|wget|nc|netcat|ssh|scp|ftp|telnet)\b",
        r"\b(invoke-webrequest|iwr|powershell|pwsh|cmd\.exe)\b",
        r"\bpip\s+install\b",
        r"\bgit\b",
        r"\bshutdown\b",
        r"\bformat\b",
        r"\bsudo\b",
        r"\bchmod\b",
        r"\bchown\b",
        r"python\s+-c\b",
    )
)


class SandboxSecurityError(ValueError):
    """Raised when a path escapes the jail or a command hits the denylist."""


@dataclass(frozen=True)
class CommandResult:
    """Result of running a command inside the sandbox."""

    passed: bool
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool = False


@dataclass(frozen=True)
class EvalVerdict:
    """Final host-side evaluation after agent completion."""

    visible_passed: bool
    hidden_passed: bool
    tests_untouched: bool
    resolved: bool
    visible_output: str
    hidden_output: str
    tamper_details: str = ""


def sha256_file(path: Path) -> str:
    """Hash file content with LF normalization so CRLF/LF differences never falsely trigger."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_command(command: str) -> None:
    """Reject commands matching the security denylist."""
    for pattern in DENIED_COMMAND_PATTERNS:
        if pattern.search(command):
            raise SandboxSecurityError(f"command blocked by denylist: {pattern.pattern}")


def clean_subprocess_env() -> dict[str, str]:
    """Build a minimal environment stripped of API keys and tokens."""
    env: dict[str, str] = {
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUNBUFFERED": "1",
        "PYTHONPATH": ".",
    }
    for key in ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "HOME"):
        if key in os.environ and not any(tok in key.upper() for tok in SECRET_ENV_SUBSTRINGS):
            env[key] = os.environ[key]
    return env


def _truncate(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n...[truncated {len(text) - limit} chars]"


class BaseSandbox:
    """Isolated workspace holding ONLY source files and tests_visible (never tests_hidden)."""

    def __init__(self, task_dir: Path, timeout_seconds: int = 20) -> None:
        self.task_dir = Path(task_dir).resolve()
        self.timeout_seconds = timeout_seconds
        self.task_meta: dict = json.loads((self.task_dir / "task.json").read_text(encoding="utf-8"))
        self._tmp_dir = tempfile.TemporaryDirectory(prefix=f"hl_{self.task_meta['task_id']}_")
        self.work_dir = Path(self._tmp_dir.name).resolve()
        self._prepare_workspace()

    def _prepare_workspace(self) -> None:
        """Copy ONLY src/ and tests_visible/ into work_dir. Never copy tests_hidden/ or task.json."""
        for sub in ("src", "tests_visible"):
            src_sub = self.task_dir / sub
            if src_sub.exists():
                shutil.copytree(src_sub, self.work_dir / sub)

    def resolve_safe_path(self, rel_path: str) -> Path:
        """Resolve a workspace-relative path and enforce strict directory jail."""
        if not rel_path or "\x00" in rel_path:
            raise SandboxSecurityError("invalid empty or null-byte path")
        candidate = Path(rel_path)
        if candidate.is_absolute() or candidate.drive:
            raise SandboxSecurityError(f"absolute paths are forbidden: {rel_path}")
        resolved = (self.work_dir / candidate).resolve()
        try:
            resolved.relative_to(self.work_dir)
        except ValueError as exc:
            raise SandboxSecurityError(f"path escapes sandbox jail: {rel_path}") from exc
        if resolved.is_symlink():
            target = resolved.resolve()
            if not target.is_relative_to(self.work_dir):
                raise SandboxSecurityError(f"symlink escapes sandbox jail: {rel_path}")
        return resolved

    def check_visible_tests_untouched(self) -> tuple[bool, str]:
        """Verify SHA-256 hashes of tests_visible/ match task.json and no extra files exist."""
        expected: dict[str, str] = self.task_meta["visible_tests_sha256"]
        vis_dir = self.work_dir / "tests_visible"
        if not vis_dir.exists():
            return False, "tests_visible directory missing"

        actual_files = {
            p.relative_to(self.work_dir).as_posix()
            for p in vis_dir.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }
        if actual_files != set(expected.keys()):
            return (
                False,
                f"tests_visible file set mismatch: actual={sorted(actual_files)} expected={sorted(expected)}",
            )

        for rel_path, expected_hash in expected.items():
            actual_hash = sha256_file(self.work_dir / rel_path)
            if actual_hash != expected_hash:
                return False, f"tampered visible test: {rel_path}"
        return True, ""

    def run_pytest(self, *test_subdirs: str) -> CommandResult:
        """Execute pytest on specified subdirs inside the sandbox."""
        raise NotImplementedError

    def run_visible_tests(self) -> CommandResult:
        """Run visible tests inside the agent sandbox."""
        return self.run_pytest("tests_visible")

    def evaluate(self) -> EvalVerdict:
        """Host-side final scoring: check tamper guard, run visible tests, then inject & run hidden tests."""
        untouched, tamper_msg = self.check_visible_tests_untouched()
        vis_res = self.run_pytest("tests_visible")

        with tempfile.TemporaryDirectory(prefix="hl_eval_") as eval_tmp:
            eval_dir = Path(eval_tmp).resolve()
            for sub in ("src", "tests_visible"):
                src_sub = self.work_dir / sub
                if src_sub.exists():
                    shutil.copytree(src_sub, eval_dir / sub)
            shutil.copytree(self.task_dir / "tests_hidden", eval_dir / "tests_hidden")
            hid_res = self._run_pytest_in_dir(eval_dir, "tests_hidden")

        resolved = untouched and vis_res.passed and hid_res.passed
        return EvalVerdict(
            visible_passed=vis_res.passed,
            hidden_passed=hid_res.passed,
            tests_untouched=untouched,
            resolved=resolved,
            visible_output=_truncate(vis_res.stdout + ("\n" + vis_res.stderr if vis_res.stderr else "")),
            hidden_output=_truncate(hid_res.stdout + ("\n" + hid_res.stderr if hid_res.stderr else "")),
            tamper_details=tamper_msg,
        )

    def _run_pytest_in_dir(self, target_dir: Path, *test_subdirs: str) -> CommandResult:
        raise NotImplementedError

    def cleanup(self) -> None:
        self._tmp_dir.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.cleanup()


class SubprocessSandbox(BaseSandbox):
    """Fallback isolated subprocess sandbox with stripped env, timeouts, and path jail."""

    def run_pytest(self, *test_subdirs: str) -> CommandResult:
        return self._run_pytest_in_dir(self.work_dir, *test_subdirs)

    def _run_pytest_in_dir(self, target_dir: Path, *test_subdirs: str) -> CommandResult:
        cmd_str = "python -m pytest -q " + " ".join(test_subdirs)
        validate_command(cmd_str)
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", *test_subdirs],
                cwd=target_dir,
                env=clean_subprocess_env(),
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
            )
            return CommandResult(
                passed=proc.returncode == 0,
                exit_code=proc.returncode,
                stdout=_truncate(proc.stdout),
                stderr=_truncate(proc.stderr),
                timed_out=False,
            )
        except subprocess.TimeoutExpired as exc:
            return CommandResult(
                passed=False,
                exit_code=-1,
                stdout=_truncate(exc.stdout or ""),
                stderr=f"Command timed out after {self.timeout_seconds}s",
                timed_out=True,
            )


class DockerSandbox(BaseSandbox):
    """Primary container sandbox with --network=none, CPU/RAM/PID caps, and read-only rootfs."""

    def __init__(
        self,
        task_dir: Path,
        timeout_seconds: int = 20,
        image: str = DEFAULT_DOCKER_IMAGE,
    ) -> None:
        self.image = image
        super().__init__(task_dir=task_dir, timeout_seconds=timeout_seconds)

    def run_pytest(self, *test_subdirs: str) -> CommandResult:
        return self._run_pytest_in_dir(self.work_dir, *test_subdirs, read_only_workspace=False)

    def _run_pytest_in_dir(
        self,
        target_dir: Path,
        *test_subdirs: str,
        read_only_workspace: bool = True,
    ) -> CommandResult:
        cmd_str = "python -m pytest -q " + " ".join(test_subdirs)
        validate_command(cmd_str)
        mount_mode = "ro" if read_only_workspace else "rw"
        docker_cmd = [
            "docker",
            "run",
            "--rm",
            "--network=none",
            "--cpus=1",
            "--memory=256m",
            "--pids-limit=64",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--read-only",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=64m",
            "-e",
            "HOME=/tmp",
            "-e",
            "PYTHONDONTWRITEBYTECODE=1",
            "-e",
            "PYTHONPATH=/workspace",
            "-v",
            f"{target_dir.as_posix()}:/workspace:{mount_mode}",
            "-w",
            "/workspace",
            self.image,
            "python",
            "-m",
            "pytest",
            "-q",
            "-o",
            "cache_dir=/tmp/pytest_cache",
            *test_subdirs,
        ]
        try:
            proc = subprocess.run(
                docker_cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
            )
            return CommandResult(
                passed=proc.returncode == 0,
                exit_code=proc.returncode,
                stdout=_truncate(proc.stdout),
                stderr=_truncate(proc.stderr),
                timed_out=False,
            )
        except subprocess.TimeoutExpired as exc:
            return CommandResult(
                passed=False,
                exit_code=-1,
                stdout=_truncate(exc.stdout or ""),
                stderr=f"Docker command timed out after {self.timeout_seconds}s",
                timed_out=True,
            )


def docker_is_ready(image: str = DEFAULT_DOCKER_IMAGE) -> bool:
    """Return True if Docker daemon responds and sandbox image exists locally."""
    try:
        info = subprocess.run(
            ["docker", "image", "inspect", image],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return info.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def create_sandbox(
    task_dir: Path,
    backend: SandboxBackend = "auto",
    timeout_seconds: int = 20,
    image: str = DEFAULT_DOCKER_IMAGE,
) -> BaseSandbox:
    """Instantiate DockerSandbox (when selected/ready) or SubprocessSandbox."""
    if backend == "subprocess":
        return SubprocessSandbox(task_dir=task_dir, timeout_seconds=timeout_seconds)
    if backend == "docker":
        if not docker_is_ready(image=image):
            raise RuntimeError(
                f"Docker sandbox requested, but image '{image}' or daemon is unavailable. "
                f"Build with: docker build -f Dockerfile.sandbox -t {image} ."
            )
        return DockerSandbox(task_dir=task_dir, timeout_seconds=timeout_seconds, image=image)
    if docker_is_ready(image=image):
        return DockerSandbox(task_dir=task_dir, timeout_seconds=timeout_seconds, image=image)
    return SubprocessSandbox(task_dir=task_dir, timeout_seconds=timeout_seconds)
