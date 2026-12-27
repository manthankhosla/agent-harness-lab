"""Schema definitions for synthetic bug-fixing benchmark tasks."""

from dataclasses import dataclass, field
from typing import Literal

BugType = Literal[
    "wrong_operator",
    "off_by_one",
    "missing_edge_case",
    "wrong_default",
    "state_mutation",
    "unsolvable",
    "broken_test",
]

Difficulty = Literal["easy", "medium", "hard"]
Split = Literal["dev", "memory_seed", "held_out", "sanity"]


@dataclass(frozen=True)
class BugPatch:
    """Single exact replacement that injects the task bug into clean source."""

    file_path: str
    clean_snippet: str
    buggy_snippet: str


@dataclass(frozen=True)
class TaskSpec:
    """Blueprint for one mini-repo benchmark task."""

    task_id: str
    split: Split
    difficulty: Difficulty
    bug_type: BugType
    title: str
    description: str
    clean_files: dict[str, str]
    bug_patches: list[BugPatch]
    visible_tests: dict[str, str]
    hidden_tests: dict[str, str]
    expected_solvable: bool = True
    notes: str = ""
