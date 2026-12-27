"""Safe single-step container lookup."""


def step_lookup(obj: object, token: str | int, sentinel: object) -> object:
    if isinstance(token, str):
        if isinstance(obj, dict) and token in obj:
            return obj[token]
        return sentinel
    if isinstance(obj, list):
        return obj[token]
    return sentinel
