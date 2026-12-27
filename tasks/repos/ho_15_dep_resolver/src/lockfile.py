"""Multi-package lockfile generator."""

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
