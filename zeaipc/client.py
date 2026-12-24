import json
import urllib.error
import urllib.request
from typing import Iterator

from .auth import resolve_api_key


class ZikriyonAIError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class ZikriyonAI:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://api.zikriyonai.zeaipc.in/v1",
        model: str = "zikriyonai-7b",
        timeout: int = 300,
    ):
        resolved = resolve_api_key(api_key)
        if not resolved:
            raise ZikriyonAIError(
                "API key missing. Pass api_key='sk-arc-...', set ZIKRIYONAI_API_KEY, "
                "or call zeaipc.save_api_key('sk-arc-...')."
            )
        self.api_key = resolved
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "zeaipc-python/0.1.0",
        }

    def _normalize_messages(self, prompt_or_messages, system: str | None = None) -> list[dict]:
        if isinstance(prompt_or_messages, str):
            msgs = [{"role": "user", "content": prompt_or_messages}]
        else:
            msgs = list(prompt_or_messages)
        if system and not any(m.get("role") == "system" for m in msgs):
            msgs.insert(0, {"role": "system", "content": system})
        return msgs

    def _handle_http_error(self, exc: urllib.error.HTTPError) -> None:
        raw = exc.read().decode("utf-8", errors="ignore")
        try:
            msg = json.loads(raw).get("error", {}).get("message", raw)
        except json.JSONDecodeError:
            msg = raw
        raise ZikriyonAIError(msg or f"HTTP {exc.code}", status=exc.code) from exc

    def chat(
        self,
        prompt_or_messages,
        *,
        system: str | None = None,
        max_tokens: int = 512,
        temperature: float = 0.7,
    ) -> str:
        body = json.dumps({
            "model": self.model,
            "messages": self._normalize_messages(prompt_or_messages, system=system),
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers=self._headers(),
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as exc:
            self._handle_http_error(exc)
        except urllib.error.URLError as exc:
            raise ZikriyonAIError(f"Connection failed: {exc.reason}") from exc

    def stream(
        self,
        prompt_or_messages,
        *,
        system: str | None = None,
        max_tokens: int = 512,
        temperature: float = 0.7,
    ) -> Iterator[str]:
        body = json.dumps({
            "model": self.model,
            "messages": self._normalize_messages(prompt_or_messages, system=system),
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers=self._headers(),
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                for raw in resp:
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line.startswith("data:"):
                        continue
                    payload = line[5:].strip()
                    if payload == "[DONE]":
                        break
                    chunk = json.loads(payload)
                    delta = chunk.get("choices", [{}])[0].get("delta", {}).get("content")
                    if delta:
                        yield delta
        except urllib.error.HTTPError as exc:
            self._handle_http_error(exc)
        except urllib.error.URLError as exc:
            raise ZikriyonAIError(f"Connection failed: {exc.reason}") from exc

    def models(self) -> list[str]:
        req = urllib.request.Request(f"{self.base_url}/models", headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return [m["id"] for m in data.get("data", [])]
        except urllib.error.HTTPError as exc:
            self._handle_http_error(exc)
        except urllib.error.URLError as exc:
            raise ZikriyonAIError(f"Connection failed: {exc.reason}") from exc
