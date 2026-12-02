"""Custom exception classes for MARLOW AI Multi-Provider LLM Routing."""


class LLMError(Exception):
    """Base exception for all LLM routing and inference failures."""

    def __init__(self, message: str, model_id: str = "", provider: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.model_id = model_id
        self.provider = provider


class ModelUnavailableError(LLMError):
    """Raised when a specific model cannot be loaded or is offline."""
    pass


class ProviderUnavailableError(LLMError):
    """Raised when the upstream provider (e.g., DeepInfra, Together, HF) experiences downtime or 5xx."""
    pass


class RateLimitError(LLMError):
    """Raised when provider returns HTTP 429 or quota exhaustion."""
    pass


class AuthenticationError(LLMError):
    """Raised on invalid, revoked, or missing API credentials (HTTP 401/403)."""
    pass


class LLMTimeoutError(LLMError):
    """Raised when an inference call exceeds the configured connection or read timeout."""
    pass


class InvalidModelResponseError(LLMError):
    """Raised when model returns empty text, malformed content, or violates schema."""
    pass


class AllModelsUnavailableError(LLMError):
    """Raised when Primary, Backup 1, and Backup 2 all fail for an agent."""

    def __init__(self, agent_name: str, tried_models: list[str] = None) -> None:
        models_str = ", ".join(tried_models or [])
        msg = f"All models failed for agent '{agent_name}'. Attempted: [{models_str}]."
        super().__init__(msg)
        self.agent_name = agent_name
        self.tried_models = tried_models or []
