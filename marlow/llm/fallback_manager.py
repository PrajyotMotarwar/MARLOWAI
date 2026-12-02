"""Automatic Three-Level Fallback Manager for MARLOW AI.

Executes requests following the priority chain:
1. Primary (Chinese AI Providers)
2. Backup 1 (Global AI Providers)
3. Backup 2 (Indian AI Provider - Sarvam AI)

Integrates circuit breaking, metrics recording, and automatic state transitions.
"""

import time
from typing import Any, Dict, List, Optional
import structlog

from marlow.llm.exceptions import (
    LLMError,
    AllModelsUnavailableError,
    ModelUnavailableError,
    ProviderUnavailableError,
    RateLimitError,
    AuthenticationError,
    LLMTimeoutError,
)
from marlow.llm.model_registry import (
    AgentModelRoute,
    ModelDefinition,
    ModelTier,
    get_model_definition,
)
from marlow.llm.hf_client import HFInferenceClient
from marlow.llm.provider_health import ProviderHealthTracker, global_health_tracker
from marlow.llm.model_metrics import ModelMetricsTracker, global_metrics_tracker

logger = structlog.get_logger("marlow.llm.fallback_manager")


class FallbackManager:
    """Orchestrates multi-level fallback execution for an agent's LLM calls."""

    def __init__(
        self,
        hf_client: Optional[HFInferenceClient] = None,
        health_tracker: Optional[ProviderHealthTracker] = None,
        metrics_tracker: Optional[ModelMetricsTracker] = None,
    ) -> None:
        self.hf_client = hf_client or HFInferenceClient()
        self.health_tracker = health_tracker or global_health_tracker
        self.metrics_tracker = metrics_tracker or global_metrics_tracker

    async def execute_with_fallback(
        self,
        route: AgentModelRoute,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        timeout: Optional[float] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Execute chat completion through Primary -> Backup 1 -> Backup 2 fallback loop.

        Args:
            route: Runtime routing configuration for the agent
            messages: List of chat messages [{"role": "user", "content": ...}]
            temperature: Sampling temperature
            max_tokens: Maximum tokens in completion
            timeout: Optional override for request timeout

        Returns:
            Dict containing response content, model used, latency, and tokens.

        Raises:
            AllModelsUnavailableError: If all 3 models fail.
        """
        # Define candidate tiers: (model_id, fallback_level, status_label)
        candidates = [
            (route.primary_model, 0, "primary_active"),
            (route.backup_1_model, 1, "backup_1_active"),
            (route.backup_2_model, 2, "backup_2_active"),
        ]

        attempted_models: List[str] = []
        last_error: Optional[Exception] = None

        for model_id, level, status_label in candidates:
            attempted_models.append(model_id)

            # Check circuit breaker
            if not self.health_tracker.is_available(model_id):
                logger.warning(
                    "Skipping model due to active circuit breaker cooldown",
                    agent=route.agent_id,
                    model=model_id,
                    level=level,
                )
                continue

            model_def: Optional[ModelDefinition] = get_model_definition(model_id)
            provider_origin = model_def.origin.value if model_def else "Hugging Face"
            provider_override = model_def.provider_override if model_def else None

            start_time = time.perf_counter()
            try:
                logger.info(
                    "Attempting model execution",
                    agent=route.agent_id,
                    model=model_id,
                    level=level,
                    tier_label=status_label,
                )

                response = await self.hf_client.chat_completion(
                    model=model_id,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=timeout,
                    provider_override=provider_override,
                    **kwargs,
                )

                elapsed_ms = response.get("latency_ms", (time.perf_counter() - start_time) * 1000.0)
                usage = response.get("usage", {})
                prompt_tokens = usage.get("prompt_tokens", 0)
                completion_tokens = usage.get("completion_tokens", 0)

                # Record success
                self.health_tracker.record_success(model_id)
                self.metrics_tracker.record_request(
                    agent_id=route.agent_id,
                    model_id=model_id,
                    provider=provider_origin,
                    fallback_level=level,
                    latency_ms=elapsed_ms,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    success=True,
                )

                # Update runtime route state
                route.active_model = model_id
                route.active_provider = provider_origin
                route.fallback_level = level
                route.model_status = status_label
                route.request_latency_ms = round(elapsed_ms, 2)
                route.tokens_spent += (prompt_tokens + completion_tokens)
                route.total_calls += 1
                route.consecutive_failures = 0
                route.last_failure = None

                logger.info(
                    "Model execution succeeded",
                    agent=route.agent_id,
                    model=model_id,
                    level=level,
                    latency_ms=elapsed_ms,
                )

                return response

            except Exception as e:
                elapsed_ms = (time.perf_counter() - start_time) * 1000.0
                last_error = e
                logger.warning(
                    f"{model_id} failed for {route.agent_id} (Level {level}): {e}",
                    agent=route.agent_id,
                    model=model_id,
                    error=str(e),
                )

                # Record failure
                self.health_tracker.record_failure(model_id, e)
                self.metrics_tracker.record_request(
                    agent_id=route.agent_id,
                    model_id=model_id,
                    provider=provider_origin,
                    fallback_level=level,
                    latency_ms=elapsed_ms,
                    prompt_tokens=0,
                    completion_tokens=0,
                    success=False,
                    error=e,
                )

                # Update route state with failure metadata
                route.last_failure = str(e)
                route.last_failure_time = time.time()
                route.consecutive_failures += 1

                # Continue to next fallback tier
                continue

        # If all 3 models failed
        route.fallback_level = -1
        route.model_status = "all_unavailable"
        logger.error(
            "All model levels exhausted for agent",
            agent=route.agent_id,
            tried_models=attempted_models,
        )
        raise AllModelsUnavailableError(
            agent_name=route.agent_id,
            tried_models=attempted_models,
        )
