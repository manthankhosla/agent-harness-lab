"""Minimal INI configuration parser."""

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
