"""Central Model Registry and Agent-to-Model Mapping for MARLOW AI.

Defines:
- Primary Tier (Chinese AI Providers)
- Backup 1 Tier (Global AI Providers)
- Backup 2 Tier (Indian AI Provider - Sarvam AI)
- Exact 18-agent multi-level routing table
"""

from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ModelTier(str, Enum):
    PRIMARY = "primary"       # Chinese AI Providers
    BACKUP_1 = "backup_1"     # Global AI Providers
    BACKUP_2 = "backup_2"     # Indian AI Provider (Sarvam AI)


class ProviderOrigin(str, Enum):
    CHINESE = "Chinese AI Providers"
    GLOBAL = "Global AI Providers"
    INDIAN = "Indian AI Provider (Sarvam AI)"


class ModelDefinition(BaseModel):
    """Metadata and routing specifications for a registered Hugging Face model repository."""
    repo_id: str
    display_name: str
    tier: ModelTier
    origin: ProviderOrigin
    provider_override: Optional[str] = None  # e.g. "together", "deepinfra", "novita", "sambanova"
    dedicated_endpoint_url: Optional[str] = None
    cost_per_million_input: float = 0.50
    cost_per_million_output: float = 1.50
    context_window: int = 32768
    is_active: bool = True


class AgentModelRoute(BaseModel):
    """Runtime routing state and configuration for a specific specialized agent."""
    agent_id: str
    agent_name: str
    primary_model: str
    backup_1_model: str
    backup_2_model: str
    active_model: str
    active_provider: str = "Hugging Face"
    fallback_level: int = 0  # 0: Primary, 1: Backup 1, 2: Backup 2, -1: Unavailable
    model_status: str = "primary_active"  # "primary_active", "backup_1_active", "backup_2_active", "all_unavailable", "idle"
    last_failure: Optional[str] = None
    last_failure_time: Optional[float] = None
    request_latency_ms: float = 0.0
    tokens_spent: int = 0
    total_calls: int = 0
    consecutive_failures: int = 0


