"""Semantic version string parser."""


def parse_semver(version: str) -> tuple[int, int, int]:
    parts = version.lstrip("v").split(".")
    if len(parts) != 3:
        raise ValueError(f"invalid semver: {version}")
    return int(parts[0]), int(parts[1]), int(parts[2])
