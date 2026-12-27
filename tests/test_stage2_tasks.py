"""Unit and integrity checks for the full 47-task Stage 2 benchmark."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json

from tasks.generator import MANIFEST_PATH, REPOS_DIR, load_all_specs, sha256_text, verify_spec


def test_manifest_split_and_balance():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["total_tasks"] == 47
    assert manifest["split_counts"] == {
        "dev": 10,
        "memory_seed": 10,
        "held_out": 25,
        "sanity": 2,
    }

    held_out = [t for t in manifest["tasks"] if t["split"] == "held_out"]
    bug_counts = Counter(t["bug_type"] for t in held_out)
    assert bug_counts == {
        "wrong_operator": 5,
        "off_by_one": 5,
        "missing_edge_case": 5,
        "wrong_default": 5,
        "state_mutation": 5,
    }
    diff_counts = Counter(t["difficulty"] for t in held_out)
    assert diff_counts == {"easy": 5, "medium": 10, "hard": 10}

    sanity = [t for t in manifest["tasks"] if t["split"] == "sanity"]
    assert all(t["expected_solvable"] is False for t in sanity)


def test_all_47_tasks_hashes_and_clean_vs_buggy():
    specs = load_all_specs()
    assert len({s.task_id for s in specs}) == 47
    for spec in specs:
        repo_dir = REPOS_DIR / spec.task_id
        meta = json.loads((repo_dir / "task.json").read_text(encoding="utf-8"))
        for rel_path, expected_hash in meta["visible_tests_sha256"].items():
            actual_hash = sha256_text((repo_dir / rel_path).read_text(encoding="utf-8"))
            assert actual_hash == expected_hash
        assert len(meta["hidden_test_files"]) >= 1

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(verify_spec, specs))
