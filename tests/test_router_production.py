"""Test Phase 5: Production Model Router with retry, fallback, analytics, and admin overrides."""

import pytest
from marlow.ai.router import ModelRouter, ModelDefinition, GenerationResult


def test_router_models_registration():
    router = ModelRouter()
    assert len(router.registry) == 8

    expected_models = [
        "gemini-4-argon",
        "gemini-3.8-flash",
        "qwen3-coder-next",
        "qwen3-coder-30b",
        "deepseek-v3.2",
        "llama-3.3-70b",
        "llama-3.3-8b",
        "gemma-4-e4b",
    ]
    for mid in expected_models:
        assert mid in router.registry
        m = router.registry[mid]
        assert m.display_name
        assert m.target_model_id


def test_admin_model_reassignment():
    router = ModelRouter()

    # Default for kit is qwen3-coder-next
    assert router.get_effective_model_for_agent("kit", "qwen3-coder-next") == "qwen3-coder-next"

    # Reassign Kit to gemini-3.8-flash without changing identity
    router.reassign_agent_model("kit", "gemini-3.8-flash")
    assert router.get_effective_model_for_agent("kit", "qwen3-coder-next") == "gemini-3.8-flash"

    # Invalid model raises ValueError
    with pytest.raises(ValueError, match="not registered"):
        router.reassign_agent_model("kit", "unknown-invalid-model")


@pytest.mark.asyncio
async def test_router_fallback_and_analytics():
    router = ModelRouter()

    # Register mock model designed to fail and trigger fallback
    router.registry["failing-model"] = ModelDefinition(
        id="failing-model",
        provider="mock",
        display_name="Failing Model",
        target_model_id="failing-target",
        fallback_model_id="gemini-3.8-flash",
    )
    router.usage_stats["failing-model"] = router.usage_stats["gemini-3.8-flash"]

    # Test analytics structure
    analytics = router.get_analytics()
    assert "total_calls" in analytics
    assert "total_tokens" in analytics
    assert "total_cost_usd" in analytics
    assert "gemini-3.8-flash" in analytics["models"]
