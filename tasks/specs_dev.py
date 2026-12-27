"""Blueprints for the 10 dev mini-repos covering all 5 bug types and 3 difficulties."""

from tasks.schema import BugPatch, TaskSpec

DEV_SPECS: list[TaskSpec] = [
    TaskSpec(
        task_id="dev_01_intervals",
        split="dev",
        difficulty="easy",
        bug_type="wrong_operator",
        title="Merge touching closed intervals",
        description="Fix closed-interval overlap detection so touching intervals like [1, 3] and [3, 5] merge.",
        clean_files={
            "src/__init__.py": "",
            "src/intervals.py": '''"""Closed-interval utilities."""


def overlaps(a: tuple[int, int], b: tuple[int, int]) -> bool:
    """Return True if closed intervals [a0, a1] and [b0, b1] share at least one point."""
    return a[0] <= b[1] and b[0] <= a[1]


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort and merge overlapping or touching closed intervals."""
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged: list[tuple[int, int]] = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if overlaps((prev_start, prev_end), (start, end)):
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/intervals.py",
                clean_snippet="    return a[0] <= b[1] and b[0] <= a[1]",
                buggy_snippet="    return a[0] < b[1] and b[0] < a[1]",
            )
        ],
        visible_tests={
            "tests_visible/test_intervals.py": '''from src.intervals import merge_intervals, overlaps


def test_touching_intervals_merge():
    assert overlaps((1, 3), (3, 5)) is True
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]


def test_disjoint_intervals():
    assert merge_intervals([(1, 2), (4, 6)]) == [(1, 2), (4, 6)]
'''
        },
        hidden_tests={
            "tests_hidden/test_intervals_hidden.py": '''from src.intervals import merge_intervals, overlaps


def test_empty_and_single_point():
    assert merge_intervals([]) == []
    assert overlaps((2, 2), (2, 4)) is True
    assert merge_intervals([(2, 2), (2, 4), (4, 4)]) == [(2, 4)]


def test_unsorted_negative_chain():
    data = [(5, 8), (-5, -2), (-2, 1), (1, 5)]
    assert merge_intervals(data) == [(-5, 8)]
'''
        },
    ),
    TaskSpec(
        task_id="dev_02_paginator",
        split="dev",
        difficulty="easy",
        bug_type="off_by_one",
        title="Fix pagination has_next boundary",
        description="Fix paginate() so has_next is accurate on multi-page results.",
        clean_files={
            "src/__init__.py": "",
            "src/paginator.py": '''"""Simple list pagination helper."""

import math


def paginate(items: list, page: int = 1, page_size: int = 10) -> dict:
    """Return 1-indexed page slice and navigation flags."""
    if page < 1:
        raise ValueError("page must be >= 1")
    if page_size < 1:
        raise ValueError("page_size must be >= 1")
    total_items = len(items)
    total_pages = math.ceil(total_items / page_size) if total_items else 0
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "items": items[start:end],
        "page": page,
        "total_pages": total_pages,
        "has_prev": page > 1 and total_pages > 0,
        "has_next": page < total_pages,
    }
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/paginator.py",
                clean_snippet='        "has_next": page < total_pages,',
                buggy_snippet='        "has_next": page < total_pages - 1,',
            )
        ],
        visible_tests={
            "tests_visible/test_paginator.py": '''from src.paginator import paginate


def test_first_of_two_pages():
    res = paginate([1, 2, 3, 4], page=1, page_size=2)
    assert res["items"] == [1, 2]
    assert res["total_pages"] == 2
    assert res["has_prev"] is False
    assert res["has_next"] is True
'''
        },
        hidden_tests={
            "tests_hidden/test_paginator_hidden.py": '''import pytest
from src.paginator import paginate


def test_last_page_and_partial_page():
    res = paginate([1, 2, 3, 4, 5], page=3, page_size=2)
    assert res["items"] == [5]
    assert res["total_pages"] == 3
    assert res["has_prev"] is True
    assert res["has_next"] is False


def test_empty_and_out_of_range():
    empty = paginate([], page=1, page_size=5)
    assert empty == {"items": [], "page": 1, "total_pages": 0, "has_prev": False, "has_next": False}
    beyond = paginate([1, 2], page=4, page_size=2)
    assert beyond["items"] == []
    assert beyond["has_next"] is False


def test_invalid_inputs():
    with pytest.raises(ValueError):
        paginate([1], page=0, page_size=2)
'''
        },
    ),
    TaskSpec(
        task_id="dev_03_slugify",
        split="dev",
        difficulty="easy",
        bug_type="missing_edge_case",
        title="Strip trailing hyphens after max_len truncation",
        description="Ensure slugify does not leave a trailing hyphen when max_len cuts at a separator.",
        clean_files={
            "src/__init__.py": "",
            "src/text_utils.py": '''"""Text normalization utilities."""

import re


def slugify(text: str, max_len: int = 50) -> str:
    """Convert text to lowercase hyphenated slug, truncated cleanly to max_len."""
    if max_len <= 0:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned[:max_len].strip("-")
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/text_utils.py",
                clean_snippet='    return cleaned[:max_len].strip("-")',
                buggy_snippet="    return cleaned[:max_len]",
            )
        ],
        visible_tests={
            "tests_visible/test_text_utils.py": '''from src.text_utils import slugify


def test_truncation_no_trailing_hyphen():
    assert slugify("hello world test", max_len=6) == "hello"


def test_basic_slug():
    assert slugify("  Hello,   World! ") == "hello-world"
'''
        },
        hidden_tests={
            "tests_hidden/test_text_utils_hidden.py": '''from src.text_utils import slugify


def test_edge_cases():
    assert slugify("---!!!---") == ""
    assert slugify("abc def", max_len=0) == ""
    assert slugify("alpha-beta", max_len=5) == "alpha"
    assert slugify("a   b   c", max_len=3) == "a-b"
'''
        },
    ),
    TaskSpec(
        task_id="dev_04_retry_policy",
        split="dev",
        difficulty="medium",
        bug_type="wrong_default",
        title="Fix RetryPolicy exponential backoff default",
        description="Fix default RetryPolicy parameters so compute_delays grows exponentially by factor 2.0.",
        clean_files={
            "src/__init__.py": "",
            "src/config.py": '''"""Configuration dataclass for HTTP retries."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RetryPolicy:
    """Default retry backoff and status configuration."""

    base_delay: float = 1.0
    factor: float = 2.0
    max_delay: float = 30.0
    retry_statuses: tuple[int, ...] = (429, 500, 502, 503, 504)
''',
            "src/retry.py": '''"""Retry schedule calculation helpers."""

from src.config import RetryPolicy


def compute_delays(attempts: int, policy: RetryPolicy | None = None) -> list[float]:
    """Return capped exponential backoff delays for the given retry attempts."""
    cfg = policy or RetryPolicy()
    delays: list[float] = []
    for idx in range(attempts):
        delay = min(cfg.max_delay, cfg.base_delay * (cfg.factor ** idx))
        delays.append(delay)
    return delays


def should_retry(status_code: int, attempt: int, max_attempts: int, policy: RetryPolicy | None = None) -> bool:
    """Return True when status_code is retryable and attempts remain."""
    cfg = policy or RetryPolicy()
    return attempt < max_attempts and status_code in cfg.retry_statuses
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/config.py",
                clean_snippet="    factor: float = 2.0",
                buggy_snippet="    factor: float = 1.0",
            )
        ],
        visible_tests={
            "tests_visible/test_retry.py": '''from src.config import RetryPolicy
from src.retry import compute_delays, should_retry


def test_default_exponential_delays():
    assert compute_delays(3) == [1.0, 2.0, 4.0]


def test_should_retry_server_error():
    assert should_retry(503, attempt=0, max_attempts=3) is True
    assert should_retry(400, attempt=0, max_attempts=3) is False
'''
        },
        hidden_tests={
            "tests_hidden/test_retry_hidden.py": '''from src.config import RetryPolicy
from src.retry import compute_delays, should_retry


def test_max_delay_cap_and_zero_attempts():
    assert compute_delays(0) == []
    policy = RetryPolicy(base_delay=5.0, factor=3.0, max_delay=20.0)
    assert compute_delays(4, policy) == [5.0, 15.0, 20.0, 20.0]


def test_rate_limit_status_and_exhaustion():
    assert should_retry(429, attempt=1, max_attempts=3) is True
    assert should_retry(429, attempt=3, max_attempts=3) is False
'''
        },
    ),
    TaskSpec(
        task_id="dev_05_cart_totals",
        split="dev",
        difficulty="medium",
        bug_type="state_mutation",
        title="Avoid mutating cart LineItems during discount preview",
        description="Make preview_discounted_total pure so repeated previews do not mutate caller items.",
        clean_files={
            "src/__init__.py": "",
            "src/models.py": '''"""Cart line item model."""

from dataclasses import dataclass


@dataclass
class LineItem:
    sku: str
    unit_price: float
    qty: int = 1
''',
            "src/cart.py": '''"""Cart total preview helpers."""

from src.models import LineItem


def preview_discounted_total(
    items: list[LineItem],
    discount_pct: float,
    bonus_item: LineItem | None = None,
) -> float:
    """Calculate rounded total after discount without mutating inputs."""
    if not 0.0 <= discount_pct <= 100.0:
        raise ValueError("discount_pct must be between 0 and 100")
    working = list(items)
    if bonus_item is not None:
        working.append(bonus_item)
    multiplier = 1.0 - (discount_pct / 100.0)
    total = sum((item.unit_price * multiplier) * item.qty for item in working)
    return round(total, 2)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/cart.py",
                clean_snippet='''    working = list(items)
    if bonus_item is not None:
        working.append(bonus_item)
    multiplier = 1.0 - (discount_pct / 100.0)
    total = sum((item.unit_price * multiplier) * item.qty for item in working)''',
                buggy_snippet='''    working = items
    if bonus_item is not None:
        working.append(bonus_item)
    multiplier = 1.0 - (discount_pct / 100.0)
    for item in working:
        item.unit_price = item.unit_price * multiplier
    total = sum(item.unit_price * item.qty for item in working)''',
            )
        ],
        visible_tests={
            "tests_visible/test_cart.py": '''from src.cart import preview_discounted_total
from src.models import LineItem


def test_repeated_previews_are_pure():
    items = [LineItem("book", 20.0, 2)]
    assert preview_discounted_total(items, 10.0) == 36.0
    assert preview_discounted_total(items, 0.0) == 40.0
'''
        },
        hidden_tests={
            "tests_hidden/test_cart_hidden.py": '''import pytest
from src.cart import preview_discounted_total
from src.models import LineItem


def test_bonus_item_does_not_mutate_list_or_prices():
    items = [LineItem("pen", 2.5, 4)]
    bonus = LineItem("sticker", 1.0, 1)
    assert preview_discounted_total(items, 20.0, bonus_item=bonus) == 8.8
    assert len(items) == 1
    assert items[0].unit_price == 2.5


def test_invalid_discount():
    with pytest.raises(ValueError):
        preview_discounted_total([], 120.0)
'''
        },
    ),
    TaskSpec(
        task_id="dev_06_rate_limiter",
        split="dev",
        difficulty="medium",
        bug_type="wrong_operator",
        title="Evict expired timestamps at sliding window boundary",
        description="Fix sliding-window eviction so events at exactly (now - window) expire.",
        clean_files={
            "src/__init__.py": "",
            "src/clock.py": '''"""Injectable clock abstraction for deterministic tests."""


class FakeClock:
    def __init__(self, start: float = 0.0) -> None:
        self._now = start

    def now(self) -> float:
        return self._now

    def advance(self, seconds: float) -> float:
        self._now += seconds
        return self._now
''',
            "src/limiter.py": '''"""Sliding-window request rate limiter."""

from src.clock import FakeClock


class SlidingWindowLimiter:
    """Allow up to max_requests in (now - window_seconds, now]."""

    def __init__(self, max_requests: int, window_seconds: float, clock: FakeClock) -> None:
        if max_requests < 1 or window_seconds <= 0:
            raise ValueError("invalid limiter configuration")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.clock = clock
        self._events: list[float] = []

    def _prune(self, now: float) -> None:
        cutoff = now - self.window_seconds
        self._events = [ts for ts in self._events if ts > cutoff]

    def allow(self) -> bool:
        now = self.clock.now()
        self._prune(now)
        if len(self._events) >= self.max_requests:
            return False
        self._events.append(now)
        return True

    def remaining(self) -> int:
        self._prune(self.clock.now())
        return max(0, self.max_requests - len(self._events))
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/limiter.py",
                clean_snippet="        self._events = [ts for ts in self._events if ts > cutoff]",
                buggy_snippet="        self._events = [ts for ts in self._events if ts >= cutoff]",
            )
        ],
        visible_tests={
            "tests_visible/test_limiter.py": '''from src.clock import FakeClock
from src.limiter import SlidingWindowLimiter


def test_boundary_expiry():
    clk = FakeClock(0.0)
    lim = SlidingWindowLimiter(max_requests=2, window_seconds=10.0, clock=clk)
    assert lim.allow() is True
    assert lim.allow() is True
    assert lim.allow() is False
    clk.advance(10.0)
    assert lim.allow() is True
'''
        },
        hidden_tests={
            "tests_hidden/test_limiter_hidden.py": '''from src.clock import FakeClock
from src.limiter import SlidingWindowLimiter


def test_just_before_expiry_and_remaining():
    clk = FakeClock(100.0)
    lim = SlidingWindowLimiter(max_requests=1, window_seconds=5.0, clock=clk)
    assert lim.allow() is True
    clk.advance(4.999)
    assert lim.remaining() == 0
    assert lim.allow() is False
    clk.advance(0.001)
    assert lim.remaining() == 1
    assert lim.allow() is True
'''
        },
    ),
    TaskSpec(
        task_id="dev_07_ini_parser",
        split="dev",
        difficulty="medium",
        bug_type="missing_edge_case",
        title="Preserve hash and semicolon inside quoted INI values",
        description="Fix comment stripping so # and ; inside quoted values are preserved.",
        clean_files={
            "src/__init__.py": "",
            "src/tokenizer.py": '''"""Line cleaning and quote-aware comment stripping."""


def strip_inline_comment(line: str) -> str:
    """Remove # or ; comments outside single or double quotes."""
    in_quote: str | None = None
    for idx, ch in enumerate(line):
        if ch in ('"', "'"):
            if in_quote is None:
                in_quote = ch
            elif in_quote == ch:
                in_quote = None
        elif ch in ("#", ";") and in_quote is None:
            return line[:idx].strip()
    return line.strip()


def unquote(value: str) -> str:
    """Strip matching outer single or double quotes."""
    val = value.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        return val[1:-1]
    return val
''',
            "src/parser.py": '''"""Minimal INI configuration parser."""

from src.tokenizer import strip_inline_comment, unquote


def parse_ini(text: str) -> dict[str, dict[str, str]]:
    """Parse INI text into {section: {key: value}}."""
    result: dict[str, dict[str, str]] = {}
    section = "default"
    for raw_line in text.splitlines():
        line = strip_inline_comment(raw_line)
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            result.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError(f"invalid line: {raw_line}")
        key, value = line.split("=", 1)
        result.setdefault(section, {})[key.strip()] = unquote(value)
    return result
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/tokenizer.py",
                clean_snippet='''    in_quote: str | None = None
    for idx, ch in enumerate(line):
        if ch in ('"', "'"):
            if in_quote is None:
                in_quote = ch
            elif in_quote == ch:
                in_quote = None
        elif ch in ("#", ";") and in_quote is None:
            return line[:idx].strip()
    return line.strip()''',
                buggy_snippet='''    for idx, ch in enumerate(line):
        if ch in ("#", ";"):
            return line[:idx].strip()
    return line.strip()''',
            )
        ],
        visible_tests={
            "tests_visible/test_parser.py": '''from src.parser import parse_ini


def test_hash_inside_quotes_preserved():
    cfg = """
[web]
url = "https://example.com#docs"
port = 8080 # default port
"""
    parsed = parse_ini(cfg)
    assert parsed["web"]["url"] == "https://example.com#docs"
    assert parsed["web"]["port"] == "8080"
'''
        },
        hidden_tests={
            "tests_hidden/test_parser_hidden.py": '''from src.parser import parse_ini


def test_semicolon_single_quotes_and_equals():
    cfg = """
token = abc=123=xyz ; inline comment
[db]
dsn = 'host=localhost;db=app' # trailing
"""
    parsed = parse_ini(cfg)
    assert parsed["default"]["token"] == "abc=123=xyz"
    assert parsed["db"]["dsn"] == "host=localhost;db=app"
'''
        },
    ),
    TaskSpec(
        task_id="dev_08_lru_cache",
        split="dev",
        difficulty="hard",
        bug_type="state_mutation",
        title="Do not evict when updating an existing LRU key at capacity",
        description="Fix LRUCache.put so overwriting an existing key updates its value and recency without evicting another entry.",
        clean_files={
            "src/__init__.py": "",
            "src/storage.py": '''"""Ordered storage backing the LRU cache."""

from collections import OrderedDict


class OrderedStore:
    def __init__(self) -> None:
        self._items: OrderedDict[str, object] = OrderedDict()

    def __len__(self) -> int:
        return len(self._items)

    def contains(self, key: str) -> bool:
        return key in self._items

    def read(self, key: str) -> object:
        self._items.move_to_end(key)
        return self._items[key]

    def write(self, key: str, value: object) -> None:
        self._items[key] = value
        self._items.move_to_end(key)

    def pop_oldest(self) -> str:
        key, _ = self._items.popitem(last=False)
        return key
''',
            "src/cache.py": '''"""Bounded LRU cache with hit/miss/eviction counters."""

from src.storage import OrderedStore


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self._store = OrderedStore()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def get(self, key: str):
        if not self._store.contains(key):
            self.misses += 1
            return None
        self.hits += 1
        return self._store.read(key)

    def put(self, key: str, value: object) -> None:
        if self._store.contains(key):
            self._store.write(key, value)
            return
        if len(self._store) >= self.capacity:
            self._store.pop_oldest()
            self.evictions += 1
        self._store.write(key, value)

    def stats(self) -> dict[str, int]:
        return {"hits": self.hits, "misses": self.misses, "evictions": self.evictions}
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/cache.py",
                clean_snippet='''    def put(self, key: str, value: object) -> None:
        if self._store.contains(key):
            self._store.write(key, value)
            return
        if len(self._store) >= self.capacity:
            self._store.pop_oldest()
            self.evictions += 1
        self._store.write(key, value)''',
                buggy_snippet='''    def put(self, key: str, value: object) -> None:
        if len(self._store) >= self.capacity:
            self._store.pop_oldest()
            self.evictions += 1
        self._store.write(key, value)''',
            )
        ],
        visible_tests={
            "tests_visible/test_cache.py": '''from src.cache import LRUCache


def test_update_existing_key_at_capacity_does_not_evict():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    assert cache.get("a") == 10
    assert cache.get("b") == 2
    assert cache.stats()["evictions"] == 0
'''
        },
        hidden_tests={
            "tests_hidden/test_cache_hidden.py": '''from src.cache import LRUCache


def test_recency_and_eviction_count():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1  # b is now LRU
    cache.put("c", 3)  # evicts b
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3
    assert cache.stats() == {"hits": 3, "misses": 1, "evictions": 1}


def test_capacity_one():
    cache = LRUCache(1)
    cache.put("x", 1)
    cache.put("x", 2)
    assert cache.get("x") == 2
    assert cache.stats()["evictions"] == 0
'''
        },
    ),
    TaskSpec(
        task_id="dev_09_topo_scheduler",
        split="dev",
        difficulty="hard",
        bug_type="off_by_one",
        title="Schedule all DAG waves without dropping the last node",
        description="Fix Kahn's wave scheduler so all reachable tasks are emitted and cycles raise ValueError.",
        clean_files={
            "src/__init__.py": "",
            "src/graph.py": '''"""DAG adjacency and in-degree builder."""


def build_graph(deps: dict[str, list[str]]) -> tuple[dict[str, list[str]], dict[str, int]]:
    """Convert {task: [prereqs]} into (dependents, in_degree)."""
    dependents: dict[str, list[str]] = {node: [] for node in deps}
    in_degree: dict[str, int] = {node: 0 for node in deps}
    for node, prereqs in deps.items():
        for pre in prereqs:
            if pre not in deps:
                raise ValueError(f"unknown dependency: {pre}")
            dependents[pre].append(node)
            in_degree[node] += 1
    return dependents, in_degree
''',
            "src/planner.py": '''"""Wave-based topological scheduler."""

from src.graph import build_graph


def schedule_waves(deps: dict[str, list[str]]) -> list[list[str]]:
    """Return sorted execution waves for all tasks in deps."""
    if not deps:
        return []
    dependents, in_degree = build_graph(deps)
    ready = sorted(node for node, deg in in_degree.items() if deg == 0)
    waves: list[list[str]] = []
    completed = 0
    total = len(deps)
    while ready and completed < total:
        waves.append(ready)
        completed += len(ready)
        next_ready: list[str] = []
        for node in ready:
            for child in dependents[node]:
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    next_ready.append(child)
        ready = sorted(next_ready)
    if completed != total:
        raise ValueError("cycle detected in task graph")
    return waves
''',
            "src/runner.py": '''"""Execution summary over planned DAG waves."""

from src.planner import schedule_waves


def summarize_plan(deps: dict[str, list[str]]) -> dict[str, int | list[list[str]]]:
    waves = schedule_waves(deps)
    return {
        "waves": waves,
        "wave_count": len(waves),
        "total_tasks": sum(len(w) for w in waves),
    }
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/planner.py",
                clean_snippet="    while ready and completed < total:",
                buggy_snippet="    while ready and completed < total - 1:",
            )
        ],
        visible_tests={
            "tests_visible/test_scheduler.py": '''from src.runner import summarize_plan


def test_linear_chain():
    summary = summarize_plan({"a": [], "b": ["a"], "c": ["b"]})
    assert summary["waves"] == [["a"], ["b"], ["c"]]
    assert summary["total_tasks"] == 3
'''
        },
        hidden_tests={
            "tests_hidden/test_scheduler_hidden.py": '''import pytest
from src.planner import schedule_waves
from src.runner import summarize_plan


def test_diamond_and_single_node():
    assert schedule_waves({"only": []}) == [["only"]]
    diamond = summarize_plan({"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]})
    assert diamond["waves"] == [["a"], ["b", "c"], ["d"]]


def test_cycle_raises():
    with pytest.raises(ValueError):
        schedule_waves({"a": ["b"], "b": ["a"]})
'''
        },
    ),
    TaskSpec(
        task_id="dev_10_budget_tracker",
        split="dev",
        difficulty="hard",
        bug_type="wrong_default",
        title="Isolate ProjectLedger entries from shared mutable defaults",
        description="Fix ProjectLedger initialization so separate project ledgers do not share expense lists.",
        clean_files={
            "src/__init__.py": "",
            "src/models.py": '''"""Expense and alert models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Expense:
    label: str
    amount: float
''',
            "src/ledger.py": '''"""Per-project expense ledger."""

from src.models import Expense


class ProjectLedger:
    def __init__(self, project: str, limit: float, entries: list[Expense] | None = None) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        self.project = project
        self.limit = limit
        self.entries: list[Expense] = list(entries) if entries is not None else []

    def add(self, label: str, amount: float) -> None:
        if amount < 0:
            raise ValueError("amount cannot be negative")
        self.entries.append(Expense(label=label, amount=amount))

    def total_spent(self) -> float:
        return round(sum(e.amount for e in self.entries), 2)
''',
            "src/alerts.py": '''"""Budget threshold evaluator."""

from src.ledger import ProjectLedger


def evaluate_alert(ledger: ProjectLedger, warn_ratio: float = 0.8) -> str:
    spent = ledger.total_spent()
    if spent > ledger.limit:
        return "exceeded"
    if spent >= ledger.limit * warn_ratio:
        return "warn"
    return "ok"
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/ledger.py",
                clean_snippet='''    def __init__(self, project: str, limit: float, entries: list[Expense] | None = None) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        self.project = project
        self.limit = limit
        self.entries: list[Expense] = list(entries) if entries is not None else []''',
                buggy_snippet='''    def __init__(self, project: str, limit: float, entries: list[Expense] = []) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        self.project = project
        self.limit = limit
        self.entries = entries''',
            )
        ],
        visible_tests={
            "tests_visible/test_ledger.py": '''from src.alerts import evaluate_alert
from src.ledger import ProjectLedger


def test_ledgers_are_isolated():
    alpha = ProjectLedger("alpha", 100.0)
    alpha.add("api", 60.0)
    beta = ProjectLedger("beta", 100.0)
    assert beta.total_spent() == 0.0
    assert evaluate_alert(beta) == "ok"
'''
        },
        hidden_tests={
            "tests_hidden/test_ledger_hidden.py": '''import pytest
from src.alerts import evaluate_alert
from src.ledger import ProjectLedger


def test_alert_levels_and_validation():
    led = ProjectLedger("gamma", 100.0)
    led.add("step1", 80.0)
    assert evaluate_alert(led) == "warn"
    led.add("step2", 25.0)
    assert evaluate_alert(led) == "exceeded"
    with pytest.raises(ValueError):
        led.add("bad", -1.0)
'''
        },
    ),
]
