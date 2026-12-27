"""Path expression lexer for a.b[0].c syntax."""

import re

TOKEN_RE = re.compile(r"([^[\].]+)|\[(-?\d+)\]")


def tokenize_path(path: str) -> list[str | int]:
    tokens: list[str | int] = []
    for key_part, idx_part in TOKEN_RE.findall(path):
        if key_part:
            tokens.append(key_part)
        else:
            tokens.append(int(idx_part))
    return tokens
