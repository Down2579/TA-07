
"""
TuturIn Ollama Client
Version: 1.0.0

Responsible for communicating with the local Ollama API.
Uses Python standard library only.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from typing import Any, Dict, Optional


class OllamaClientError(Exception):
    """Raised when Ollama communication fails."""


class OllamaClient:

    DEFAULT_BASE_URL = "http://localhost:11434"
    DEFAULT_MODEL = "qwen3:4b-instruct-2507-q4_K_M"
    DEFAULT_TIMEOUT = 180

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        model: str = DEFAULT_MODEL,
        timeout: int = DEFAULT_TIMEOUT,
        keep_alive: str = "10m",
    ):
        if not base_url:
            raise ValueError("base_url tidak boleh kosong.")

        if not model:
            raise ValueError("model tidak boleh kosong.")

        if timeout <= 0:
            raise ValueError("timeout harus lebih besar dari 0.")

        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.keep_alive = keep_alive

    def _request(
        self,
        endpoint: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        url = f"{self.base_url}{endpoint}"

        data = None

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if payload is not None:
            data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            url=url,
            data=data,
            headers=headers,
            method="POST" if data is not None else "GET",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout,
            ) as response:

                raw_response = response.read().decode("utf-8")

                return json.loads(raw_response)

        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode(
                "utf-8",
                errors="replace",
            )

            raise OllamaClientError(
                f"Ollama HTTP Error {exc.code}: {error_body}"
            ) from exc

        except urllib.error.URLError as exc:
            raise OllamaClientError(
                "Tidak dapat terhubung ke Ollama. "
                "Pastikan Ollama sedang berjalan. "
                f"Detail: {exc.reason}"
            ) from exc

        except TimeoutError as exc:
            raise OllamaClientError(
                f"Permintaan Ollama melewati timeout "
                f"{self.timeout} detik."
            ) from exc

        except json.JSONDecodeError as exc:
            raise OllamaClientError(
                "Respons Ollama bukan JSON yang valid."
            ) from exc

    def health_check(self) -> Dict[str, Any]:
        """
        Verify Ollama server availability.
        """

        response = self._request("/api/tags")

        models = response.get("models", [])

        available_models = [
            item.get("name")
            for item in models
        ]

        model_available = any(
            name == self.model
            for name in available_models
        )

        return {
            "success": True,
            "server": self.base_url,
            "model": self.model,
            "model_available": model_available,
            "available_models": available_models,
        }

    def chat(
        self,
        messages: list[Dict[str, str]],
        format: Optional[Any] = None,
        temperature: float = 0.1,
        top_p: float = 0.9,
        think: bool = False,
    ) -> Dict[str, Any]:
        """
        Send a chat request to Ollama.

        Args:
            messages: Chat messages.
            format: None, "json", or JSON schema.
            temperature: Sampling temperature.
            top_p: Nucleus sampling.
            think: Enable or disable Qwen thinking mode.

        Returns:
            Normalized response from Ollama.
        """

        if not messages:
            raise ValueError("messages tidak boleh kosong.")

        if not 0 <= temperature <= 2:
            raise ValueError("temperature harus antara 0 dan 2.")

        if not 0 < top_p <= 1:
            raise ValueError("top_p harus lebih dari 0 dan maksimal 1.")

        for message in messages:
            if not isinstance(message, dict):
                raise ValueError("Setiap message harus berupa dictionary.")

            if message.get("role") not in {
                "system",
                "user",
                "assistant",
            }:
                raise ValueError("Role message tidak valid.")

            if not isinstance(message.get("content"), str):
                raise ValueError("Content message harus berupa string.")

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": think,
            "keep_alive": self.keep_alive,
            "options": {
                "temperature": temperature,
                "top_p": top_p,
            },
        }

        if format is not None:
            payload["format"] = format

        response = self._request(
            endpoint="/api/chat",
            payload=payload,
        )

        message_data = response.get("message", {})

        content = message_data.get("content", "")

        if not isinstance(content, str):
            raise OllamaClientError(
                "Format content dari Ollama tidak valid."
            )

        return {
            "success": True,
            "model": response.get("model", self.model),
            "content": content,
            "done": response.get("done", False),
            "total_duration": response.get("total_duration"),
            "prompt_eval_count": response.get("prompt_eval_count"),
            "eval_count": response.get("eval_count"),
            "thinking": message_data.get("thinking"),
        }

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.1,
    ) -> Dict[str, Any]:
        """
        Simple text generation using chat API.
        """

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt tidak boleh kosong.")

        messages = []

        if system:
            messages.append({
                "role": "system",
                "content": system,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        return self.chat(
            messages=messages,
            temperature=temperature,
        )
