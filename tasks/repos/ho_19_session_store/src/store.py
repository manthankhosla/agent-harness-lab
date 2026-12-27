"""Session object with per-session scopes."""


class Session:
    def __init__(self, token: str, user_id: str, scopes: list[str] = []) -> None:
        self.token = token
        self.user_id = user_id
        self.scopes = scopes

    def grant(self, scope: str) -> None:
        if scope not in self.scopes:
            self.scopes.append(scope)
