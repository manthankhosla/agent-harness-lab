from src.lockfile import build_lockfile
from src.models import Requirement


def test_empty_allowed_versions_means_any():
    reg = {"httpx": ["0.26", "0.27"]}
    reqs = [Requirement("httpx", ())]
    assert build_lockfile(reg, reqs) == {"httpx": "0.27"}
