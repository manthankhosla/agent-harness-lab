"""Deterministic session token formatter."""


def make_token(user_id: str, seq: int) -> str:
    return f"tok_{user_id}_{seq}"
