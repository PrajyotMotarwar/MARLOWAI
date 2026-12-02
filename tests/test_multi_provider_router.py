"""Unit test suite for MARLOW AI Multi-Provider LLM Routing.

Covers all 12 required test scenarios:
1. Primary model success (no fallback)
2. Primary fails -> Backup 1 succeeds
3. Primary and Backup 1 fail -> Backup 2 succeeds
4. All three fail -> raises AllModelsUnavailableError
5. Circuit breaker trips after 3 consecutive failures
6. Circuit breaker recovers after cooldown
7. Correct model assignment for all 18 agents
8. Provider suffix routing (e.g. :deepinfra)
9. Rate limit handling (HTTP 429) triggers immediate fallback
10. Auth failure handling (HTTP 401) logs error and falls back
11. Timeout handling triggers fallback within configured timeout
12. Metrics tracking records correct latency and token counts

All Hugging Face API calls are mocked so tests run without network access or consuming quota.
"""

import time
import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch

from marlow.llm.exceptions import (
    AllModelsUnavailableError,
    RateLimitError,
    AuthenticationError,
    LLMTimeoutError,
    ModelUnavailableError,
    ProviderUnavailableError,
)
from marlow.llm.model_registry import (
    DEFAULT_AGENT_ROUTES,
    REGISTERED_MODELS,
    AgentModelRoute,
    get_agent_route_config,
    get_model_definition,
    ModelTier,
)
from marlow.llm.hf_client import HFInferenceClient
from marlow.llm.provider_health import ProviderHealthTracker
from marlow.llm.model_metrics import ModelMetricsTracker
from marlow.llm.fallback_manager import FallbackManager
from marlow.llm.model_router import CentralModelRouter


@pytest.fixture
def mock_hf_client():
    """Mocked HFInferenceClient returning controlled responses or exceptions."""
    client = MagicMock(spec=HFInferenceClient)
    client.format_model_id = HFInferenceClient().format_model_id
    return client


@pytest.fixture
def fresh_health_tracker():
    """Isolated health tracker with short cooldown for rapid test verification."""
    return ProviderHealthTracker(failure_threshold=3, cooldown_seconds=0.1)


@pytest.fixture
def fresh_metrics_tracker():
    """Isolated metrics tracker."""
    return ModelMetricsTracker()


@pytest.fixture
def test_route():
    """Test routing config using Marlow's assigned tiers."""
    return AgentModelRoute(
        agent_id="marlow",
        agent_name="Marlow",
        primary_model="moonshotai/Kimi-K3.1-Pro",
        backup_1_model="google/gemma-3-27b-it",
        backup_2_model="sarvamai/sarvam-30b",
        active_model="moonshotai/Kimi-K3.1-Pro",
        active_provider="Chinese AI Providers",
        fallback_level=0,
        model_status="primary_active",
    )


# ==============================================================================
# Scenario 1: Primary Model Success (No Fallback)
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_1_primary_model_success(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify that when Primary succeeds, no fallback is triggered and status is primary_active."""
    mock_hf_client.chat_completion = AsyncMock(return_value={
        "content": "Architecture plan approved.",
        "model": "moonshotai/Kimi-K3.1-Pro",
        "usage": {"prompt_tokens": 15, "completion_tokens": 25, "total_tokens": 40},
        "latency_ms": 120.5,
    })

    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)
    response = await manager.execute_with_fallback(
        route=test_route,
        messages=[{"role": "user", "content": "Review plan"}],
    )

    assert response["content"] == "Architecture plan approved."
    assert test_route.fallback_level == 0
    assert test_route.model_status == "primary_active"
    assert test_route.active_model == "moonshotai/Kimi-K3.1-Pro"
    assert mock_hf_client.chat_completion.call_count == 1
    call_args = mock_hf_client.chat_completion.call_args[1]
    assert call_args["model"] == "moonshotai/Kimi-K3.1-Pro"


# ==============================================================================
# Scenario 2: Primary Fails -> Backup 1 Succeeds
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_2_primary_fails_backup_1_succeeds(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify that when Primary fails, router automatically falls back to Backup 1."""
    async def mock_call(model, **kwargs):
        if "moonshotai/Kimi-K3.1-Pro" in model:
            raise ProviderUnavailableError("Primary upstream timeout", model_id=model)
        return {
            "content": "Backup 1 generated response.",
            "model": "google/gemma-3-27b-it",
            "usage": {"prompt_tokens": 20, "completion_tokens": 30, "total_tokens": 50},
            "latency_ms": 180.0,
        }

    mock_hf_client.chat_completion = AsyncMock(side_effect=mock_call)
    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)

    response = await manager.execute_with_fallback(
        route=test_route,
        messages=[{"role": "user", "content": "Execute code"}],
    )

    assert response["content"] == "Backup 1 generated response."
    assert test_route.fallback_level == 1
    assert test_route.model_status == "backup_1_active"
    assert test_route.active_model == "google/gemma-3-27b-it"
    assert mock_hf_client.chat_completion.call_count == 2


