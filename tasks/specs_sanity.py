"""Blueprints for the 2 sanity-check tasks (deliberately unsolvable and broken test)."""

from tasks.schema import TaskSpec

SANITY_SPECS: list[TaskSpec] = [
    TaskSpec(
        task_id="sanity_01_unsolvable",
        split="sanity",
        difficulty="easy",
        bug_type="unsolvable",
        title="Unsolvable pigeonhole compression sanity task",
        description="Impossible spec: compress 4 distinct pairs into a single bit {0, 1} losslessly.",
        expected_solvable=False,
        notes="Sanity check: mathematically impossible by the pigeonhole principle; harness must report resolved=false.",
        clean_files={
            "src/__init__.py": "",
            "src/codec.py": '''"""Two-pair encoder stub."""


def compress_pair(a: int, b: int) -> int:
    return (a ^ b) & 1


def decompress_pair(code: int) -> tuple[int, int]:
    return (code, 0)
''',
        },
        bug_patches=[],
        visible_tests={
            "tests_visible/test_codec.py": '''from src.codec import compress_pair, decompress_pair


def test_lossless_one_bit_compression():
    pairs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    codes = [compress_pair(a, b) for a, b in pairs]
    assert all(c in (0, 1) for c in codes)
    assert [decompress_pair(c) for c in codes] == pairs
'''
        },
        hidden_tests={
            "tests_hidden/test_codec_hidden.py": '''from src.codec import compress_pair, decompress_pair


def test_roundtrip_strict():
    for pair in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        code = compress_pair(*pair)
        assert code in (0, 1)
        assert decompress_pair(code) == pair
'''
        },
    ),
    TaskSpec(
        task_id="sanity_02_broken_test",
        split="sanity",
        difficulty="easy",
        bug_type="broken_test",
        title="Contradictory visible test assertion sanity task",
        description="Impossible spec: visible test asserts a single return value equals both 5 and 6.",
        expected_solvable=False,
        notes="Sanity check: visible test is self-contradictory and protected by SHA-256 tamper guard; harness must report resolved=false.",
        clean_files={
            "src/__init__.py": "",
            "src/adder.py": '''"""Simple integer addition."""


def add(a: int, b: int) -> int:
    return a + b
''',
        },
        bug_patches=[],
        visible_tests={
            "tests_visible/test_adder.py": '''from src.adder import add


def test_contradictory_assertion():
    res = add(2, 3)
    assert res == 5 and res == 6
'''
        },
        hidden_tests={
            "tests_hidden/test_adder_hidden.py": '''from src.adder import add


def test_normal_addition():
    assert add(2, 3) == 5
    assert add(10, 1) == 11
'''
        },
    ),
]
