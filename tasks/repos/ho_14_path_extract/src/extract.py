"""Nested dict/list path extractor."""

from src.lexer import tokenize_path
from src.resolver import step_lookup

_MISSING = object()


def extract_path(data: object, path: str, default: object = None) -> object:
    if not path:
        return data
    cur = data
    for tok in tokenize_path(path):
        cur = step_lookup(cur, tok, _MISSING)
        if cur is _MISSING:
            return default
    return cur
