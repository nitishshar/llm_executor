"""Provider-agnostic LLM interface and implementations."""

import time
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import httpx
from openai import OpenAI
from pydantic import BaseModel


class LLMResponse(BaseModel):
    """Response from an LLM call."""

    content: str
    model: str
    usage: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = {}


class LLMClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    def call(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Call the LLM with the given prompts and parameters."""
        pass


class OpenAIClient(LLMClient):
    """OpenAI API client implementation."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 60.0,
    ):
        """Initialize OpenAI client."""
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )

    def call(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Call OpenAI API."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if user_prompt:
            messages.append({"role": "user", "content": user_prompt})

        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return LLMResponse(
            content=response.choices[0].message.content or "",
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens if response.usage else None,
                "completion_tokens": response.usage.completion_tokens if response.usage else None,
                "total_tokens": response.usage.total_tokens if response.usage else None,
            },
            metadata={"finish_reason": response.choices[0].finish_reason},
        )


class GenericHTTPClient(LLMClient):
    """Generic HTTP client for OpenAI-compatible APIs."""

    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        timeout: float = 60.0,
    ):
        """Initialize generic HTTP client."""
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.client = httpx.Client(timeout=timeout)

    def call(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Call generic HTTP API (OpenAI-compatible)."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if user_prompt:
            messages.append({"role": "user", "content": user_prompt})

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

        response = self.client.post(
            f"{self.base_url}/v1/chat/completions",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()

        return LLMResponse(
            content=data["choices"][0]["message"]["content"],
            model=data["model"],
            usage=data.get("usage"),
            metadata={"finish_reason": data["choices"][0].get("finish_reason")},
        )


def create_llm_client(
    provider: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    timeout: float = 60.0,
) -> LLMClient:
    """Factory function to create an LLM client based on provider."""
    provider_lower = provider.lower()

    if provider_lower == "openai":
        return OpenAIClient(api_key=api_key, base_url=base_url, timeout=timeout)
    elif provider_lower in ("generic", "http", "custom"):
        if not base_url:
            raise ValueError("base_url is required for generic HTTP client")
        return GenericHTTPClient(base_url=base_url, api_key=api_key, timeout=timeout)
    else:
        raise ValueError(f"Unknown provider: {provider}")

