"""Blueprints for the 10 memory_seed mini-repos (used ONLY to populate cross-task memory)."""

from tasks.schema import BugPatch, TaskSpec

SEED_SPECS: list[TaskSpec] = [
    TaskSpec(
        task_id="seed_01_discount_tier",
        split="memory_seed",
        difficulty="easy",
        bug_type="wrong_operator",
        title="Include boundary threshold in discount tier",
        description="Fix tier_discount so totals >= 100.0 receive the 15% discount.",
        clean_files={
            "src/__init__.py": "",
            "src/pricing.py": '''"""Tiered order discount calculator."""


def tier_discount(subtotal: float) -> float:
    """Return discount rate: 15% for >=100, 5% for >=50, else 0%."""
    if subtotal < 0:
        raise ValueError("subtotal cannot be negative")
    if subtotal >= 100.0:
        return 0.15
    if subtotal >= 50.0:
        return 0.05
    return 0.0
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/pricing.py",
                clean_snippet="    if subtotal >= 100.0:",
                buggy_snippet="    if subtotal > 100.0:",
            )
        ],
        visible_tests={
            "tests_visible/test_pricing.py": '''from src.pricing import tier_discount


def test_exact_hundred_gets_fifteen_percent():
    assert tier_discount(100.0) == 0.15
    assert tier_discount(50.0) == 0.05
'''
        },
        hidden_tests={
            "tests_hidden/test_pricing_hidden.py": '''import pytest
from src.pricing import tier_discount


def test_tiers_and_validation():
    assert tier_discount(0.0) == 0.0
    assert tier_discount(49.99) == 0.0
    assert tier_discount(99.99) == 0.05
    assert tier_discount(250.0) == 0.15
    with pytest.raises(ValueError):
        tier_discount(-1.0)
'''
        },
    ),
    TaskSpec(
        task_id="seed_02_ring_buffer",
        split="memory_seed",
        difficulty="easy",
        bug_type="off_by_one",
        title="Fix RingBuffer full capacity check",
        description="Allow RingBuffer to store full capacity items before overwriting oldest.",
        clean_files={
            "src/__init__.py": "",
            "src/ring.py": '''"""Fixed-capacity FIFO ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self._buf: list[object] = []

    def push(self, item: object) -> None:
        if len(self._buf) >= self.capacity:
            self._buf.pop(0)
        self._buf.append(item)

    def items(self) -> list[object]:
        return list(self._buf)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/ring.py",
                clean_snippet="        if len(self._buf) >= self.capacity:",
                buggy_snippet="        if len(self._buf) >= self.capacity - 1:",
            )
        ],
        visible_tests={
            "tests_visible/test_ring.py": '''from src.ring import RingBuffer


def test_holds_full_capacity():
    rb = RingBuffer(3)
    rb.push("a")
    rb.push("b")
    rb.push("c")
    assert rb.items() == ["a", "b", "c"]
'''
        },
        hidden_tests={
            "tests_hidden/test_ring_hidden.py": '''from src.ring import RingBuffer


def test_overwrite_and_capacity_one():
    rb = RingBuffer(2)
    for x in [1, 2, 3, 4]:
        rb.push(x)
    assert rb.items() == [3, 4]

    one = RingBuffer(1)
    one.push(10)
    assert one.items() == [10]
    one.push(20)
    assert one.items() == [20]
'''
        },
    ),
    TaskSpec(
        task_id="seed_03_csv_row",
        split="memory_seed",
        difficulty="easy",
        bug_type="missing_edge_case",
        title="Handle empty string in simple CSV row parser",
        description="Return an empty list for blank CSV lines instead of [''].",
        clean_files={
            "src/__init__.py": "",
            "src/csv_line.py": '''"""Minimal single-line CSV field splitter."""


def split_csv_row(line: str) -> list[str]:
    """Split comma-separated fields; blank line yields empty list."""
    stripped = line.rstrip("\\r\\n")
    if not stripped:
        return []
    return [part.strip() for part in stripped.split(",")]
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/csv_line.py",
                clean_snippet='''    if not stripped:
        return []
    return [part.strip() for part in stripped.split(",")]''',
                buggy_snippet='    return [part.strip() for part in stripped.split(",")]',
            )
        ],
        visible_tests={
            "tests_visible/test_csv_line.py": '''from src.csv_line import split_csv_row


def test_empty_line_returns_empty_list():
    assert split_csv_row("") == []
    assert split_csv_row("a, b, c") == ["a", "b", "c"]
'''
        },
        hidden_tests={
            "tests_hidden/test_csv_line_hidden.py": '''from src.csv_line import split_csv_row


def test_newline_and_trailing_empty_field():
    assert split_csv_row("\\n") == []
    assert split_csv_row("x,y,\\n") == ["x", "y", ""]
'''
        },
    ),
    TaskSpec(
        task_id="seed_04_window_opts",
        split="memory_seed",
        difficulty="medium",
        bug_type="wrong_default",
        title="Default WindowOptions inclusive flag to True",
        description="Fix WindowOptions default so range_contains includes both endpoints by default.",
        clean_files={
            "src/__init__.py": "",
            "src/options.py": '''"""Window boundary options."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WindowOptions:
    inclusive: bool = True
''',
            "src/window.py": '''"""Numeric range helper."""

from src.options import WindowOptions


def range_contains(value: float, low: float, high: float, opts: WindowOptions | None = None) -> bool:
    cfg = opts or WindowOptions()
    if cfg.inclusive:
        return low <= value <= high
    return low < value < high
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/options.py",
                clean_snippet="    inclusive: bool = True",
                buggy_snippet="    inclusive: bool = False",
            )
        ],
        visible_tests={
            "tests_visible/test_window.py": '''from src.window import range_contains


def test_default_is_inclusive():
    assert range_contains(10, 0, 10) is True
    assert range_contains(0, 0, 10) is True
'''
        },
        hidden_tests={
            "tests_hidden/test_window_hidden.py": '''from src.options import WindowOptions
from src.window import range_contains


def test_explicit_exclusive_and_outside():
    assert range_contains(10, 0, 10, WindowOptions(inclusive=False)) is False
    assert range_contains(11, 0, 10) is False
'''
        },
    ),
    TaskSpec(
        task_id="seed_05_tag_registry",
        split="memory_seed",
        difficulty="medium",
        bug_type="state_mutation",
        title="Return defensive copy from TagIndex.tags_for",
        description="Prevent callers mutating the list returned by tags_for from corrupting stored tags.",
        clean_files={
            "src/__init__.py": "",
            "src/store.py": '''"""In-memory tag storage."""


class TagStore:
    def __init__(self) -> None:
        self._data: dict[str, list[str]] = {}

    def add(self, item: str, tag: str) -> None:
        tags = self._data.setdefault(item, [])
        if tag not in tags:
            tags.append(tag)

    def get(self, item: str) -> list[str]:
        return list(self._data.get(item, []))
''',
            "src/index.py": '''"""High-level tag index API."""

from src.store import TagStore


class TagIndex:
    def __init__(self) -> None:
        self._store = TagStore()

    def tag(self, item: str, *tags: str) -> None:
        for t in tags:
            self._store.add(item, t)

    def tags_for(self, item: str) -> list[str]:
        return self._store.get(item)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/store.py",
                clean_snippet="        return list(self._data.get(item, []))",
                buggy_snippet="        return self._data.setdefault(item, [])",
            )
        ],
        visible_tests={
            "tests_visible/test_index.py": '''from src.index import TagIndex


def test_mutating_returned_tags_does_not_leak():
    idx = TagIndex()
    idx.tag("doc1", "python")
    view = idx.tags_for("doc1")
    view.append("corrupted")
    assert idx.tags_for("doc1") == ["python"]
'''
        },
        hidden_tests={
            "tests_hidden/test_index_hidden.py": '''from src.index import TagIndex


def test_missing_item_and_deduplication():
    idx = TagIndex()
    missing = idx.tags_for("unknown")
    missing.append("x")
    assert idx.tags_for("unknown") == []
    idx.tag("a", "t1", "t1", "t2")
    assert idx.tags_for("a") == ["t1", "t2"]
'''
        },
    ),
    TaskSpec(
        task_id="seed_06_semver",
        split="memory_seed",
        difficulty="medium",
        bug_type="wrong_operator",
        title="Fix minimum version check in satisfies_min",
        description="Fix satisfies_min so a version equal to min_version passes.",
        clean_files={
            "src/__init__.py": "",
            "src/parser.py": '''"""Semantic version string parser."""


def parse_semver(version: str) -> tuple[int, int, int]:
    parts = version.lstrip("v").split(".")
    if len(parts) != 3:
        raise ValueError(f"invalid semver: {version}")
    return int(parts[0]), int(parts[1]), int(parts[2])
''',
            "src/semver.py": '''"""Semantic version comparator."""

from src.parser import parse_semver


def satisfies_min(current: str, minimum: str) -> bool:
    """Return True if current >= minimum."""
    return parse_semver(current) >= parse_semver(minimum)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/semver.py",
                clean_snippet="    return parse_semver(current) >= parse_semver(minimum)",
                buggy_snippet="    return parse_semver(current) > parse_semver(minimum)",
            )
        ],
        visible_tests={
            "tests_visible/test_semver.py": '''from src.semver import satisfies_min


def test_exact_minimum_passes():
    assert satisfies_min("1.2.0", "1.2.0") is True
    assert satisfies_min("1.10.0", "1.2.0") is True
'''
        },
        hidden_tests={
            "tests_hidden/test_semver_hidden.py": '''import pytest
from src.semver import satisfies_min


def test_prefix_and_below_min():
    assert satisfies_min("v2.0.0", "1.9.9") is True
    assert satisfies_min("1.2.3", "1.2.4") is False
    with pytest.raises(ValueError):
        satisfies_min("1.2", "1.0.0")
'''
        },
    ),
    TaskSpec(
        task_id="seed_07_word_wrap",
        split="memory_seed",
        difficulty="medium",
        bug_type="off_by_one",
        title="Account for joining space in word wrapper",
        description="Fix line width calculation so joined words never exceed max_width.",
        clean_files={
            "src/__init__.py": "",
            "src/measure.py": '''"""Line length measurement helper."""


def fits_with_word(current_len: int, word_len: int, max_width: int) -> bool:
    if current_len == 0:
        return word_len <= max_width
    return current_len + 1 + word_len <= max_width
''',
            "src/wrapper.py": '''"""Greedy word wrapper."""

from src.measure import fits_with_word


def wrap_words(text: str, max_width: int) -> list[str]:
    if max_width < 1:
        raise ValueError("max_width must be >= 1")
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current: list[str] = []
    cur_len = 0
    for word in words:
        if fits_with_word(cur_len, len(word), max_width):
            cur_len = len(word) if cur_len == 0 else cur_len + 1 + len(word)
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
            cur_len = len(word)
    if current:
        lines.append(" ".join(current))
    return lines
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/measure.py",
                clean_snippet="    return current_len + 1 + word_len <= max_width",
                buggy_snippet="    return current_len + word_len <= max_width",
            )
        ],
        visible_tests={
            "tests_visible/test_wrapper.py": '''from src.wrapper import wrap_words


def test_lines_respect_width():
    lines = wrap_words("hi you", max_width=5)
    assert lines == ["hi", "you"]
    assert all(len(line) <= 5 for line in lines)
'''
        },
        hidden_tests={
            "tests_hidden/test_wrapper_hidden.py": '''from src.wrapper import wrap_words


def test_exact_boundary_and_empty():
    assert wrap_words("", max_width=10) == []
    lines = wrap_words("abc de fg", max_width=6)
    assert lines == ["abc de", "fg"]
    assert all(len(line) <= 6 for line in lines)
'''
        },
    ),
    TaskSpec(
        task_id="seed_08_env_expand",
        split="memory_seed",
        difficulty="hard",
        bug_type="missing_edge_case",
        title="Use fallback default when env var is missing or empty",
        description="Fix ${VAR:-default} template expansion when VAR is present in env with an empty string value.",
        clean_files={
            "src/__init__.py": "",
            "src/tokens.py": '''"""Template token parser for ${VAR:-default}."""

import re

PATTERN = re.compile(r"\\$\\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\\}")
''',
            "src/expander.py": '''"""Environment template expander."""

from src.tokens import PATTERN


def expand_env(template: str, env: dict[str, str]) -> str:
    """Expand ${VAR} and ${VAR:-default}; empty string triggers :-default."""

    def replace(match: object) -> str:
        name = match.group(1)
        default = match.group(2)
        val = env.get(name)
        if default is not None:
            return val if val else default
        return val if val is not None else ""

    return PATTERN.sub(replace, template)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/expander.py",
                clean_snippet='''        if default is not None:
            return val if val else default''',
                buggy_snippet='''        if default is not None:
            return val if val is not None else default''',
            )
        ],
        visible_tests={
            "tests_visible/test_expander.py": '''from src.expander import expand_env


def test_empty_env_uses_colon_dash_default():
    assert expand_env("port=${PORT:-8080}", {"PORT": ""}) == "port=8080"
    assert expand_env("port=${PORT:-8080}", {}) == "port=8080"
'''
        },
        hidden_tests={
            "tests_hidden/test_expander_hidden.py": '''from src.expander import expand_env


def test_plain_var_and_populated_var():
    assert expand_env("host=${HOST:-localhost}:${PORT}", {"HOST": "db", "PORT": "5432"}) == "host=db:5432"
    assert expand_env("x=${MISSING}", {}) == "x="
'''
        },
    ),
    TaskSpec(
        task_id="seed_09_task_queue",
        split="memory_seed",
        difficulty="hard",
        bug_type="wrong_default",
        title="Eliminate shared mutable metadata default in Job",
        description="Fix Job creation so metadata dicts are not shared across queued jobs.",
        clean_files={
            "src/__init__.py": "",
            "src/job.py": '''"""Queued background job model."""


class Job:
    def __init__(self, name: str, priority: int = 0, metadata: dict | None = None) -> None:
        self.name = name
        self.priority = priority
        self.metadata: dict = dict(metadata) if metadata is not None else {}
''',
            "src/queue.py": '''"""Priority job queue."""

from src.job import Job


class JobQueue:
    def __init__(self) -> None:
        self._jobs: list[Job] = []

    def enqueue(self, job: Job) -> None:
        self._jobs.append(job)

    def pop_next(self) -> Job | None:
        if not self._jobs:
            return None
        best_idx = max(range(len(self._jobs)), key=lambda i: self._jobs[i].priority)
        return self._jobs.pop(best_idx)
''',
            "src/worker.py": '''"""Job tagging and dispatch helper."""

from src.job import Job
from src.queue import JobQueue


def submit_tagged(queue: JobQueue, name: str, tag: str, priority: int = 0) -> Job:
    job = Job(name=name, priority=priority)
    job.metadata["tag"] = tag
    queue.enqueue(job)
    return job
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/job.py",
                clean_snippet='''    def __init__(self, name: str, priority: int = 0, metadata: dict | None = None) -> None:
        self.name = name
        self.priority = priority
        self.metadata: dict = dict(metadata) if metadata is not None else {}''',
                buggy_snippet='''    def __init__(self, name: str, priority: int = 0, metadata: dict = {}) -> None:
        self.name = name
        self.priority = priority
        self.metadata = metadata''',
            )
        ],
        visible_tests={
            "tests_visible/test_worker.py": '''from src.job import Job
from src.queue import JobQueue
from src.worker import submit_tagged


def test_job_metadata_isolated():
    q = JobQueue()
    j1 = submit_tagged(q, "first", "billing", priority=1)
    j2 = Job("plain", priority=2)
    assert j1.metadata == {"tag": "billing"}
    assert j2.metadata == {}
'''
        },
        hidden_tests={
            "tests_hidden/test_worker_hidden.py": '''from src.queue import JobQueue
from src.worker import submit_tagged


def test_priority_order_and_separate_tags():
    q = JobQueue()
    submit_tagged(q, "low", "a", priority=1)
    submit_tagged(q, "high", "b", priority=5)
    first = q.pop_next()
    second = q.pop_next()
    assert first.name == "high" and first.metadata == {"tag": "b"}
    assert second.name == "low" and second.metadata == {"tag": "a"}
'''
        },
    ),
    TaskSpec(
        task_id="seed_10_grid_preview",
        split="memory_seed",
        difficulty="hard",
        bug_type="state_mutation",
        title="Keep original grid untouched in preview_flip_horizontal",
        description="Make preview_flip_horizontal return a new flipped grid without mutating the input rows.",
        clean_files={
            "src/__init__.py": "",
            "src/grid.py": '''"""2D grid validation and cloning."""


def clone_grid(grid: list[list[int]]) -> list[list[int]]:
    return [list(row) for row in grid]
''',
            "src/transform.py": '''"""Pure grid transformations."""

from src.grid import clone_grid


def preview_flip_horizontal(grid: list[list[int]]) -> list[list[int]]:
    """Return horizontally flipped copy of grid without mutating caller rows."""
    out = clone_grid(grid)
    for row in out:
        row.reverse()
    return out
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/grid.py",
                clean_snippet="    return [list(row) for row in grid]",
                buggy_snippet="    return list(grid)",
            )
        ],
        visible_tests={
            "tests_visible/test_transform.py": '''from src.transform import preview_flip_horizontal


def test_preview_does_not_mutate_input():
    orig = [[1, 2], [3, 4]]
    flipped = preview_flip_horizontal(orig)
    assert flipped == [[2, 1], [4, 3]]
    assert orig == [[1, 2], [3, 4]]
'''
        },
        hidden_tests={
            "tests_hidden/test_transform_hidden.py": '''from src.transform import preview_flip_horizontal


def test_empty_and_mutating_output_does_not_affect_orig():
    assert preview_flip_horizontal([]) == []
    orig = [[5, 6, 7]]
    out = preview_flip_horizontal(orig)
    out[0][0] = 99
    assert orig == [[5, 6, 7]]
'''
        },
    ),
]
