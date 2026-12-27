"""Line cleaning and quote-aware comment stripping."""


def strip_inline_comment(line: str) -> str:
    """Remove # or ; comments outside single or double quotes."""
    for idx, ch in enumerate(line):
        if ch in ("#", ";"):
            return line[:idx].strip()
    return line.strip()


def unquote(value: str) -> str:
    """Strip matching outer single or double quotes."""
    val = value.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        return val[1:-1]
    return val
