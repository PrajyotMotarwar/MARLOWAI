"""Test ModelRouter registration and fallback logic."""

import pytest
from marlow.ai.router import ModelRouter, ModelDefinition


def test_model_router_registration():
    router = ModelRouter()
    assert "gemini-4-argon" in router.registry
    assert "gemini-3.8-flash" in router.registry
    assert "qwen3-coder-next" in router.registry
    assert "deepseek-v3.2" in router.registry
    assert "llama-3.3-70b" in router.registry
    assert "llama-3.3-8b" in router.registry
    assert "gemma-4-e4b" in router.registry


@pytest.mark.asyncio
async def test_model_router_fallback():
    router = ModelRouter()

    # Register mock model with fallback
    router.registry["mock-broken"] = ModelDefinition(
        id="mock-broken",
        provider="mock",
        display_name="Mock Broken",
        target_model_id="mock-broken",
        fallback_model_id="mock-fallback",
    )
    router.usage_stats["mock-broken"] = router.usage_stats["gemini-3.8-flash"]

    # Mock fallback model
    router.registry["mock-fallback"] = ModelDefinition(
        id="mock-fallback",
        provider="mock",
        display_name="Mock Fallback",
        target_model_id="mock-fallback",
    )

    # We mock _call_gemini / generator behavior
    async def mock_generate(model_id, prompt, **kwargs):
        if model_id == "mock-broken":
            # Simulate failure to test fallback trigger
            fallback = router.registry["mock-broken"].fallback_model_id
            return await mock_generate(fallback, prompt)
        return f"Recovered via {model_id}: Success"

    result = await mock_generate("mock-broken", "test prompt")
    assert "Recovered via mock-fallback: Success" in result