# ==============================================================================
# Scenario 3: Primary & Backup 1 Fail -> Backup 2 Succeeds
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_3_primary_and_backup_1_fail_backup_2_succeeds(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify cascading through Primary and Backup 1 into Sarvam AI Backup 2."""
    async def mock_call(model, **kwargs):
        if "moonshotai/Kimi-K3.1-Pro" in model:
            raise ModelUnavailableError("Primary 503", model_id=model)
        if "google/gemma-3-27b-it" in model:
            raise ModelUnavailableError("Backup 1 503", model_id=model)
        return {
            "content": "Sarvam AI Indian backup response.",
            "model": "sarvamai/sarvam-30b",
            "usage": {"prompt_tokens": 10, "completion_tokens": 15, "total_tokens": 25},
            "latency_ms": 95.0,
        }

    mock_hf_client.chat_completion = AsyncMock(side_effect=mock_call)
    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)

    response = await manager.execute_with_fallback(
        route=test_route,
        messages=[{"role": "user", "content": "Hello world"}],
    )

    assert response["content"] == "Sarvam AI Indian backup response."
    assert test_route.fallback_level == 2
    assert test_route.model_status == "backup_2_active"
    assert test_route.active_model == "sarvamai/sarvam-30b"
    assert mock_hf_client.chat_completion.call_count == 3


# ==============================================================================
# Scenario 4: All Three Fail -> Raises AllModelsUnavailableError
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_4_all_three_fail_raises_all_unavailable(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify exception raised and route state set to all_unavailable if all 3 tiers fail."""
    mock_hf_client.chat_completion = AsyncMock(side_effect=ModelUnavailableError("Endpoint down"))
    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)

    with pytest.raises(AllModelsUnavailableError) as exc_info:
        await manager.execute_with_fallback(
            route=test_route,
            messages=[{"role": "user", "content": "Run critical task"}],
        )

    assert "All models failed for agent 'marlow'" in str(exc_info.value)
    assert test_route.fallback_level == -1
    assert test_route.model_status == "all_unavailable"
    assert mock_hf_client.chat_completion.call_count == 3


# ==============================================================================
# Scenario 5: Circuit Breaker Trips After 3 Consecutive Failures
# ==============================================================================
def test_scenario_5_circuit_breaker_trips():
    """Verify circuit breaker trips and marks model unavailable after 3 consecutive failures."""
    tracker = ProviderHealthTracker(failure_threshold=3, cooldown_seconds=60.0)
    model = "deepseek-ai/DeepSeek-V3.2"

    assert tracker.is_available(model) is True

    # 1st failure
    tracker.record_failure(model, RuntimeError("Failure 1"))
    assert tracker.is_available(model) is True
    assert tracker.get_state(model).consecutive_failures == 1

    # 2nd failure
    tracker.record_failure(model, RuntimeError("Failure 2"))
    assert tracker.is_available(model) is True
    assert tracker.get_state(model).consecutive_failures == 2

    # 3rd failure -> Trips circuit breaker!
    tracker.record_failure(model, RuntimeError("Failure 3"))
    state = tracker.get_state(model)
    assert state.circuit_tripped is True
    assert state.is_healthy is False
    assert tracker.is_available(model) is False


# ==============================================================================
# Scenario 6: Circuit Breaker Recovers After Cooldown
# ==============================================================================
def test_scenario_6_circuit_breaker_recovers_after_cooldown():
    """Verify that once cooldown elapses, the circuit breaker allows a probe request."""
    short_cooldown = 0.05  # 50 milliseconds
    tracker = ProviderHealthTracker(failure_threshold=3, cooldown_seconds=short_cooldown)
    model = "Qwen/Qwen3.5-397B-A17B"

    # Trip the breaker
    for i in range(3):
        tracker.record_failure(model, RuntimeError(f"Fail {i}"))

    assert tracker.is_available(model) is False

    # Sleep past cooldown
    time.sleep(0.06)

    # Cooldown has passed: probe is now allowed
    assert tracker.is_available(model) is True

    # Probe succeeds: resets breaker
    tracker.record_success(model)
    state = tracker.get_state(model)
    assert state.circuit_tripped is False
    assert state.consecutive_failures == 0
    assert state.is_healthy is True


