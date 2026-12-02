"""Circuit breaker and provider health tracker for MARLOW AI models.

Tracks consecutive failures, error types, timestamps, and cooldown states
to prevent cascading failures and automatically recover models when they return to health.
"""

import time
from typing import Dict, Optional, Any
from pydantic import BaseModel, Field
import structlog

logger = structlog.get_logger("marlow.llm.provider_health")


class ModelHealthState(BaseModel):
    """Health metrics and circuit breaker state for a specific model."""
    model_id: str
    is_healthy: bool = True
    consecutive_failures: int = 0
    total_failures: int = 0
    total_successes: int = 0
    last_failure_time: Optional[float] = None
    last_success_time: Optional[float] = None
    last_error: Optional[str] = None
    circuit_tripped: bool = False
    cooldown_until: Optional[float] = None
    cooldown_seconds: float = 60.0
    failure_threshold: int = 3


class ProviderHealthTracker:
    """Manages circuit breakers and health tracking across all registered LLM models."""

    def __init__(
        self,
        failure_threshold: int = 3,
        cooldown_seconds: float = 60.0,
    ) -> None:
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self._states: Dict[str, ModelHealthState] = {}

    def _normalize_id(self, model_id: str) -> str:
        """Strip provider suffix for base model tracking if appropriate, or track specifically."""
        return model_id.strip()

    def get_state(self, model_id: str) -> ModelHealthState:
        """Retrieve or create health state for a model."""
        norm_id = self._normalize_id(model_id)
        if norm_id not in self._states:
            self._states[norm_id] = ModelHealthState(
                model_id=norm_id,
                cooldown_seconds=self.cooldown_seconds,
                failure_threshold=self.failure_threshold,
            )
        return self._states[norm_id]

    def is_available(self, model_id: str) -> bool:
        """Check if model is currently available (healthy or cooldown has elapsed)."""
        state = self.get_state(model_id)
        if not state.circuit_tripped:
            return True

        # If cooldown timer has expired, allow a probe attempt (half-open)
        now = time.time()
        if state.cooldown_until and now >= state.cooldown_until:
            logger.info("Circuit breaker cooldown elapsed, allowing probe request", model=model_id)
            return True

        return False

    def record_success(self, model_id: str) -> None:
        """Record successful inference and reset circuit breaker."""
        state = self.get_state(model_id)
        state.is_healthy = True
        state.consecutive_failures = 0
        state.total_successes += 1
        state.last_success_time = time.time()
        state.circuit_tripped = False
        state.cooldown_until = None
        state.last_error = None
        logger.debug("Model health restored/maintained", model=model_id)

    def record_failure(self, model_id: str, error: Exception) -> None:
        """Record inference failure and trip circuit breaker if threshold reached."""
        state = self.get_state(model_id)
        now = time.time()
        state.consecutive_failures += 1
        state.total_failures += 1
        state.last_failure_time = now
        state.last_error = str(error)

        if state.consecutive_failures >= state.failure_threshold:
            state.circuit_tripped = True
            state.is_healthy = False
            state.cooldown_until = now + state.cooldown_seconds
            logger.warning(
                "Circuit breaker tripped for model",
                model=model_id,
                consecutive_failures=state.consecutive_failures,
                cooldown_seconds=state.cooldown_seconds,
                error=str(error),
            )

    def force_reset(self, model_id: Optional[str] = None) -> None:
        """Reset circuit breaker for a specific model or all models."""
        if model_id:
            state = self.get_state(model_id)
            state.circuit_tripped = False
            state.consecutive_failures = 0
            state.is_healthy = True
            state.cooldown_until = None
            state.last_error = None
            logger.info("Circuit breaker forcibly reset", model=model_id)
        else:
            self._states.clear()
            logger.info("All model circuit breakers reset")

    def get_all_health(self) -> Dict[str, Dict[str, Any]]:
        """Return snapshot of all model health states."""
        now = time.time()
        result = {}
        for mid, state in self._states.items():
            result[mid] = {
                "model_id": mid,
                "is_healthy": state.is_healthy,
                "circuit_tripped": state.circuit_tripped,
                "consecutive_failures": state.consecutive_failures,
                "total_successes": state.total_successes,
                "total_failures": state.total_failures,
                "cooldown_remaining_s": max(0.0, (state.cooldown_until - now)) if state.cooldown_until else 0.0,
                "last_error": state.last_error,
            }
        return result


# Global singleton instance
global_health_tracker = ProviderHealthTracker()
