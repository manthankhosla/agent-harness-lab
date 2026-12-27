"""Unit and integrity checks for Stage 1 generated dev tasks."""

import json
from pathlib import Path

from tasks.generator import MANIFEST_PATH, REPOS_DIR, sha256_text, verify_spec
from tasks.specs_dev import DEV_SPECS


def test_manifest_matches_dev_specs():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    dev_tasks = [t for t in manifest["tasks"] if t["split"] == "dev"]
    assert len(dev_tasks) == len(DEV_SPECS) == 10
    bug_types = {t["bug_type"] for t in dev_tasks}
    assert bug_types == {
        "wrong_operator",
        "off_by_one",
        "missing_edge_case",
        "wrong_default",
        "state_mutation",
    }
    difficulties = {t["difficulty"] for t in manifest["tasks"]}
    assert difficulties == {"easy", "medium", "hard"}


def test_visible_hashes_and_clean_vs_buggy():
    for spec in DEV_SPECS:
        repo_dir = REPOS_DIR / spec.task_id
        meta = json.loads((repo_dir / "task.json").read_text(encoding="utf-8"))
        for rel_path, expected_hash in meta["visible_tests_sha256"].items():
            actual_hash = sha256_text((repo_dir / rel_path).read_text(encoding="utf-8"))
            assert actual_hash == expected_hash
        verify_spec(spec)