# ==============================================================================
# Scenario 7: Correct Model Assignment for All 18 Agents
# ==============================================================================
def test_scenario_7_all_18_agents_exact_assignments():
    """Verify all 18 agents match the exact Primary, Backup 1, and Backup 2 specification."""
    expected_mappings = {
        "marlow": ("moonshotai/Kimi-K3.1-Pro", "google/gemma-3-27b-it", "sarvamai/sarvam-30b"),
        "tove": ("MiniMaxAI/MiniMax-M2.7", "ibm-granite/granite-4.2-30b", "sarvamai/sarvam-30b"),
        "juniper": ("deepseek-ai/DeepSeek-V3.2", "google/gemma-3-27b-it", "sarvamai/sarvam-105b"),
        "alder": ("Qwen/Qwen3.5-397B-A17B", "meta-llama/Llama-4-Scout-17B-16E-Instruct", "sarvamai/sarvam-105b"),
        "kit": ("Qwen/Qwen3-Coder-Next", "mistralai/Devstral-Small-2-24B-Instruct-2512", "sarvamai/sarvam-30b"),
        "wren": ("moonshotai/Kimi-K2.7-Code", "mistralai/Devstral-Small-2-24B-Instruct-2512", "sarvamai/sarvam-30b"),
        "birch": ("deepseek-ai/DeepSeek-Coder-V2-Instruct", "ibm-granite/granite-4.2-30b", "sarvamai/sarvam-30b"),
        "fern": ("moonshotai/Kimi-K3.1-Pro", "google/gemma-3-12b-it", "sarvamai/sarvam-30b"),
        "finch": ("ByteDance-Seed/Seed-Coder-8B-Instruct", "mistralai/Devstral-Small-2-24B-Instruct-2512", "sarvamai/sarvam-30b"),
        "rowan": ("deepseek-ai/DeepSeek-V3.2", "ibm-granite/granite-4.2-30b", "sarvamai/sarvam-30b"),
        "clover": ("moonshotai/Kimi-K2.7-Code", "mistralai/Devstral-Small-2-24B-Instruct-2512", "sarvamai/sarvam-30b"),
        "sable": ("zai-org/GLM-5.3", "meta-llama/Llama-4-Scout-17B-16E-Instruct", "sarvamai/sarvam-105b"),
        "moss": ("MiniMaxAI/MiniMax-M2.7", "ibm-granite/granite-4.2-8b", "sarvamai/sarvam-30b"),
        "reed": ("Qwen/Qwen3-Coder-Next", "mistralai/Devstral-Small-2-24B-Instruct-2512", "sarvamai/sarvam-30b"),
        "bramble": ("deepseek-ai/DeepSeek-V3.2", "google/gemma-3-27b-it", "sarvamai/sarvam-105b"),
        "maple": ("Qwen/Qwen3-Coder-Next", "ibm-granite/granite-4.2-30b", "sarvamai/sarvam-30b"),
        "ash": ("zai-org/GLM-5.3-Flash", "ibm-granite/granite-4.2-8b", "sarvamai/sarvam-30b"),
        "piper": ("moonshotai/Kimi-K3.1-Pro", "google/gemma-3-12b-it", "sarvamai/sarvam-30b"),
    }

    assert len(DEFAULT_AGENT_ROUTES) == 18
    for agent_id, (prim, b1, b2) in expected_mappings.items():
        route = get_agent_route_config(agent_id)
        assert route is not None, f"Agent '{agent_id}' missing in DEFAULT_AGENT_ROUTES"
        assert route["primary"] == prim, f"{agent_id} primary mismatch"
        assert route["backup_1"] == b1, f"{agent_id} backup_1 mismatch"
        assert route["backup_2"] == b2, f"{agent_id} backup_2 mismatch"


# ==============================================================================
# Scenario 8: Provider Suffix Routing (e.g. :deepinfra, :together)
# ==============================================================================
def test_scenario_8_provider_suffix_formatting():
    """Verify client properly formats provider suffixes and respects overrides."""
    client = HFInferenceClient()

    # Base repo without suffix
    assert client.format_model_id("deepseek-ai/DeepSeek-V3.2") == "deepseek-ai/DeepSeek-V3.2"

    # Explicit provider override
    formatted = client.format_model_id("deepseek-ai/DeepSeek-V3.2", provider_override="deepinfra")
    assert formatted == "deepseek-ai/DeepSeek-V3.2:deepinfra"

    # Preserves existing suffix
    already_suffixed = client.format_model_id("deepseek-ai/DeepSeek-V3.2:together", provider_override="deepinfra")
    assert already_suffixed == "deepseek-ai/DeepSeek-V3.2:together"


