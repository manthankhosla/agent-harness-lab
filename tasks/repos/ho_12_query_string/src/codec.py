"""URL percent/plus decoding helper."""

from urllib.parse import unquote_plus


def decode_part(part: str) -> str:
    return unquote_plus(part)
