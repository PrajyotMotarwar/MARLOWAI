"""Hugging Face Inference API client wrapper for MARLOW AI.

Provides high-performance, asynchronous chat completions with:
- Configurable inference provider routing (e.g. :deepinfra, :together)
- Strict error classification (RateLimit, Auth, Timeout, Unavailable)
- Timeout control and latency measurement
- Zero token leakage (server-side only)
"""

import os
import time
import asyncio
from typing import Any, Dict, List, Optional
import structlog
from huggingface_hub import InferenceClient
from huggingface_hub.utils import HfHubHTTPError

from marlow.config import get_settings
from marlow.llm.exceptions import (
    LLMError,
    ModelUnavailableError,
    ProviderUnavailableError,
    RateLimitError,
    AuthenticationError,
    LLMTimeoutError,
    InvalidModelResponseError,
)

logger = structlog.get_logger("marlow.llm.hf_client")


class HFInferenceClient:
    """Wrapper around Hugging Face InferenceClient with custom routing and resilience."""

    def __init__(
        self,
        token: Optional[str] = None,
        timeout: Optional[float] = None,
        default_provider: Optional[str] = None,
    ) -> None:
        self.settings = get_settings()
        self.token = token or self.settings.hf_token or os.environ.get("HF_TOKEN", "")
        self.timeout = timeout or float(self.settings.hf_inference_timeout)
        self.default_provider = default_provider or self.settings.default_hf_provider
        self._sync_client: Optional[InferenceClient] = None

    def _get_client(self) -> InferenceClient:
        """Lazily initialize the underlying InferenceClient."""
        if self._sync_client is None:
            if not self.token:
                logger.warning("HF_TOKEN is not configured. Requests may fail or be rate limited.")
            self._sync_client = InferenceClient(
                api_key=self.token if self.token else None,
                timeout=self.timeout,
            )
        return self._sync_client

    def format_model_id(self, model: str, provider_override: Optional[str] = None) -> str:
        """Format the model identifier with optional provider suffix (e.g. model:deepinfra)."""
        # If model already has a colon suffix, respect it
        if ":" in model:
            return model
        # If an explicit provider override is given
        if provider_override:
            return f"{model}:{provider_override}"
        return model

    def _sync_chat_call(
        self,
        model_id: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> Any:
        """Execute synchronous chat completion call on Hugging Face client."""
        client = self._get_client()
        return client.chat.completions.create(
            model=model_id,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

    async def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        timeout: Optional[float] = None,
        provider_override: Optional[str] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Execute chat completion with automatic provider formatting, timeouts, and error mapping.

        Returns:
            dict containing:
                - content: str
                - model: str
                - usage: dict (prompt_tokens, completion_tokens, total_tokens)
                - latency_ms: float
        """
        formatted_model = self.format_model_id(model, provider_override)
        call_timeout = timeout or self.timeout
        start_time = time.perf_counter()

        logger.debug(
            "Calling Hugging Face Inference API",
            model=formatted_model,
            timeout=call_timeout,
        )

        try:
            # Run the client call in a thread pool to avoid blocking the asyncio event loop
            completion = await asyncio.wait_for(
                asyncio.to_thread(
                    self._sync_chat_call,
                    formatted_model,
                    messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs,
                ),
                timeout=call_timeout,
            )
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0

            # Extract message content
            if not completion or not hasattr(completion, "choices") or not completion.choices:
                raise InvalidModelResponseError(
                    f"Model '{formatted_model}' returned empty choices list.",
                    model_id=formatted_model,
                )

            choice = completion.choices[0]
            message_obj = getattr(choice, "message", None)
            content = getattr(message_obj, "content", "") if message_obj else ""

            if content is None:
                content = ""

            # Extract usage metrics if returned by provider
            usage_obj = getattr(completion, "usage", None)
            if usage_obj:
                usage = {
                    "prompt_tokens": getattr(usage_obj, "prompt_tokens", 0) or 0,
                    "completion_tokens": getattr(usage_obj, "completion_tokens", 0) or 0,
                    "total_tokens": getattr(usage_obj, "total_tokens", 0) or 0,
                }
            else:
                # Approximate tokens based on characters
                prompt_chars = sum(len(m.get("content", "")) for m in messages)
                completion_chars = len(content)
                usage = {
                    "prompt_tokens": max(1, prompt_chars // 4),
                    "completion_tokens": max(1, completion_chars // 4),
                    "total_tokens": max(2, (prompt_chars + completion_chars) // 4),
                }

            return {
                "content": content,
                "model": formatted_model,
                "usage": usage,
                "latency_ms": round(elapsed_ms, 2),
            }

        except asyncio.TimeoutError as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            logger.warning("LLM request timed out", model=formatted_model, timeout=call_timeout)
            raise LLMTimeoutError(
                f"Model '{formatted_model}' inference timed out after {call_timeout}s.",
                model_id=formatted_model,
            ) from e

        except HfHubHTTPError as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            status_code = getattr(getattr(e, "response", None), "status_code", None)
            err_msg = str(e)

            if status_code in (401, 403):
                logger.error("Authentication failed for Hugging Face API", status=status_code, model=formatted_model)
                raise AuthenticationError(
                    f"Authentication failed (HTTP {status_code}) for model '{formatted_model}': {err_msg}",
                    model_id=formatted_model,
                ) from e
            elif status_code == 429:
                logger.warning("Rate limit exceeded on Hugging Face API", model=formatted_model)
                raise RateLimitError(
                    f"Rate limit exceeded (HTTP 429) for model '{formatted_model}': {err_msg}",
                    model_id=formatted_model,
                ) from e
            elif status_code and 500 <= status_code < 600:
                logger.warning("Upstream provider server error", status=status_code, model=formatted_model)
                raise ProviderUnavailableError(
                    f"Upstream provider unavailable (HTTP {status_code}) for model '{formatted_model}': {err_msg}",
                    model_id=formatted_model,
                ) from e
            else:
                logger.warning("Hugging Face model unavailable or returned error", status=status_code, model=formatted_model)
                raise ModelUnavailableError(
                    f"Model '{formatted_model}' error (HTTP {status_code}): {err_msg}",
                    model_id=formatted_model,
                ) from e

        except LLMError:
            raise

        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            logger.error("Unexpected error during LLM inference", model=formatted_model, error=str(e))
            raise ModelUnavailableError(
                f"Inference error calling model '{formatted_model}': {str(e)}",
                model_id=formatted_model,
            ) from e
