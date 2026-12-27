"""Single cron field parser."""


def parse_range_token(token: str, min_val: int, max_val: int) -> set[int]:
    if "/" in token:
        base, step_str = token.split("/", 1)
        step = int(step_str)
    else:
        base, step = token, 1
    if step < 1:
        raise ValueError("step must be >= 1")
    if base == "*":
        start, end = min_val, max_val
    elif "-" in base:
        s_str, e_str = base.split("-", 1)
        start, end = int(s_str), int(e_str)
    else:
        val = int(base)
        if not min_val <= val <= max_val:
            raise ValueError("value out of bounds")
        return {val}
    if start < min_val or end > max_val or start > end:
        raise ValueError("range out of bounds")
    return set(range(start, end, step))
