"""Blueprints for the 25 held_out mini-repos (5 bug types x [1 easy, 2 medium, 2 hard])."""

from tasks.schema import BugPatch, TaskSpec

HELDOUT_SPECS: list[TaskSpec] = [
    # --- wrong_operator (5) ---
    TaskSpec(
        task_id="ho_01_price_filter",
        split="held_out",
        difficulty="easy",
        bug_type="wrong_operator",
        title="Include inclusive bounds in filter_by_price",
        description="Fix filter_by_price so items matching min_price or max_price are included.",
        clean_files={
            "src/__init__.py": "",
            "src/catalog.py": '''"""Product catalog price filtering."""


def filter_by_price(items: list[dict], min_price: float, max_price: float) -> list[dict]:
    """Return items with min_price <= price <= max_price."""
    if min_price > max_price:
        raise ValueError("min_price cannot exceed max_price")
    return [item for item in items if min_price <= item["price"] <= max_price]
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/catalog.py",
                clean_snippet='    return [item for item in items if min_price <= item["price"] <= max_price]',
                buggy_snippet='    return [item for item in items if min_price < item["price"] < max_price]',
            )
        ],
        visible_tests={
            "tests_visible/test_catalog.py": '''from src.catalog import filter_by_price


def test_inclusive_price_bounds():
    items = [{"name": "a", "price": 10.0}, {"name": "b", "price": 20.0}, {"name": "c", "price": 30.0}]
    res = filter_by_price(items, 10.0, 30.0)
    assert [x["name"] for x in res] == ["a", "b", "c"]
'''
        },
        hidden_tests={
            "tests_hidden/test_catalog_hidden.py": '''import pytest
from src.catalog import filter_by_price


def test_outside_and_validation():
    items = [{"name": "low", "price": 9.99}, {"name": "ok", "price": 15.0}, {"name": "high", "price": 30.01}]
    assert [x["name"] for x in filter_by_price(items, 10.0, 30.0)] == ["ok"]
    with pytest.raises(ValueError):
        filter_by_price(items, 50.0, 10.0)
'''
        },
    ),
    TaskSpec(
        task_id="ho_02_ttl_store",
        split="held_out",
        difficulty="medium",
        bug_type="wrong_operator",
        title="Expire TTL entries at exact expiry timestamp",
        description="Fix TTLStore so entries expire when now >= expires_at.",
        clean_files={
            "src/__init__.py": "",
            "src/clock.py": '''"""Deterministic clock helper."""


class ManualClock:
    def __init__(self, start: float = 0.0) -> None:
        self.t = start

    def now(self) -> float:
        return self.t

    def step(self, dt: float) -> float:
        self.t += dt
        return self.t
''',
            "src/ttl.py": '''"""Key-value store with per-key TTL expiration."""

from src.clock import ManualClock


class TTLStore:
    def __init__(self, clock: ManualClock) -> None:
        self._clock = clock
        self._entries: dict[str, tuple[object, float]] = {}

    def set(self, key: str, value: object, ttl: float) -> None:
        if ttl <= 0:
            raise ValueError("ttl must be positive")
        self._entries[key] = (value, self._clock.now() + ttl)

    def get(self, key: str):
        item = self._entries.get(key)
        if item is None:
            return None
        value, expires_at = item
        if self._clock.now() >= expires_at:
            del self._entries[key]
            return None
        return value
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/ttl.py",
                clean_snippet="        if self._clock.now() >= expires_at:",
                buggy_snippet="        if self._clock.now() > expires_at:",
            )
        ],
        visible_tests={
            "tests_visible/test_ttl.py": '''from src.clock import ManualClock
from src.ttl import TTLStore


def test_expires_at_exact_boundary():
    clk = ManualClock(0.0)
    store = TTLStore(clk)
    store.set("k", "v", ttl=5.0)
    clk.step(5.0)
    assert store.get("k") is None
'''
        },
        hidden_tests={
            "tests_hidden/test_ttl_hidden.py": '''from src.clock import ManualClock
from src.ttl import TTLStore


def test_alive_before_expiry_and_overwrite():
    clk = ManualClock(10.0)
    store = TTLStore(clk)
    store.set("k", "v1", ttl=4.0)
    clk.step(3.9)
    assert store.get("k") == "v1"
    store.set("k", "v2", ttl=2.0)
    clk.step(2.0)
    assert store.get("k") is None
'''
        },
    ),
    TaskSpec(
        task_id="ho_03_circuit_breaker",
        split="held_out",
        difficulty="medium",
        bug_type="wrong_operator",
        title="Trip circuit breaker when failures reach threshold",
        description="Fix CircuitBreaker so consecutive failures >= threshold transition state to OPEN.",
        clean_files={
            "src/__init__.py": "",
            "src/state.py": '''"""Circuit breaker states."""

from enum import Enum


class State(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
''',
            "src/breaker.py": '''"""Failure-threshold circuit breaker."""

from src.state import State


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3) -> None:
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")
        self.failure_threshold = failure_threshold
        self.failures = 0
        self.state = State.CLOSED

    def record_failure(self) -> State:
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.state = State.OPEN
        return self.state

    def record_success(self) -> State:
        self.failures = 0
        self.state = State.CLOSED
        return self.state
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/breaker.py",
                clean_snippet="        if self.failures >= self.failure_threshold:",
                buggy_snippet="        if self.failures > self.failure_threshold:",
            )
        ],
        visible_tests={
            "tests_visible/test_breaker.py": '''from src.breaker import CircuitBreaker
from src.state import State


def test_opens_at_threshold():
    cb = CircuitBreaker(failure_threshold=3)
    assert cb.record_failure() == State.CLOSED
    assert cb.record_failure() == State.CLOSED
    assert cb.record_failure() == State.OPEN
'''
        },
        hidden_tests={
            "tests_hidden/test_breaker_hidden.py": '''from src.breaker import CircuitBreaker
from src.state import State


def test_success_resets_and_threshold_one():
    cb = CircuitBreaker(failure_threshold=2)
    cb.record_failure()
    cb.record_success()
    assert cb.record_failure() == State.CLOSED
    assert CircuitBreaker(1).record_failure() == State.OPEN
'''
        },
    ),
    TaskSpec(
        task_id="ho_04_leap_year",
        split="held_out",
        difficulty="hard",
        bug_type="wrong_operator",
        title="Fix Gregorian leap-year divisibility rule",
        description="Fix is_leap_year so century years not divisible by 400 (like 1900) return False.",
        clean_files={
            "src/__init__.py": "",
            "src/calendar_rules.py": '''"""Gregorian calendar validation."""


def is_leap_year(year: int) -> bool:
    """Return True if year is a Gregorian leap year."""
    if year < 1:
        raise ValueError("year must be >= 1")
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
''',
            "src/days.py": '''"""Days-in-month helper."""

from src.calendar_rules import is_leap_year

MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def days_in_month(year: int, month: int) -> int:
    if not 1 <= month <= 12:
        raise ValueError("month must be 1..12")
    if month == 2 and is_leap_year(year):
        return 29
    return MONTH_DAYS[month - 1]
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/calendar_rules.py",
                clean_snippet="    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)",
                buggy_snippet="    return (year % 4 == 0 or year % 100 != 0) and (year % 400 == 0)",
            )
        ],
        visible_tests={
            "tests_visible/test_calendar.py": '''from src.calendar_rules import is_leap_year
from src.days import days_in_month


def test_common_leap_years():
    assert is_leap_year(2024) is True
    assert days_in_month(2024, 2) == 29
    assert is_leap_year(2023) is False
'''
        },
        hidden_tests={
            "tests_hidden/test_calendar_hidden.py": '''import pytest
from src.calendar_rules import is_leap_year
from src.days import days_in_month


def test_century_rules_and_bounds():
    assert is_leap_year(1900) is False
    assert days_in_month(1900, 2) == 28
    assert is_leap_year(2000) is True
    with pytest.raises(ValueError):
        days_in_month(2024, 13)
'''
        },
    ),
    TaskSpec(
        task_id="ho_05_access_policy",
        split="held_out",
        difficulty="hard",
        bug_type="wrong_operator",
        title="Enforce explicit deny override in RBAC evaluator",
        description="Fix policy evaluator so any matching deny rule overrides allow rules.",
        clean_files={
            "src/__init__.py": "",
            "src/roles.py": '''"""Role permission lookup."""


def collect_actions(roles: list[str], role_map: dict[str, set[str]]) -> set[str]:
    allowed: set[str] = set()
    for role in roles:
        allowed |= role_map.get(role, set())
    return allowed
''',
            "src/rules.py": '''"""Policy rule model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PolicyRule:
    effect: str  # "allow" or "deny"
    action: str
    resource: str
''',
            "src/evaluator.py": '''"""RBAC + explicit policy evaluator."""

from src.roles import collect_actions
from src.rules import PolicyRule


def is_authorized(
    roles: list[str],
    role_map: dict[str, set[str]],
    rules: list[PolicyRule],
    action: str,
    resource: str,
) -> bool:
    """Explicit deny overrides any role or rule allow."""
    matching = [r for r in rules if r.action == action and r.resource in (resource, "*")]
    has_deny = any(r.effect == "deny" for r in matching)
    has_allow = action in collect_actions(roles, role_map) or any(r.effect == "allow" for r in matching)
    return has_allow and not has_deny
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/evaluator.py",
                clean_snippet="    return has_allow and not has_deny",
                buggy_snippet="    return has_allow or not has_deny",
            )
        ],
        visible_tests={
            "tests_visible/test_evaluator.py": '''from src.evaluator import is_authorized
from src.rules import PolicyRule


def test_deny_overrides_role_allow():
    roles = ["editor"]
    role_map = {"editor": {"read", "write"}}
    rules = [PolicyRule(effect="deny", action="write", resource="prod_db")]
    assert is_authorized(roles, role_map, rules, "write", "prod_db") is False
'''
        },
        hidden_tests={
            "tests_hidden/test_evaluator_hidden.py": '''from src.evaluator import is_authorized
from src.rules import PolicyRule


def test_wildcard_deny_and_default_deny():
    roles = ["viewer"]
    role_map = {"viewer": {"read"}}
    rules = [PolicyRule(effect="deny", action="delete", resource="*")]
    assert is_authorized(roles, role_map, rules, "delete", "docs") is False
    assert is_authorized(roles, role_map, rules, "write", "docs") is False
    assert is_authorized(roles, role_map, rules, "read", "docs") is True
'''
        },
    ),
    # --- off_by_one (5) ---
    TaskSpec(
        task_id="ho_06_moving_avg",
        split="held_out",
        difficulty="easy",
        bug_type="off_by_one",
        title="Fix sliding window slice bounds in moving_average",
        description="Fix moving_average so all valid trailing windows including the final window are computed.",
        clean_files={
            "src/__init__.py": "",
            "src/stats.py": '''"""Time-series moving average helper."""


def moving_average(values: list[float], window: int) -> list[float]:
    """Return simple moving averages for each contiguous window of size window."""
    if window < 1:
        raise ValueError("window must be >= 1")
    if len(values) < window:
        return []
    out: list[float] = []
    for idx in range(window - 1, len(values)):
        chunk = values[idx - window + 1 : idx + 1]
        out.append(round(sum(chunk) / window, 4))
    return out
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/stats.py",
                clean_snippet="    for idx in range(window - 1, len(values)):",
                buggy_snippet="    for idx in range(window - 1, len(values) - 1):",
            )
        ],
        visible_tests={
            "tests_visible/test_stats.py": '''from src.stats import moving_average


def test_includes_final_window():
    assert moving_average([2.0, 4.0, 6.0, 8.0], window=2) == [3.0, 5.0, 7.0]
'''
        },
        hidden_tests={
            "tests_hidden/test_stats_hidden.py": '''import pytest
from src.stats import moving_average


def test_exact_length_and_short_series():
    assert moving_average([1.0, 2.0, 3.0], window=3) == [2.0]
    assert moving_average([1.0, 2.0], window=3) == []
    with pytest.raises(ValueError):
        moving_average([1.0], window=0)
'''
        },
    ),
    TaskSpec(
        task_id="ho_07_binary_search",
        split="held_out",
        difficulty="medium",
        bug_type="off_by_one",
        title="Include final index in lower_bound binary search",
        description="Fix lower_bound upper index initialization so target greater than all elements returns len(nums).",
        clean_files={
            "src/__init__.py": "",
            "src/bounds.py": '''"""Binary search boundary helpers."""


def lower_bound(nums: list[int], target: int) -> int:
    """Return smallest index i where nums[i] >= target, or len(nums)."""
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
''',
            "src/search.py": '''"""Sorted search API."""

from src.bounds import lower_bound


def find_first(nums: list[int], target: int) -> int:
    """Return first index of target in sorted nums, or -1 if absent."""
    idx = lower_bound(nums, target)
    if idx < len(nums) and nums[idx] == target:
        return idx
    return -1
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/bounds.py",
                clean_snippet="    lo, hi = 0, len(nums)",
                buggy_snippet="    lo, hi = 0, len(nums) - 1",
            )
        ],
        visible_tests={
            "tests_visible/test_search.py": '''from src.bounds import lower_bound
from src.search import find_first


def test_finds_last_element_and_insertion_point():
    assert find_first([1, 3, 5, 7], 7) == 3
    assert lower_bound([1, 3, 5, 7], 9) == 4
'''
        },
        hidden_tests={
            "tests_hidden/test_search_hidden.py": '''from src.bounds import lower_bound
from src.search import find_first


def test_duplicates_and_empty():
    assert find_first([], 5) == -1
    assert find_first([2, 2, 2, 4], 2) == 0
    assert lower_bound([1, 3, 5], 10) == 3
'''
        },
    ),
    TaskSpec(
        task_id="ho_08_run_length",
        split="held_out",
        difficulty="medium",
        bug_type="off_by_one",
        title="Flush final character run in run-length encoder",
        description="Fix run_length_encode so the trailing run is not dropped.",
        clean_files={
            "src/__init__.py": "",
            "src/tokens.py": '''"""Run token formatting."""


def format_run(ch: str, count: int) -> tuple[str, int]:
    return (ch, count)
''',
            "src/rle.py": '''"""Run-length encoding utility."""

from src.tokens import format_run


def run_length_encode(text: str) -> list[tuple[str, int]]:
    """Encode consecutive identical characters into (char, count) pairs."""
    if not text:
        return []
    runs: list[tuple[str, int]] = []
    cur = text[0]
    count = 1
    for ch in text[1:]:
        if ch == cur:
            count += 1
        else:
            runs.append(format_run(cur, count))
            cur = ch
            count = 1
    runs.append(format_run(cur, count))
    return runs
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/rle.py",
                clean_snippet='''    runs.append(format_run(cur, count))
    return runs''',
                buggy_snippet="    return runs",
            )
        ],
        visible_tests={
            "tests_visible/test_rle.py": '''from src.rle import run_length_encode


def test_encodes_all_runs():
    assert run_length_encode("aaabbc") == [("a", 3), ("b", 2), ("c", 1)]
'''
        },
        hidden_tests={
            "tests_hidden/test_rle_hidden.py": '''from src.rle import run_length_encode


def test_single_and_empty():
    assert run_length_encode("") == []
    assert run_length_encode("zzzz") == [("z", 4)]
    assert run_length_encode("x") == [("x", 1)]
'''
        },
    ),
    TaskSpec(
        task_id="ho_09_cron_range",
        split="held_out",
        difficulty="hard",
        bug_type="off_by_one",
        title="Include inclusive end bound in cron step range",
        description="Fix cron field range parsing so a-b/step includes b when reachable.",
        clean_files={
            "src/__init__.py": "",
            "src/fields.py": '''"""Single cron field parser."""


def parse_range_token(token: str, min_val: int, max_val: int) -> set[int]:
    if "/" in token:
        base, step_str = token.split("/", 1)
        step = int(step_str)
    else:
        base, step = token, 1
    if step < 1:
        raise ValueError("step must be >= 1")
    if base == "*":
        start, end = min_val, max_val
    elif "-" in base:
        s_str, e_str = base.split("-", 1)
        start, end = int(s_str), int(e_str)
    else:
        val = int(base)
        if not min_val <= val <= max_val:
            raise ValueError("value out of bounds")
        return {val}
    if start < min_val or end > max_val or start > end:
        raise ValueError("range out of bounds")
    return set(range(start, end + 1, step))
''',
            "src/matcher.py": '''"""Cron field set expander."""

from src.fields import parse_range_token


def expand_field(expr: str, min_val: int, max_val: int) -> list[int]:
    values: set[int] = set()
    for part in expr.split(","):
        values |= parse_range_token(part.strip(), min_val, max_val)
    return sorted(values)
''',
            "src/schedule.py": '''"""Minute/hour matcher."""

from src.matcher import expand_field


def matching_minutes(expr: str) -> list[int]:
    return expand_field(expr, 0, 59)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/fields.py",
                clean_snippet="    return set(range(start, end + 1, step))",
                buggy_snippet="    return set(range(start, end, step))",
            )
        ],
        visible_tests={
            "tests_visible/test_schedule.py": '''from src.schedule import matching_minutes


def test_inclusive_step_range():
    assert matching_minutes("0-10/5") == [0, 5, 10]
    assert matching_minutes("1-3") == [1, 2, 3]
'''
        },
        hidden_tests={
            "tests_hidden/test_schedule_hidden.py": '''import pytest
from src.schedule import matching_minutes


def test_wildcard_comma_and_invalid():
    assert matching_minutes("*/20") == [0, 20, 40]
    assert matching_minutes("5,10-12") == [5, 10, 11, 12]
    with pytest.raises(ValueError):
        matching_minutes("0-60")
'''
        },
    ),
    TaskSpec(
        task_id="ho_10_edit_distance",
        split="held_out",
        difficulty="hard",
        bug_type="off_by_one",
        title="Fix DP loop upper bound in Levenshtein edit distance",
        description="Fix edit_distance so the final character of both strings is compared.",
        clean_files={
            "src/__init__.py": "",
            "src/matrix.py": '''"""DP grid initializer."""


def init_distance_grid(rows: int, cols: int) -> list[list[int]]:
    dp = [[0] * (cols + 1) for _ in range(rows + 1)]
    for i in range(rows + 1):
        dp[i][0] = i
    for j in range(cols + 1):
        dp[0][j] = j
    return dp
''',
            "src/distance.py": '''"""Levenshtein edit distance."""

from src.matrix import init_distance_grid


def edit_distance(a: str, b: str) -> int:
    """Return minimum single-char insert/delete/replace operations."""
    m, n = len(a), len(b)
    dp = init_distance_grid(m, n)
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
    return dp[m][n]
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/distance.py",
                clean_snippet='''    for i in range(1, m + 1):
        for j in range(1, n + 1):''',
                buggy_snippet='''    for i in range(1, m):
        for j in range(1, n):''',
            )
        ],
        visible_tests={
            "tests_visible/test_distance.py": '''from src.distance import edit_distance


def test_edit_distance_basic():
    assert edit_distance("cat", "cut") == 1
    assert edit_distance("kitten", "sitting") == 3
'''
        },
        hidden_tests={
            "tests_hidden/test_distance_hidden.py": '''from src.distance import edit_distance


def test_empty_and_single_char():
    assert edit_distance("", "abc") == 3
    assert edit_distance("abc", "") == 3
    assert edit_distance("a", "b") == 1
    assert edit_distance("a", "a") == 0
'''
        },
    ),
    # --- missing_edge_case (5) ---
    TaskSpec(
        task_id="ho_11_normalize_weights",
        split="held_out",
        difficulty="easy",
        bug_type="missing_edge_case",
        title="Handle all-zero or empty weights in normalize_weights",
        description="Return uniform weights (or [] for empty input) when sum of weights is zero.",
        clean_files={
            "src/__init__.py": "",
            "src/weights.py": '''"""Probability weight normalization."""


def normalize_weights(weights: list[float]) -> list[float]:
    """Normalize non-negative weights to sum to 1.0; uniform if all zero."""
    if any(w < 0 for w in weights):
        raise ValueError("weights must be non-negative")
    if not weights:
        return []
    total = sum(weights)
    if total == 0:
        uniform = 1.0 / len(weights)
        return [uniform for _ in weights]
    return [w / total for w in weights]
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/weights.py",
                clean_snippet='''    if total == 0:
        uniform = 1.0 / len(weights)
        return [uniform for _ in weights]
    return [w / total for w in weights]''',
                buggy_snippet="    return [w / total for w in weights]",
            )
        ],
        visible_tests={
            "tests_visible/test_weights.py": '''from src.weights import normalize_weights


def test_zero_weights_become_uniform():
    assert normalize_weights([0.0, 0.0, 0.0, 0.0]) == [0.25, 0.25, 0.25, 0.25]
    assert normalize_weights([1.0, 3.0]) == [0.25, 0.75]
'''
        },
        hidden_tests={
            "tests_hidden/test_weights_hidden.py": '''import pytest
from src.weights import normalize_weights


def test_empty_and_negative():
    assert normalize_weights([]) == []
    with pytest.raises(ValueError):
        normalize_weights([1.0, -0.5])
'''
        },
    ),
    TaskSpec(
        task_id="ho_12_query_string",
        split="held_out",
        difficulty="medium",
        bug_type="missing_edge_case",
        title="Handle bare flags and equals inside URL query values",
        description="Fix parse_query so bare parameters without '=' map to '' and '=' inside values is kept.",
        clean_files={
            "src/__init__.py": "",
            "src/codec.py": '''"""URL percent/plus decoding helper."""

from urllib.parse import unquote_plus


def decode_part(part: str) -> str:
    return unquote_plus(part)
''',
            "src/query.py": '''"""URL query string parser."""

from src.codec import decode_part


def parse_query(qs: str) -> dict[str, str]:
    """Parse query string into {key: value}, handling bare flags and '=' in values."""
    cleaned = qs.lstrip("?")
    if not cleaned:
        return {}
    out: dict[str, str] = {}
    for pair in cleaned.split("&"):
        if not pair:
            continue
        if "=" in pair:
            k, v = pair.split("=", 1)
            out[decode_part(k)] = decode_part(v)
        else:
            out[decode_part(pair)] = ""
    return out
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/query.py",
                clean_snippet='''        if "=" in pair:
            k, v = pair.split("=", 1)
            out[decode_part(k)] = decode_part(v)
        else:
            out[decode_part(pair)] = ""''',
                buggy_snippet='''        k, v = pair.split("=")
        out[decode_part(k)] = decode_part(v)''',
            )
        ],
        visible_tests={
            "tests_visible/test_query.py": '''from src.query import parse_query


def test_bare_flag_and_embedded_equals():
    assert parse_query("?debug&expr=a=b") == {"debug": "", "expr": "a=b"}
'''
        },
        hidden_tests={
            "tests_hidden/test_query_hidden.py": '''from src.query import parse_query


def test_empty_and_encoded_spaces():
    assert parse_query("") == {}
    assert parse_query("?") == {}
    assert parse_query("q=hello+world&&empty=") == {"q": "hello world", "empty": ""}
'''
        },
    ),
    TaskSpec(
        task_id="ho_13_flatten_dict",
        split="held_out",
        difficulty="medium",
        bug_type="missing_edge_case",
        title="Preserve empty nested dict leaves when flattening",
        description="Fix flatten_dict so empty nested dicts like {'a': {}} map to {'a': {}} instead of disappearing.",
        clean_files={
            "src/__init__.py": "",
            "src/keys.py": '''"""Dotted key builder."""


def join_key(prefix: str, key: str, sep: str = ".") -> str:
    return f"{prefix}{sep}{key}" if prefix else str(key)
''',
            "src/flatten.py": '''"""Recursive dictionary flattener."""

from src.keys import join_key


def flatten_dict(data: dict, prefix: str = "", sep: str = ".") -> dict[str, object]:
    """Flatten nested dicts; preserve empty nested dicts at their path."""
    out: dict[str, object] = {}
    for k, v in data.items():
        full_key = join_key(prefix, k, sep)
        if isinstance(v, dict):
            if not v:
                out[full_key] = {}
            else:
                out.update(flatten_dict(v, full_key, sep))
        else:
            out[full_key] = v
    return out
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/flatten.py",
                clean_snippet='''        if isinstance(v, dict):
            if not v:
                out[full_key] = {}
            else:
                out.update(flatten_dict(v, full_key, sep))''',
                buggy_snippet='''        if isinstance(v, dict):
            out.update(flatten_dict(v, full_key, sep))''',
            )
        ],
        visible_tests={
            "tests_visible/test_flatten.py": '''from src.flatten import flatten_dict


def test_preserves_empty_nested_dict():
    assert flatten_dict({"a": {"b": 1}, "empty": {}}) == {"a.b": 1, "empty": {}}
'''
        },
        hidden_tests={
            "tests_hidden/test_flatten_hidden.py": '''from src.flatten import flatten_dict


def test_top_empty_and_custom_sep():
    assert flatten_dict({}) == {}
    assert flatten_dict({"x": {"y": {"z": 3}}}, sep="/") == {"x/y/z": 3}
'''
        },
    ),
    TaskSpec(
        task_id="ho_14_path_extract",
        split="held_out",
        difficulty="hard",
        bug_type="missing_edge_case",
        title="Return default on None or out-of-range index in path lookup",
        description="Fix extract_path so missing keys, None intermediates, or bad list indices return default safely.",
        clean_files={
            "src/__init__.py": "",
            "src/lexer.py": '''"""Path expression lexer for a.b[0].c syntax."""

import re

TOKEN_RE = re.compile(r"([^[\\].]+)|\\[(-?\\d+)\\]")


def tokenize_path(path: str) -> list[str | int]:
    tokens: list[str | int] = []
    for key_part, idx_part in TOKEN_RE.findall(path):
        if key_part:
            tokens.append(key_part)
        else:
            tokens.append(int(idx_part))
    return tokens
''',
            "src/resolver.py": '''"""Safe single-step container lookup."""


def step_lookup(obj: object, token: str | int, sentinel: object) -> object:
    if isinstance(token, str):
        if isinstance(obj, dict) and token in obj:
            return obj[token]
        return sentinel
    if isinstance(obj, list) and -len(obj) <= token < len(obj):
        return obj[token]
    return sentinel
''',
            "src/extract.py": '''"""Nested dict/list path extractor."""

from src.lexer import tokenize_path
from src.resolver import step_lookup

_MISSING = object()


def extract_path(data: object, path: str, default: object = None) -> object:
    if not path:
        return data
    cur = data
    for tok in tokenize_path(path):
        cur = step_lookup(cur, tok, _MISSING)
        if cur is _MISSING:
            return default
    return cur
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/resolver.py",
                clean_snippet='''    if isinstance(obj, list) and -len(obj) <= token < len(obj):
        return obj[token]
    return sentinel''',
                buggy_snippet='''    if isinstance(obj, list):
        return obj[token]
    return sentinel''',
            )
        ],
        visible_tests={
            "tests_visible/test_extract.py": '''from src.extract import extract_path


def test_out_of_range_index_returns_default():
    payload = {"users": [{"name": "ada"}]}
    assert extract_path(payload, "users[0].name") == "ada"
    assert extract_path(payload, "users[5].name", default="none") == "none"
'''
        },
        hidden_tests={
            "tests_hidden/test_extract_hidden.py": '''from src.extract import extract_path


def test_none_value_and_negative_index():
    payload = {"meta": None, "nums": [10, 20]}
    assert extract_path({"a": None}, "a") is None
    assert extract_path(payload, "meta.tag", default="fallback") == "fallback"
    assert extract_path(payload, "nums[-1]") == 20
    assert extract_path(payload, "nums[-9]", default=-1) == -1
'''
        },
    ),
    TaskSpec(
        task_id="ho_15_dep_resolver",
        split="held_out",
        difficulty="hard",
        bug_type="missing_edge_case",
        title="Handle unconstrained packages in dependency lockfile resolver",
        description="Fix resolve_pins so a package with an empty requirement list resolves to latest available version.",
        clean_files={
            "src/__init__.py": "",
            "src/models.py": '''"""Package version models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Requirement:
    name: str
    allowed_versions: tuple[str, ...]
''',
            "src/solver.py": '''"""Intersection-based version solver."""

from src.models import Requirement


def pick_version(available: list[str], reqs: list[Requirement]) -> str:
    if not available:
        raise ValueError("no available versions")
    candidates = set(available)
    for req in reqs:
        if req.allowed_versions:
            candidates &= set(req.allowed_versions)
    ordered = [v for v in available if v in candidates]
    if not ordered:
        raise ValueError("incompatible version constraints")
    return ordered[-1]
''',
            "src/lockfile.py": '''"""Multi-package lockfile generator."""

from src.models import Requirement
from src.solver import pick_version


def build_lockfile(
    registry: dict[str, list[str]],
    requirements: list[Requirement],
) -> dict[str, str]:
    grouped: dict[str, list[Requirement]] = {pkg: [] for pkg in registry}
    for req in requirements:
        if req.name not in grouped:
            raise ValueError(f"unknown package: {req.name}")
        grouped[req.name].append(req)
    return {
        pkg: pick_version(versions, grouped[pkg])
        for pkg, versions in sorted(registry.items())
    }
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/solver.py",
                clean_snippet='''    for req in reqs:
        if req.allowed_versions:
            candidates &= set(req.allowed_versions)''',
                buggy_snippet='''    for req in reqs:
        candidates &= set(req.allowed_versions)''',
            )
        ],
        visible_tests={
            "tests_visible/test_lockfile.py": '''from src.lockfile import build_lockfile
from src.models import Requirement


def test_empty_allowed_versions_means_any():
    reg = {"httpx": ["0.26", "0.27"]}
    reqs = [Requirement("httpx", ())]
    assert build_lockfile(reg, reqs) == {"httpx": "0.27"}
'''
        },
        hidden_tests={
            "tests_hidden/test_lockfile_hidden.py": '''import pytest
from src.lockfile import build_lockfile
from src.models import Requirement


def test_intersection_and_conflict():
    reg = {"pydantic": ["2.6", "2.7", "2.8"]}
    reqs = [
        Requirement("pydantic", ("2.6", "2.7")),
        Requirement("pydantic", ("2.7", "2.8")),
    ]
    assert build_lockfile(reg, reqs) == {"pydantic": "2.7"}
    with pytest.raises(ValueError):
        build_lockfile(reg, [Requirement("pydantic", ("2.6",)), Requirement("pydantic", ("2.8",))])
'''
        },
    ),
    # --- wrong_default (5) ---
    TaskSpec(
        task_id="ho_16_unique_slug",
        split="held_out",
        difficulty="easy",
        bug_type="wrong_default",
        title="Start duplicate slug suffix counter at 2 by default",
        description="Fix unique_slug default start_index so first collision becomes '<slug>-2'.",
        clean_files={
            "src/__init__.py": "",
            "src/slugger.py": '''"""Unique slug deduplication helper."""


def unique_slug(base: str, existing: set[str], start_index: int = 2) -> str:
    """Return base if unused, otherwise '<base>-N' starting from start_index."""
    if base not in existing:
        return base
    idx = start_index
    while f"{base}-{idx}" in existing:
        idx += 1
    return f"{base}-{idx}"
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/slugger.py",
                clean_snippet="def unique_slug(base: str, existing: set[str], start_index: int = 2) -> str:",
                buggy_snippet="def unique_slug(base: str, existing: set[str], start_index: int = 0) -> str:",
            )
        ],
        visible_tests={
            "tests_visible/test_slugger.py": '''from src.slugger import unique_slug


def test_first_collision_starts_at_two():
    assert unique_slug("post", {"post"}) == "post-2"
    assert unique_slug("post", {"post", "post-2"}) == "post-3"
'''
        },
        hidden_tests={
            "tests_hidden/test_slugger_hidden.py": '''from src.slugger import unique_slug


def test_unused_and_custom_start():
    assert unique_slug("home", {"about"}) == "home"
    assert unique_slug("item", {"item"}, start_index=10) == "item-10"
'''
        },
    ),
    TaskSpec(
        task_id="ho_17_header_map",
        split="held_out",
        difficulty="medium",
        bug_type="wrong_default",
        title="Default HeaderMap to case-insensitive lookups",
        description="Fix HeaderMap default so HTTP headers match case-insensitively by default.",
        clean_files={
            "src/__init__.py": "",
            "src/normalize.py": '''"""Header key normalization."""


def normalize_key(name: str, case_sensitive: bool) -> str:
    return name if case_sensitive else name.lower()
''',
            "src/headers.py": '''"""HTTP header dictionary."""

from src.normalize import normalize_key


class HeaderMap:
    def __init__(self, case_sensitive: bool = False) -> None:
        self.case_sensitive = case_sensitive
        self._store: dict[str, str] = {}

    def set(self, name: str, value: str) -> None:
        self._store[normalize_key(name, self.case_sensitive)] = value

    def get(self, name: str, default: str | None = None) -> str | None:
        return self._store.get(normalize_key(name, self.case_sensitive), default)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/headers.py",
                clean_snippet="    def __init__(self, case_sensitive: bool = False) -> None:",
                buggy_snippet="    def __init__(self, case_sensitive: bool = True) -> None:",
            )
        ],
        visible_tests={
            "tests_visible/test_headers.py": '''from src.headers import HeaderMap


def test_case_insensitive_by_default():
    headers = HeaderMap()
    headers.set("Content-Type", "application/json")
    assert headers.get("content-type") == "application/json"
'''
        },
        hidden_tests={
            "tests_hidden/test_headers_hidden.py": '''from src.headers import HeaderMap


def test_overwrite_and_explicit_sensitive():
    h = HeaderMap()
    h.set("X-Token", "a")
    h.set("x-token", "b")
    assert h.get("X-TOKEN") == "b"

    strict = HeaderMap(case_sensitive=True)
    strict.set("Key", "1")
    assert strict.get("key") is None
'''
        },
    ),
    TaskSpec(
        task_id="ho_18_table_align",
        split="held_out",
        difficulty="medium",
        bug_type="wrong_default",
        title="Default format_cell alignment to left",
        description="Fix format_table default alignment to left-justify text columns.",
        clean_files={
            "src/__init__.py": "",
            "src/widths.py": '''"""Column width computation."""


def column_widths(rows: list[list[str]]) -> list[int]:
    if not rows:
        return []
    cols = len(rows[0])
    return [max(len(str(row[c])) for row in rows) for c in range(cols)]
''',
            "src/table.py": '''"""Plain-text table formatter."""

from src.widths import column_widths


def format_cell(text: str, width: int, align: str = "left") -> str:
    if align == "right":
        return text.rjust(width)
    if align == "center":
        return text.center(width)
    return text.ljust(width)


def format_table(rows: list[list[str]], align: str = "left") -> str:
    widths = column_widths(rows)
    lines = [" | ".join(format_cell(str(val), widths[i], align) for i, val in enumerate(row)) for row in rows]
    return "\\n".join(lines)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/table.py",
                clean_snippet='def format_table(rows: list[list[str]], align: str = "left") -> str:',
                buggy_snippet='def format_table(rows: list[list[str]], align: str = "right") -> str:',
            )
        ],
        visible_tests={
            "tests_visible/test_table.py": '''from src.table import format_table


def test_default_left_aligned():
    out = format_table([["name", "age"], ["ada", "36"]])
    assert out == "name | age\\nada  | 36 "
'''
        },
        hidden_tests={
            "tests_hidden/test_table_hidden.py": '''from src.table import format_table


def test_empty_and_explicit_right():
    assert format_table([]) == ""
    assert format_table([["a"], ["bbb"]], align="right") == "  a\\nbbb"
'''
        },
    ),
    TaskSpec(
        task_id="ho_19_session_store",
        split="held_out",
        difficulty="hard",
        bug_type="wrong_default",
        title="Isolate default scopes list across Session instances",
        description="Fix Session default scopes so scopes granted to one session do not leak into subsequent sessions.",
        clean_files={
            "src/__init__.py": "",
            "src/token.py": '''"""Deterministic session token formatter."""


def make_token(user_id: str, seq: int) -> str:
    return f"tok_{user_id}_{seq}"
''',
            "src/store.py": '''"""Session object with per-session scopes."""


class Session:
    def __init__(self, token: str, user_id: str, scopes: list[str] | None = None) -> None:
        self.token = token
        self.user_id = user_id
        self.scopes: list[str] = list(scopes) if scopes is not None else []

    def grant(self, scope: str) -> None:
        if scope not in self.scopes:
            self.scopes.append(scope)
''',
            "src/session.py": '''"""Session manager."""

from src.store import Session
from src.token import make_token


class SessionManager:
    def __init__(self) -> None:
        self._seq = 0
        self._sessions: dict[str, Session] = {}

    def create(self, user_id: str) -> Session:
        self._seq += 1
        tok = make_token(user_id, self._seq)
        sess = Session(token=tok, user_id=user_id)
        self._sessions[tok] = sess
        return sess

    def get(self, token: str) -> Session | None:
        return self._sessions.get(token)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/store.py",
                clean_snippet='''    def __init__(self, token: str, user_id: str, scopes: list[str] | None = None) -> None:
        self.token = token
        self.user_id = user_id
        self.scopes: list[str] = list(scopes) if scopes is not None else []''',
                buggy_snippet='''    def __init__(self, token: str, user_id: str, scopes: list[str] = []) -> None:
        self.token = token
        self.user_id = user_id
        self.scopes = scopes''',
            )
        ],
        visible_tests={
            "tests_visible/test_session.py": '''from src.session import SessionManager


def test_session_scopes_do_not_leak():
    mgr = SessionManager()
    admin = mgr.create("u1")
    admin.grant("admin")
    guest = mgr.create("u2")
    assert guest.scopes == []
'''
        },
        hidden_tests={
            "tests_hidden/test_session_hidden.py": '''from src.session import SessionManager


def test_grant_dedup_and_lookup():
    mgr = SessionManager()
    s1 = mgr.create("alice")
    s1.grant("read")
    s1.grant("read")
    assert s1.scopes == ["read"]
    assert mgr.get(s1.token) is s1
'''
        },
    ),
    TaskSpec(
        task_id="ho_20_metrics_buckets",
        split="held_out",
        difficulty="hard",
        bug_type="wrong_default",
        title="Isolate histogram bucket dicts across MetricsCollector instances",
        description="Fix MetricsCollector so separate collectors do not share recorded sample buckets.",
        clean_files={
            "src/__init__.py": "",
            "src/sample.py": '''"""Numeric sample validation."""


def validate_sample(value: float) -> float:
    if value < 0:
        raise ValueError("latency sample must be non-negative")
    return float(value)
''',
            "src/buckets.py": '''"""Bucketed metric storage."""


class BucketStore:
    def __init__(self, buckets: dict[str, list[float]] | None = None) -> None:
        self.buckets: dict[str, list[float]] = (
            {k: list(v) for k, v in buckets.items()} if buckets is not None else {}
        )

    def append(self, name: str, value: float) -> None:
        self.buckets.setdefault(name, []).append(value)
''',
            "src/aggregator.py": '''"""Summary aggregator over bucketed latency samples."""

from src.buckets import BucketStore
from src.sample import validate_sample


class MetricsCollector:
    def __init__(self) -> None:
        self._store = BucketStore()

    def record(self, metric: str, value: float) -> None:
        self._store.append(metric, validate_sample(value))

    def mean(self, metric: str) -> float | None:
        vals = self._store.buckets.get(metric, [])
        if not vals:
            return None
        return round(sum(vals) / len(vals), 4)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/buckets.py",
                clean_snippet='''    def __init__(self, buckets: dict[str, list[float]] | None = None) -> None:
        self.buckets: dict[str, list[float]] = (
            {k: list(v) for k, v in buckets.items()} if buckets is not None else {}
        )''',
                buggy_snippet='''    def __init__(self, buckets: dict[str, list[float]] = {}) -> None:
        self.buckets = buckets''',
            )
        ],
        visible_tests={
            "tests_visible/test_aggregator.py": '''from src.aggregator import MetricsCollector


def test_collectors_isolated():
    c1 = MetricsCollector()
    c1.record("lat", 10.0)
    c2 = MetricsCollector()
    assert c2.mean("lat") is None
'''
        },
        hidden_tests={
            "tests_hidden/test_aggregator_hidden.py": '''import pytest
from src.aggregator import MetricsCollector


def test_mean_and_validation():
    c = MetricsCollector()
    c.record("api", 2.0)
    c.record("api", 4.0)
    assert c.mean("api") == 3.0
    with pytest.raises(ValueError):
        c.record("api", -1.0)
'''
        },
    ),
    # --- state_mutation (5) ---
    TaskSpec(
        task_id="ho_21_top_k_scores",
        split="held_out",
        difficulty="easy",
        bug_type="state_mutation",
        title="Avoid sorting caller list in-place in top_k_scores",
        description="Make top_k_scores return highest k scores without mutating the caller's list order.",
        clean_files={
            "src/__init__.py": "",
            "src/leaderboard.py": '''"""Leaderboard score ranking."""


def top_k_scores(scores: list[int], k: int) -> list[int]:
    """Return top k scores descending without mutating input list."""
    if k < 0:
        raise ValueError("k must be >= 0")
    if k == 0:
        return []
    return sorted(scores, reverse=True)[:k]
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/leaderboard.py",
                clean_snippet="    return sorted(scores, reverse=True)[:k]",
                buggy_snippet='''    scores.sort(reverse=True)
    return scores[:k]''',
            )
        ],
        visible_tests={
            "tests_visible/test_leaderboard.py": '''from src.leaderboard import top_k_scores


def test_caller_list_order_preserved():
    orig = [10, 50, 20, 40]
    assert top_k_scores(orig, 2) == [50, 40]
    assert orig == [10, 50, 20, 40]
'''
        },
        hidden_tests={
            "tests_hidden/test_leaderboard_hidden.py": '''import pytest
from src.leaderboard import top_k_scores


def test_k_zero_and_larger_than_len():
    assert top_k_scores([3, 1, 2], 0) == []
    assert top_k_scores([3, 1, 2], 10) == [3, 2, 1]
    with pytest.raises(ValueError):
        top_k_scores([1], -1)
'''
        },
    ),
    TaskSpec(
        task_id="ho_22_pipeline_dryrun",
        split="held_out",
        difficulty="medium",
        bug_type="state_mutation",
        title="Keep payload untouched during failed or dry-run pipeline",
        description="Fix run_pipeline so caller payload dict is not mutated in place.",
        clean_files={
            "src/__init__.py": "",
            "src/step.py": '''"""Pipeline step definitions."""

from copy import deepcopy


def clone_payload(payload: dict) -> dict:
    return deepcopy(payload)
''',
            "src/pipeline.py": '''"""Transform pipeline executor."""

from typing import Callable
from src.step import clone_payload


def run_pipeline(payload: dict, steps: list[Callable[[dict], None]]) -> dict:
    """Apply in-place step functions to a deep copy of payload and return the result."""
    ctx = clone_payload(payload)
    for fn in steps:
        fn(ctx)
    return ctx
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/step.py",
                clean_snippet="    return deepcopy(payload)",
                buggy_snippet="    return payload",
            )
        ],
        visible_tests={
            "tests_visible/test_pipeline.py": '''from src.pipeline import run_pipeline


def test_input_payload_not_mutated():
    def add_flag(d: dict) -> None:
        d["nested"]["done"] = True

    orig = {"nested": {"done": False}}
    out = run_pipeline(orig, [add_flag])
    assert out["nested"]["done"] is True
    assert orig["nested"]["done"] is False
'''
        },
        hidden_tests={
            "tests_hidden/test_pipeline_hidden.py": '''import pytest
from src.pipeline import run_pipeline


def test_failed_step_leaves_original_clean():
    def step1(d: dict) -> None:
        d["tags"].append("step1")

    def boom(d: dict) -> None:
        raise RuntimeError("stop")

    orig = {"tags": []}
    with pytest.raises(RuntimeError):
        run_pipeline(orig, [step1, boom])
    assert orig == {"tags": []}
'''
        },
    ),
    TaskSpec(
        task_id="ho_23_graph_virtual_edge",
        split="held_out",
        difficulty="medium",
        bug_type="state_mutation",
        title="Deep-copy adjacency lists in with_virtual_edge",
        description="Fix with_virtual_edge so adding a hypothetical edge does not mutate caller's graph.",
        clean_files={
            "src/__init__.py": "",
            "src/node.py": '''"""Adjacency copy helper."""


def copy_adj(adj: dict[str, list[str]]) -> dict[str, list[str]]:
    return {node: list(neighbors) for node, neighbors in adj.items()}
''',
            "src/graph.py": '''"""Graph simulation helpers."""

from src.node import copy_adj


def with_virtual_edge(adj: dict[str, list[str]], src: str, dst: str) -> dict[str, list[str]]:
    """Return a new adjacency map with directed edge src -> dst added."""
    cloned = copy_adj(adj)
    cloned.setdefault(src, [])
    cloned.setdefault(dst, [])
    if dst not in cloned[src]:
        cloned[src].append(dst)
    return cloned
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/node.py",
                clean_snippet="    return {node: list(neighbors) for node, neighbors in adj.items()}",
                buggy_snippet="    return dict(adj)",
            )
        ],
        visible_tests={
            "tests_visible/test_graph.py": '''from src.graph import with_virtual_edge


def test_original_graph_unmodified():
    base = {"a": ["b"], "b": []}
    sim = with_virtual_edge(base, "a", "c")
    assert sim["a"] == ["b", "c"]
    assert base["a"] == ["b"]
'''
        },
        hidden_tests={
            "tests_hidden/test_graph_hidden.py": '''from src.graph import with_virtual_edge


def test_duplicate_edge_and_new_nodes():
    base = {"x": ["y"], "y": []}
    sim1 = with_virtual_edge(base, "x", "y")
    assert sim1["x"] == ["y"]
    sim2 = with_virtual_edge(base, "m", "n")
    assert "m" in sim2 and "m" not in base
'''
        },
    ),
    TaskSpec(
        task_id="ho_24_undo_history",
        split="held_out",
        difficulty="hard",
        bug_type="state_mutation",
        title="Snapshot document lines by copy in undo history",
        description="Fix SnapshotBuffer so editing the document after saving a snapshot does not corrupt undo.",
        clean_files={
            "src/__init__.py": "",
            "src/snapshot.py": '''"""Immutable-by-copy text line snapshot."""


def take_snapshot(lines: list[str]) -> list[str]:
    return list(lines)
''',
            "src/document.py": '''"""Line-based text buffer."""


class Document:
    def __init__(self, lines: list[str] | None = None) -> None:
        self.lines: list[str] = list(lines) if lines else []

    def append_line(self, line: str) -> None:
        self.lines.append(line)

    def replace_all(self, lines: list[str]) -> None:
        self.lines[:] = list(lines)
''',
            "src/history.py": '''"""Undo stack for Document."""

from src.document import Document
from src.snapshot import take_snapshot


class UndoEditor:
    def __init__(self, initial: list[str] | None = None) -> None:
        self.doc = Document(initial)
        self._undo: list[list[str]] = []

    def append(self, line: str) -> None:
        self._undo.append(take_snapshot(self.doc.lines))
        self.doc.append_line(line)

    def undo(self) -> bool:
        if not self._undo:
            return False
        prev = self._undo.pop()
        self.doc.replace_all(prev)
        return True
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/snapshot.py",
                clean_snippet="    return list(lines)",
                buggy_snippet="    return lines",
            )
        ],
        visible_tests={
            "tests_visible/test_history.py": '''from src.history import UndoEditor


def test_undo_restores_previous_lines():
    ed = UndoEditor(["one"])
    ed.append("two")
    assert ed.doc.lines == ["one", "two"]
    assert ed.undo() is True
    assert ed.doc.lines == ["one"]
'''
        },
        hidden_tests={
            "tests_hidden/test_history_hidden.py": '''from src.history import UndoEditor


def test_multiple_undos_and_empty_stack():
    ed = UndoEditor([])
    assert ed.undo() is False
    ed.append("a")
    ed.append("b")
    ed.append("c")
    assert ed.undo() is True
    assert ed.doc.lines == ["a", "b"]
    assert ed.undo() is True
    assert ed.doc.lines == ["a"]
'''
        },
    ),
    TaskSpec(
        task_id="ho_25_order_quote",
        split="held_out",
        difficulty="hard",
        bug_type="state_mutation",
        title="Keep resting order quantities unchanged during quote_fill",
        description="Make quote_fill read-only so quoting a fill does not consume resting book liquidity.",
        clean_files={
            "src/__init__.py": "",
            "src/order.py": '''"""Limit order model."""

from dataclasses import dataclass


@dataclass
class LimitOrder:
    order_id: str
    price: float
    qty: int
''',
            "src/matcher.py": '''"""Pure fill simulation over sorted asks."""

from src.order import LimitOrder


def simulate_fill(asks: list[LimitOrder], wanted_qty: int) -> tuple[int, float]:
    remaining = wanted_qty
    cost = 0.0
    for order in asks:
        if remaining <= 0:
            break
        take = min(remaining, order.qty)
        cost += take * order.price
        remaining -= take
    filled = wanted_qty - remaining
    return filled, round(cost, 2)
''',
            "src/book.py": '''"""Order book quote and fill API."""

from src.matcher import simulate_fill
from src.order import LimitOrder


class AskBook:
    def __init__(self, asks: list[LimitOrder]) -> None:
        self._asks = sorted(asks, key=lambda o: o.price)

    def quote_fill(self, wanted_qty: int) -> tuple[int, float]:
        if wanted_qty < 0:
            raise ValueError("wanted_qty must be >= 0")
        return simulate_fill(self._asks, wanted_qty)

    def total_available(self) -> int:
        return sum(o.qty for o in self._asks)
''',
        },
        bug_patches=[
            BugPatch(
                file_path="src/matcher.py",
                clean_snippet='''        take = min(remaining, order.qty)
        cost += take * order.price
        remaining -= take''',
                buggy_snippet='''        take = min(remaining, order.qty)
        order.qty -= take
        cost += take * order.price
        remaining -= take''',
            )
        ],
        visible_tests={
            "tests_visible/test_book.py": '''from src.book import AskBook
from src.order import LimitOrder


def test_quote_does_not_deplete_book():
    book = AskBook([LimitOrder("o1", 10.0, 5), LimitOrder("o2", 12.0, 5)])
    assert book.quote_fill(7) == (7, 74.0)
    assert book.total_available() == 10
    assert book.quote_fill(7) == (7, 74.0)
'''
        },
        hidden_tests={
            "tests_hidden/test_book_hidden.py": '''import pytest
from src.book import AskBook
from src.order import LimitOrder


def test_partial_fill_and_zero_qty():
    book = AskBook([LimitOrder("o2", 15.0, 2), LimitOrder("o1", 5.0, 3)])
    assert book.quote_fill(10) == (5, 45.0)
    assert book.quote_fill(0) == (0, 0.0)
    with pytest.raises(ValueError):
        book.quote_fill(-1)
'''
        },
    ),
]
