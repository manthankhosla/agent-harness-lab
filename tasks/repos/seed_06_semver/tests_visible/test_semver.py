from src.semver import satisfies_min


def test_exact_minimum_passes():
    assert satisfies_min("1.2.0", "1.2.0") is True
    assert satisfies_min("1.10.0", "1.2.0") is True
