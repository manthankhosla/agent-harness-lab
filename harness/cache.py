"""SQLite disk cache for successful LLM completions (never caches infra errors)."""

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class CachedCompletion:
    response_text: str
    resolved_model_id: str
    tokens_in: int
    tokens_out: int
    usage_estimated: bool
    created_at_utc: str


class LLMCache:
    """Deterministic disk cache keyed by (provider, model, temperature, seed, messages)."""

    def __init__(self, db_path: Path = Path("cache/llm_cache.sqlite")) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS completions (
                    cache_key TEXT PRIMARY KEY,
                    response_text TEXT NOT NULL,
                    resolved_model_id TEXT NOT NULL,
                    tokens_in INTEGER NOT NULL,
                    tokens_out INTEGER NOT NULL,
                    usage_estimated INTEGER NOT NULL,
                    created_at_utc TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def make_key(
        provider: str,
        model: str,
        temperature: float,
        seed: int | None,
        messages: list[dict[str, str]],
    ) -> str:
        payload = {
            "provider": provider,
            "model": model,
            "temperature": temperature,
            "seed": seed,
            "messages": messages,
        }
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def get(self, cache_key: str) -> CachedCompletion | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT response_text, resolved_model_id, tokens_in, tokens_out, usage_estimated, created_at_utc
                FROM completions WHERE cache_key = ?
                """,
                (cache_key,),
            ).fetchone()
        if row is None:
            return None
        return CachedCompletion(
            response_text=row[0],
            resolved_model_id=row[1],
            tokens_in=int(row[2]),
            tokens_out=int(row[3]),
            usage_estimated=bool(row[4]),
            created_at_utc=row[5],
        )

    def put(self, cache_key: str, item: CachedCompletion) -> None:
        now_utc = item.created_at_utc or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO completions
                (cache_key, response_text, resolved_model_id, tokens_in, tokens_out, usage_estimated, created_at_utc)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cache_key,
                    item.response_text,
                    item.resolved_model_id,
                    item.tokens_in,
                    item.tokens_out,
                    int(item.usage_estimated),
                    now_utc,
                ),
            )
