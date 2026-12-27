"""Deterministic mini-repo generator and clean-vs-buggy integrity verifier."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from tasks.schema import TaskSpec
from tasks.specs_dev import DEV_SPECS
from tasks.specs_heldout import HELDOUT_SPECS
from tasks.specs_sanity import SANITY_SPECS
from tasks.specs_seed import SEED_SPECS

ROOT_DIR = Path(__file__).resolve().parent.parent
REPOS_DIR = ROOT_DIR / "tasks" / "repos"
MANIFEST_PATH = ROOT_DIR / "tasks" / "manifest.json"


def sha256_text(content: str) -> str:
    """Return hex SHA-256 of UTF-8 text using normalized LF newlines."""
    normalized = content.replace("\r\n", "\n")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def apply_bug_patches(spec: TaskSpec) -> dict[str, str]:
    """Inject each BugPatch into clean_files and verify exact replacement occurred."""
    buggy = dict(spec.clean_files)
    for patch in spec.bug_patches:
        source = buggy[patch.file_path]
        count = source.count(patch.clean_snippet)
        if count != 1:
            raise ValueError(
                f"{spec.task_id}: expected 1 match for patch in {patch.file_path}, found {count}"
            )
        buggy[patch.file_path] = source.replace(patch.clean_snippet, patch.buggy_snippet, 1)
    return buggy


def write_files(base_dir: Path, files: dict[str, str]) -> None:
    """Write {rel_path: content} under base_dir with LF line endings."""
    for rel_path, content in files.items():
        target = base_dir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def generate_task_repo(spec: TaskSpec, repos_dir: Path = REPOS_DIR) -> dict:
    """Generate one mini-repo directory on disk and return its manifest summary."""
    repo_dir = repos_dir / spec.task_id
    if repo_dir.exists():
        shutil.rmtree(repo_dir)
    repo_dir.mkdir(parents=True, exist_ok=True)

    buggy_files = apply_bug_patches(spec)
    write_files(repo_dir, buggy_files)
    write_files(repo_dir, spec.visible_tests)
    write_files(repo_dir, spec.hidden_tests)

    visible_hashes = {path: sha256_text(text) for path, text in sorted(spec.visible_tests.items())}
    meta = {
        "task_id": spec.task_id,
        "split": spec.split,
        "difficulty": spec.difficulty,
        "bug_type": spec.bug_type,
        "title": spec.title,
        "description": spec.description,
        "expected_solvable": spec.expected_solvable,
        "source_files": sorted(spec.clean_files.keys()),
        "visible_test_files": sorted(spec.visible_tests.keys()),
        "hidden_test_files": sorted(spec.hidden_tests.keys()),
        "visible_tests_sha256": visible_hashes,
        "notes": spec.notes,
    }
    (repo_dir / "task.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def _run_pytest(repo_dir: Path, *test_subdirs: str) -> tuple[bool, str]:
    """Run pytest inside repo_dir for one or more test subdirectories."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", *test_subdirs],
        cwd=repo_dir,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return proc.returncode == 0, (proc.stdout + proc.stderr).strip()


def verify_spec(spec: TaskSpec) -> None:
    """Verify clean/buggy behavior for both normal and unsolvable sanity tasks."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        clean_dir = tmp_path / "clean"
        write_files(clean_dir, spec.clean_files)
        write_files(clean_dir, spec.visible_tests)
        write_files(clean_dir, spec.hidden_tests)

        if not spec.expected_solvable:
            vis_ok, _ = _run_pytest(clean_dir, "tests_visible")
            if vis_ok:
                raise AssertionError(
                    f"{spec.task_id}: sanity task unexpectedly passed tests_visible"
                )
            return

        both_ok, both_out = _run_pytest(clean_dir, "tests_visible", "tests_hidden")
        if not both_ok:
            raise AssertionError(f"{spec.task_id}: clean reference failed!\n{both_out}")

        buggy_dir = tmp_path / "buggy"
        write_files(buggy_dir, apply_bug_patches(spec))
        write_files(buggy_dir, spec.visible_tests)
        write_files(buggy_dir, spec.hidden_tests)

        bug_vis_ok, _ = _run_pytest(buggy_dir, "tests_visible")
        if bug_vis_ok:
            raise AssertionError(f"{spec.task_id}: buggy version unexpectedly passed tests_visible")


def load_all_specs() -> list[TaskSpec]:
    """Return all 47 benchmark task specs across dev, memory_seed, held_out, and sanity."""
    return [*DEV_SPECS, *SEED_SPECS, *HELDOUT_SPECS, *SANITY_SPECS]


def build_all(verify: bool = False, workers: int = 4) -> list[dict]:
    """Generate all task repos and write tasks/manifest.json."""
    specs = load_all_specs()
    if verify:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(verify_spec, specs))

    manifest_entries = [generate_task_repo(spec) for spec in specs]
    split_counts: dict[str, int] = {}
    for entry in manifest_entries:
        split_counts[entry["split"]] = split_counts.get(entry["split"], 0) + 1

    manifest = {
        "total_tasks": len(manifest_entries),
        "split_counts": split_counts,
        "tasks": manifest_entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest_entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate and verify benchmark mini-repos.")
    parser.add_argument("--verify", action="store_true", help="Verify clean passes and buggy fails.")
    parser.add_argument("--workers", type=int, default=4, help="Parallel workers for --verify.")
    args = parser.parse_args()
    entries = build_all(verify=args.verify, workers=args.workers)
    print(f"Generated {len(entries)} tasks -> {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
