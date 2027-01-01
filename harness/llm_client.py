"""Unified OpenAI-compatible LLM client with proactive RPM throttling, cache, and infra-error separation."""

from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import time
from typing import Callable, Literal

import httpx

from harness.cache import CachedCompletion, LLMCache


def _load_env_file(env_path: Path = Path(".env")) -> None:
    """Load key=value pairs from .env into os.environ without overriding existing vars."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

Provider = Literal["gemini", "groq", "ollama"]

DEFAULT_ENDPOINTS: dict[Provider, str] = {
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "ollama": "http://localhost:11434/v1/chat/completions",
}


class LLMInfraError(RuntimeError):
    """Raised on API rate limits (429), 5xx outages, or network timeouts—never counted as agent failure."""

    def __init__(self, error_type: str, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.status_code = status_code


@dataclass(frozen=True)
class LLMResponse:
    """Normalized LLM completion result with exact token accounting."""

    text: str
    requested_model: str
    resolved_model_id: str
    tokens_in: int
    tokens_out: int
    latency_s: float
    cached: bool
    usage_estimated: bool = False


class RateLimiter:
    """Simple spacing limiter enforcing at most rpm_limit requests per minute."""

    def __init__(
        self,
        rpm_limit: float = 0.0,
        clock: Callable[[], float] = time.monotonic,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        self.min_interval = (60.0 / rpm_limit) if rpm_limit > 0 else 0.0
        self._clock = clock
        self._sleeper = sleeper
        self._last_call: float | None = None

    def wait_turn(self) -> None:
        if self.min_interval <= 0:
            return
        now = self._clock()
        if self._last_call is not None:
            elapsed = now - self._last_call
            if elapsed < self.min_interval:
                self._sleeper(self.min_interval - elapsed)
        self._last_call = self._clock()


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class LLMClient:
    """Thin httpx client supporting Gemini, Groq, and local Ollama via OpenAI-compatible chat API."""

    def __init__(
        self,
        provider: Provider,
        model: str,
        temperature: float = 0.0,
        seed: int | None = 42,
        rpm_limit: float | None = None,
        timeout_seconds: float = 60.0,
        max_transient_retries: int = 2,
        cache: LLMCache | None = None,
        http_client: httpx.Client | None = None,
        api_key: str | None = None,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        _load_env_file()
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.seed = seed
        self.timeout_seconds = timeout_seconds
        self.max_transient_retries = max_transient_retries
        self.cache = cache if cache is not None else LLMCache()
        self._sleeper = sleeper
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=timeout_seconds)

        if rpm_limit is None:
            default_rpm = 0.0 if provider == "ollama" else float(os.getenv("CLOUD_RPM_LIMIT", "10"))
        else:
            default_rpm = rpm_limit
        self.rate_limiter = RateLimiter(rpm_limit=default_rpm, sleeper=sleeper)

        self.endpoint = self._resolve_endpoint(provider)
        self.api_key = api_key if api_key is not None else self._resolve_api_key(provider)

    @staticmethod
    def _resolve_endpoint(provider: Provider) -> str:
        if provider == "ollama":
            base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1").rstrip("/")
            return f"{base}/chat/completions"
        return DEFAULT_ENDPOINTS[provider]

    @staticmethod
    def _resolve_api_key(provider: Provider) -> str:
        if provider == "ollama":
            return "ollama"
        env_var = "GEMINI_API_KEY" if provider == "gemini" else "GROQ_API_KEY"
        key = os.getenv(env_var, "").strip()
        if not key:
            raise LLMInfraError("missing_api_key", f"{env_var} is not set in environment or .env")
        return key

    def chat(self, messages: list[dict[str, str]], max_tokens: int = 1024) -> LLMResponse:
        """Send chat completion request (checked against cache first; retries only brief 503s)."""
        cache_key = LLMCache.make_key(self.provider, self.model, self.temperature, self.seed, messages)
        cached = self.cache.get(cache_key)
        if cached is not None:
            return LLMResponse(
                text=cached.response_text,
                requested_model=self.model,
                resolved_model_id=cached.resolved_model_id,
                tokens_in=cached.tokens_in,
                tokens_out=cached.tokens_out,
                latency_s=0.0,
                cached=True,
                usage_estimated=cached.usage_estimated,
            )

        payload: dict = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": max_tokens,
        }
        if self.seed is not None:
            payload["seed"] = self.seed

        headers = {"Content-Type": "application/json"}
        if self.provider != "ollama":
            headers["Authorization"] = f"Bearer {self.api_key}"

        last_error: LLMInfraError | None = None
        for attempt in range(self.max_transient_retries + 1):
            self.rate_limiter.wait_turn()
            t0 = time.monotonic()
            try:
                resp = self._client.post(self.endpoint, json=payload, headers=headers)
            except httpx.TimeoutException as exc:
                last_error = LLMInfraError("timeout_api", f"API timeout: {exc}")
                if attempt < self.max_transient_retries:
                    self._sleeper(float(attempt + 1))
                    continue
                raise last_error from exc
            except httpx.HTTPError as exc:
                last_error = LLMInfraError("network_error", f"HTTP transport error: {exc}")
                if attempt < self.max_transient_retries:
                    self._sleeper(float(attempt + 1))
                    continue
                raise last_error from exc

            latency_s = round(time.monotonic() - t0, 4)
            if resp.status_code == 429:
                raise LLMInfraError("rate_limit", f"HTTP 429 rate limit: {resp.text[:300]}", status_code=429)

            if resp.status_code == 400 and "seed" in payload and "seed" in resp.text.lower():
                payload.pop("seed", None)
                continue

            if resp.status_code in (500, 502, 503, 504):
                last_error = LLMInfraError(
                    "http_5xx",
                    f"HTTP {resp.status_code}: {resp.text[:300]}",
                    status_code=resp.status_code,
                )
                if attempt < self.max_transient_retries:
                    self._sleeper(float(attempt + 1))
                    continue
                raise last_error

            if resp.status_code >= 400:
                raise LLMInfraError(
                    "http_4xx",
                    f"HTTP {resp.status_code}: {resp.text[:300]}",
                    status_code=resp.status_code,
                )

            data = resp.json()
            text = data["choices"][0]["message"]["content"] or ""
            resolved_model_id = str(data.get("model") or self.model)
            usage = data.get("usage") or {}
            if "prompt_tokens" in usage and "completion_tokens" in usage:
                tokens_in = int(usage["prompt_tokens"])
                tokens_out = int(usage["completion_tokens"])
                estimated = False
            else:
                tokens_in = sum(_estimate_tokens(m.get("content", "")) for m in messages)
                tokens_out = _estimate_tokens(text)
                estimated = True

            self.cache.put(
                cache_key,
                CachedCompletion(
                    response_text=text,
                    resolved_model_id=resolved_model_id,
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    usage_estimated=estimated,
                    created_at_utc=datetime.now(timezone.utc).isoformat(),
                ),
            )
            return LLMResponse(
                text=text,
                requested_model=self.model,
                resolved_model_id=resolved_model_id,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                latency_s=latency_s,
                cached=False,
                usage_estimated=estimated,
            )

        assert last_error is not None
        raise last_error

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> "LLMClient":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
