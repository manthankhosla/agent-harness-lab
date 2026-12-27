"""Role permission lookup."""


def collect_actions(roles: list[str], role_map: dict[str, set[str]]) -> set[str]:
    allowed: set[str] = set()
    for role in roles:
        allowed |= role_map.get(role, set())
    return allowed