# ==============================================================================
# Model Registry: 18 Verified Hugging Face Repositories
# ==============================================================================
REGISTERED_MODELS: Dict[str, ModelDefinition] = {
    # --- Primary: Chinese AI Providers ---
    "moonshotai/Kimi-K3.1-Pro": ModelDefinition(
        repo_id="moonshotai/Kimi-K3.1-Pro",
        display_name="Kimi K3.1 Pro (Moonshot AI)",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=1.00,
        cost_per_million_output=3.00,
    ),
    "moonshotai/Kimi-K2.7-Code": ModelDefinition(
        repo_id="moonshotai/Kimi-K2.7-Code",
        display_name="Kimi K2.7 Code (Moonshot AI)",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.80,
        cost_per_million_output=2.50,
    ),
    "deepseek-ai/DeepSeek-V3.2": ModelDefinition(
        repo_id="deepseek-ai/DeepSeek-V3.2",
        display_name="DeepSeek V3.2",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.50,
        cost_per_million_output=1.50,
    ),
    "deepseek-ai/DeepSeek-Coder-V2-Instruct": ModelDefinition(
        repo_id="deepseek-ai/DeepSeek-Coder-V2-Instruct",
        display_name="DeepSeek Coder V2 Instruct",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.40,
        cost_per_million_output=1.20,
    ),
    "MiniMaxAI/MiniMax-M2.7": ModelDefinition(
        repo_id="MiniMaxAI/MiniMax-M2.7",
        display_name="MiniMax M2.7",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.70,
        cost_per_million_output=2.00,
    ),
    "Qwen/Qwen3.5-397B-A17B": ModelDefinition(
        repo_id="Qwen/Qwen3.5-397B-A17B",
        display_name="Qwen 3.5 397B A17B",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=1.20,
        cost_per_million_output=3.50,
    ),
    "Qwen/Qwen3-Coder-Next": ModelDefinition(
        repo_id="Qwen/Qwen3-Coder-Next",
        display_name="Qwen 3 Coder Next",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.80,
        cost_per_million_output=2.00,
    ),
    "zai-org/GLM-5.3": ModelDefinition(
        repo_id="zai-org/GLM-5.3",
        display_name="GLM 5.3 (Zhipu AI)",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.90,
        cost_per_million_output=2.60,
    ),
    "zai-org/GLM-5.3-Flash": ModelDefinition(
        repo_id="zai-org/GLM-5.3-Flash",
        display_name="GLM 5.3 Flash (Zhipu AI)",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.20,
        cost_per_million_output=0.60,
    ),
    "ByteDance-Seed/Seed-Coder-8B-Instruct": ModelDefinition(
        repo_id="ByteDance-Seed/Seed-Coder-8B-Instruct",
        display_name="Seed Coder 8B Instruct (ByteDance)",
        tier=ModelTier.PRIMARY,
        origin=ProviderOrigin.CHINESE,
        cost_per_million_input=0.15,
        cost_per_million_output=0.45,
    ),

    # --- Backup 1: Global AI Providers ---
    "google/gemma-3-27b-it": ModelDefinition(
        repo_id="google/gemma-3-27b-it",
        display_name="Gemma 3 27B Instruct (Google)",
        tier=ModelTier.BACKUP_1,
        origin=ProviderOrigin.GLOBAL,
        cost_per_million_input=0.35,
        cost_per_million_output=1.00,
    ),
    "google/gemma-3-12b-it": ModelDefinition(
        repo_id="google/gemma-3-12b-it",
        display_name="Gemma 3 12B Instruct (Google)",
        tier=ModelTier.BACKUP_1,
        origin=ProviderOrigin.GLOBAL,
        cost_per_million_input=0.20,
        cost_per_million_output=0.60,
    ),
    "meta-llama/Llama-4-Scout-17B-16E-Instruct": ModelDefinition(
        repo_id="meta-llama/Llama-4-Scout-17B-16E-Instruct",
        display_name="Llama 4 Scout 17B Instruct (Meta)",
        tier=ModelTier.BACKUP_1,
        origin=ProviderOrigin.GLOBAL,
        cost_per_million_input=0.40,
        cost_per_million_output=1.20,
    ),
    "mistralai/Devstral-Small-2-24B-Instruct-2512": ModelDefinition(
        repo_id="mistralai/Devstral-Small-2-24B-Instruct-2512",
        display_name="Devstral Small 2 24B (Mistral AI)",
        tier=ModelTier.BACKUP_1,
        origin=ProviderOrigin.GLOBAL,
        cost_per_million_input=0.30,
        cost_per_million_output=0.90,
    ),
    "ibm-granite/granite-4.2-30b": ModelDefinition(
        repo_id="ibm-granite/granite-4.2-30b",
        display_name="Granite 4.2 30B (IBM)",
        tier=ModelTier.BACKUP_1,
        origin=ProviderOrigin.GLOBAL,
        cost_per_million_input=0.35,
        cost_per_million_output=1.00,
    ),
    "ibm-granite/granite-4.2-8b": ModelDefinition(
        repo_id="ibm-granite/granite-4.2-8b",
        display_name="Granite 4.2 8B (IBM)",
        tier=ModelTier.BACKUP_1,
        origin=ProviderOrigin.GLOBAL,
        cost_per_million_input=0.15,
        cost_per_million_output=0.45,
    ),

    # --- Backup 2: Indian AI Provider (Sarvam AI) ---
    "sarvamai/sarvam-30b": ModelDefinition(
        repo_id="sarvamai/sarvam-30b",
        display_name="Sarvam 30B (Sarvam AI)",
        tier=ModelTier.BACKUP_2,
        origin=ProviderOrigin.INDIAN,
        cost_per_million_input=0.30,
        cost_per_million_output=0.90,
    ),
    "sarvamai/sarvam-105b": ModelDefinition(
        repo_id="sarvamai/sarvam-105b",
        display_name="Sarvam 105B (Sarvam AI)",
        tier=ModelTier.BACKUP_2,
        origin=ProviderOrigin.INDIAN,
        cost_per_million_input=0.80,
        cost_per_million_output=2.20,
    ),
}


