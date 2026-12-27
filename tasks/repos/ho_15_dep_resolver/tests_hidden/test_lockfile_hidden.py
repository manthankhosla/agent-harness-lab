import pytest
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