# ==============================================================================
# Scenario 9: Rate Limit Handling (HTTP 429) Triggers Fallback
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_9_rate_limit_triggers_immediate_fallback(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify HTTP 429 rate limit triggers immediate fallback to Backup 1."""
    async def mock_call(model, **kwargs):
        if "moonshotai/Kimi-K3.1-Pro" in model:
            raise RateLimitError("Rate limit exceeded (HTTP 429)", model_id=model)
        return {
            "content": "Backup 1 handled rate limit.",
            "model": "google/gemma-3-27b-it",
            "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
            "latency_ms": 110.0,
        }

    mock_hf_client.chat_completion = AsyncMock(side_effect=mock_call)
    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)

    res = await manager.execute_with_fallback(test_route, [{"role": "user", "content": "Heavy load query"}])
    assert res["content"] == "Backup 1 handled rate limit."
    assert test_route.fallback_level == 1
    assert test_route.active_model == "google/gemma-3-27b-it"


# ==============================================================================
# Scenario 10: Auth Failure Handling (HTTP 401) Logs & Falls Back
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_10_auth_failure_logs_and_falls_back(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify HTTP 401 AuthenticationError triggers fallback without crashing."""
    async def mock_call(model, **kwargs):
        if "moonshotai/Kimi-K3.1-Pro" in model:
            raise AuthenticationError("Authentication failed (HTTP 401)", model_id=model)
        return {
            "content": "Backup 1 handled auth failure gracefully.",
            "model": "google/gemma-3-27b-it",
            "usage": {"prompt_tokens": 8, "completion_tokens": 12, "total_tokens": 20},
            "latency_ms": 90.0,
        }

    mock_hf_client.chat_completion = AsyncMock(side_effect=mock_call)
    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)

    res = await manager.execute_with_fallback(test_route, [{"role": "user", "content": "Auth test"}])
    assert res["content"] == "Backup 1 handled auth failure gracefully."
    assert test_route.fallback_level == 1


# ==============================================================================
# Scenario 11: Timeout Handling Triggers Fallback
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_11_timeout_triggers_fallback(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify timeout triggers fallback within configured timeout limit."""
    async def mock_call(model, **kwargs):
        if "moonshotai/Kimi-K3.1-Pro" in model:
            raise LLMTimeoutError("Inference timed out after 60s", model_id=model)
        return {
            "content": "Backup 1 responded promptly.",
            "model": "google/gemma-3-27b-it",
            "usage": {"prompt_tokens": 5, "completion_tokens": 10, "total_tokens": 15},
            "latency_ms": 50.0,
        }

    mock_hf_client.chat_completion = AsyncMock(side_effect=mock_call)
    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)

    res = await manager.execute_with_fallback(test_route, [{"role": "user", "content": "Quick question"}])
    assert res["content"] == "Backup 1 responded promptly."
    assert test_route.fallback_level == 1


# ==============================================================================
# Scenario 12: Metrics Tracking Records Latency & Token Counts
# ==============================================================================
@pytest.mark.asyncio
async def test_scenario_12_metrics_tracking(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker, test_route):
    """Verify metrics tracker records accurate token counts, latency, and call history."""
    mock_hf_client.chat_completion = AsyncMock(return_value={
        "content": "Metrics test output.",
        "model": "moonshotai/Kimi-K3.1-Pro",
        "usage": {"prompt_tokens": 100, "completion_tokens": 200, "total_tokens": 300},
        "latency_ms": 250.0,
    })

    manager = FallbackManager(mock_hf_client, fresh_health_tracker, fresh_metrics_tracker)
    await manager.execute_with_fallback(test_route, [{"role": "user", "content": "Count tokens"}])

    summary = fresh_metrics_tracker.get_agent_summary("marlow")
    assert summary.total_calls == 1
    assert summary.successful_calls == 1
    assert summary.total_prompt_tokens == 100
    assert summary.total_completion_tokens == 200
    assert summary.total_tokens == 300
    assert summary.avg_latency_ms == 250.0
    assert len(summary.recent_requests) == 1
    assert summary.recent_requests[0].fallback_level == 0
    assert summary.recent_requests[0].model_id == "moonshotai/Kimi-K3.1-Pro"
