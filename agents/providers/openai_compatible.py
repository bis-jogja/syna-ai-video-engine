"""OpenAI-compatible model adapter for SYNA agents.

Configuration is supplied only through environment variables:
  SYNA_LLM_BASE_URL  e.g. http://127.0.0.1:11434/v1
  SYNA_LLM_MODEL     e.g. qwen2.5:3b
  SYNA_LLM_API_KEY   optional for local Ollama; required by many hosted providers

No credentials are stored, logged, or committed. This adapter is opt-in and is
not called by CI. A provider must be configured and smoke-tested before agents
can be marked active.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


class ProviderNotConfigured(RuntimeError):
    pass


class ProviderRequestError(RuntimeError):
    pass


@dataclass(frozen=True)
class ProviderConfig:
    base_url: str
    model: str
    api_key: str | None = None
    timeout_seconds: int = 240
    max_attempts: int = 4

    @classmethod
    def from_env(cls) -> "ProviderConfig":
        base_url = os.getenv("SYNA_LLM_BASE_URL", "").strip().rstrip("/")
        model = os.getenv("SYNA_LLM_MODEL", "").strip()
        api_key = os.getenv("SYNA_LLM_API_KEY", "").strip() or None
        if not base_url or not model:
            raise ProviderNotConfigured(
                "Set SYNA_LLM_BASE_URL and SYNA_LLM_MODEL before dispatch."
            )
        if not base_url.startswith(("http://", "https://")):
            raise ProviderNotConfigured("SYNA_LLM_BASE_URL must use HTTP or HTTPS.")
        raw_timeout = os.getenv("SYNA_LLM_TIMEOUT_SECONDS", "240").strip()
        try:
            timeout_seconds = int(raw_timeout)
        except ValueError:
            raise ProviderNotConfigured("SYNA_LLM_TIMEOUT_SECONDS must be an integer.") from None
        if not 30 <= timeout_seconds <= 300:
            raise ProviderNotConfigured("SYNA_LLM_TIMEOUT_SECONDS must be between 30 and 300.")
        return cls(
            base_url=base_url, model=model, api_key=api_key,
            timeout_seconds=timeout_seconds,
        )


class OpenAICompatibleProvider:
    def __init__(self, config: ProviderConfig):
        self.config = config

    def chat(self, *, system: str, user: str,
             temperature: float = 0.2) -> str:
        endpoint = self.config.base_url + "/chat/completions"
        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
        }
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if self.config.api_key:
            headers["Authorization"] = "Bearer " + self.config.api_key
        request = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        retryable_statuses = {429, 500, 502, 503, 504}
        backoff_seconds = (5, 10, 20)
        for attempt in range(self.config.max_attempts):
            try:
                with urllib.request.urlopen(
                    request, timeout=self.config.timeout_seconds
                ) as response:
                    data = json.loads(response.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as exc:
                status = exc.code
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                exc.close()
                if status not in retryable_statuses or attempt + 1 >= self.config.max_attempts:
                    raise ProviderRequestError(
                        f"Provider returned HTTP {status} after {attempt + 1} attempt(s); "
                        "response body suppressed."
                    ) from None
                try:
                    delay = min(max(float(retry_after), 0.0), 30.0) if retry_after else backoff_seconds[min(attempt, len(backoff_seconds) - 1)]
                except ValueError:
                    delay = backoff_seconds[min(attempt, len(backoff_seconds) - 1)]
                time.sleep(delay)
            except urllib.error.URLError as exc:
                raise ProviderRequestError(
                    f"Provider connection failed: {exc.reason}"
                ) from None
            except (TimeoutError, json.JSONDecodeError) as exc:
                raise ProviderRequestError(
                    f"Provider response failed: {type(exc).__name__}"
                ) from None

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ProviderRequestError(
                "Provider response did not contain choices[0].message.content."
            ) from None
        if not isinstance(content, str) or not content.strip():
            raise ProviderRequestError("Provider returned empty assistant content.")
        return content.strip()


def provider_status() -> dict[str, str | bool]:
    try:
        config = ProviderConfig.from_env()
    except ProviderNotConfigured as exc:
        return {"configured": False, "reason": str(exc)}
    return {
        "configured": True,
        "base_url": config.base_url,
        "model": config.model,
        "api_key_present": bool(config.api_key),
    }