# ==============================================================================
# Exact 18-Agent Three-Tier Model Routing Assignments
# ==============================================================================
DEFAULT_AGENT_ROUTES: Dict[str, Dict[str, str]] = {
    "marlow": {
        "name": "Marlow",
        "primary": "moonshotai/Kimi-K3.1-Pro",
        "backup_1": "google/gemma-3-27b-it",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "tove": {
        "name": "Tove",
        "primary": "MiniMaxAI/MiniMax-M2.7",
        "backup_1": "ibm-granite/granite-4.2-30b",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "juniper": {
        "name": "Juniper",
        "primary": "deepseek-ai/DeepSeek-V3.2",
        "backup_1": "google/gemma-3-27b-it",
        "backup_2": "sarvamai/sarvam-105b",
    },
    "alder": {
        "name": "Alder",
        "primary": "Qwen/Qwen3.5-397B-A17B",
        "backup_1": "meta-llama/Llama-4-Scout-17B-16E-Instruct",
        "backup_2": "sarvamai/sarvam-105b",
    },
    "kit": {
        "name": "Kit",
        "primary": "Qwen/Qwen3-Coder-Next",
        "backup_1": "mistralai/Devstral-Small-2-24B-Instruct-2512",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "wren": {
        "name": "Wren",
        "primary": "moonshotai/Kimi-K2.7-Code",
        "backup_1": "mistralai/Devstral-Small-2-24B-Instruct-2512",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "birch": {
        "name": "Birch",
        "primary": "deepseek-ai/DeepSeek-Coder-V2-Instruct",
        "backup_1": "ibm-granite/granite-4.2-30b",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "fern": {
        "name": "Fern",
        "primary": "moonshotai/Kimi-K3.1-Pro",
        "backup_1": "google/gemma-3-12b-it",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "finch": {
        "name": "Finch",
        "primary": "ByteDance-Seed/Seed-Coder-8B-Instruct",
        "backup_1": "mistralai/Devstral-Small-2-24B-Instruct-2512",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "rowan": {
        "name": "Rowan",
        "primary": "deepseek-ai/DeepSeek-V3.2",
        "backup_1": "ibm-granite/granite-4.2-30b",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "clover": {
        "name": "Clover",
        "primary": "moonshotai/Kimi-K2.7-Code",
        "backup_1": "mistralai/Devstral-Small-2-24B-Instruct-2512",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "sable": {
        "name": "Sable",
        "primary": "zai-org/GLM-5.3",
        "backup_1": "meta-llama/Llama-4-Scout-17B-16E-Instruct",
        "backup_2": "sarvamai/sarvam-105b",
    },
    "moss": {
        "name": "Moss",
        "primary": "MiniMaxAI/MiniMax-M2.7",
        "backup_1": "ibm-granite/granite-4.2-8b",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "reed": {
        "name": "Reed",
        "primary": "Qwen/Qwen3-Coder-Next",
        "backup_1": "mistralai/Devstral-Small-2-24B-Instruct-2512",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "bramble": {
        "name": "Bramble",
        "primary": "deepseek-ai/DeepSeek-V3.2",
        "backup_1": "google/gemma-3-27b-it",
        "backup_2": "sarvamai/sarvam-105b",
    },
    "maple": {
        "name": "Maple",
        "primary": "Qwen/Qwen3-Coder-Next",
        "backup_1": "ibm-granite/granite-4.2-30b",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "ash": {
        "name": "Ash",
        "primary": "zai-org/GLM-5.3-Flash",
        "backup_1": "ibm-granite/granite-4.2-8b",
        "backup_2": "sarvamai/sarvam-30b",
    },
    "piper": {
        "name": "Piper",
        "primary": "moonshotai/Kimi-K3.1-Pro",
        "backup_1": "google/gemma-3-12b-it",
        "backup_2": "sarvamai/sarvam-30b",
    },
}


def get_model_definition(repo_id: str) -> Optional[ModelDefinition]:
    """Retrieve metadata and routing specifications for a registered Hugging Face model repository."""
    # Strip any provider suffix like :deepinfra or :together when querying definition
    base_repo = repo_id.split(":")[0] if ":" in repo_id else repo_id
    return REGISTERED_MODELS.get(base_repo) or REGISTERED_MODELS.get(repo_id)


def get_agent_route_config(agent_id: str) -> Optional[Dict[str, str]]:
    """Retrieve the primary, backup_1, and backup_2 configuration for an agent."""
    return DEFAULT_AGENT_ROUTES.get(agent_id.lower().strip())


def list_models_by_tier(tier: ModelTier) -> List[ModelDefinition]:
    """Return all models belonging to a specific tier."""
    return [m for m in REGISTERED_MODELS.values() if m.tier == tier]


def list_all_models() -> List[ModelDefinition]:
    """Return all 18 registered Hugging Face models."""
    return list(REGISTERED_MODELS.values())

