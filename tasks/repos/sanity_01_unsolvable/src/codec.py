"""Two-pair encoder stub."""


def compress_pair(a: int, b: int) -> int:
    return (a ^ b) & 1


def decompress_pair(code: int) -> tuple[int, int]:
    return (code, 0)
