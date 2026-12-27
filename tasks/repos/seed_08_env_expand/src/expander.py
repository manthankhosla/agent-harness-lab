"""Environment template expander."""

from src.tokens import PATTERN


def expand_env(template: str, env: dict[str, str]) -> str:
    """Expand ${VAR} and ${VAR:-default}; empty string triggers :-default."""

    def replace(match: object) -> str:
        name = match.group(1)
        default = match.group(2)
        val = env.get(name)
        if default is not None:
            return val if val is not None else default
        return val if val is not None else ""

    return PATTERN.sub(replace, template)
