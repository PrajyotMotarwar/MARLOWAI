"""MARLOW AI Multi-Provider LLM Routing Package.

Features:
- Three-level automatic fallback (Chinese AI Providers -> Global AI Providers -> Sarvam AI)
- Complete 18-agent mapping
- Circuit breaker resilience with cooldown recovery
- Comprehensive telemetry, metrics, and latency tracking
"""

from marlow.llm.exceptions import (
    LLMError,
    ModelUnavailableError,
    ProviderUnavailableError,
    RateLimitError,
    AuthenticationError,
    LLMTimeoutError,
    InvalidModelResponseError,
    AllModelsUnavailableError,
)
from marlow.llm.model_registry import (
    ModelTier,
    ProviderOrigin,
    ModelDefinition,
    AgentModelRoute,
    REGISTERED_MODELS,
    DEFAULT_AGENT_ROUTES,
    get_model_definition,
    get_agent_route_config,
    list_models_by_tier,
    list_all_models,
)
from marlow.llm.hf_client import HFInferenceClient
from marlow.llm.provider_health import (
    ModelHealthState,
    ProviderHealthTracker,
    global_health_tracker,
)
from marlow.llm.model_metrics import (
    RequestMetric,
    AgentMetricsSummary,
    ModelMetricsTracker,
    global_metrics_tracker,
)
from marlow.llm.fallback_manager import FallbackManager
from marlow.llm.model_router import (
    CentralModelRouter,
    central_model_router,
)

__all__ = [
    # Exceptions
    "LLMError",
    "ModelUnavailableError",
    "ProviderUnavailableError",
    "RateLimitError",
    "AuthenticationError",
    "LLMTimeoutError",
    "InvalidModelResponseError",
    "AllModelsUnavailableError",
    # Registry
    "ModelTier",
    "ProviderOrigin",
    "ModelDefinition",
    "AgentModelRoute",
    "REGISTERED_MODELS",
    "DEFAULT_AGENT_ROUTES",
    "get_model_definition",
    "get_agent_route_config",
    "list_models_by_tier",
    "list_all_models",
    # Clients & Managers
    "HFInferenceClient",
    "ModelHealthState",
    "ProviderHealthTracker",
    "global_health_tracker",
    "RequestMetric",
    "AgentMetricsSummary",
    "ModelMetricsTracker",
    "global_metrics_tracker",
    "FallbackManager",
    "CentralModelRouter",
    "central_model_router",
]
