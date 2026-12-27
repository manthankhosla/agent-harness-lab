"""Session manager."""

from src.store import Session
from src.token import make_token


class SessionManager:
    def __init__(self) -> None:
        self._seq = 0
        self._sessions: dict[str, Session] = {}

    def create(self, user_id: str) -> Session:
        self._seq += 1
        tok = make_token(user_id, self._seq)
        sess = Session(token=tok, user_id=user_id)
        self._sessions[tok] = sess
        return sess

    def get(self, token: str) -> Session | None:
        return self._sessions.get(token)
