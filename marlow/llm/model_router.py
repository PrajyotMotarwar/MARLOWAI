"""Central Model Router for MARLOW AI.

Main orchestrator managing:
- 18 Agent Model Routes (Primary / Backup 1 / Backup 2)
- Multi-provider inference dispatch via FallbackManager
- Model recovery and probe operations
- Real-time route state snapshots for API and WebSockets
"""

import os
from typing import Any, Dict, List, Optional
import structlog

from marlow.llm.model_registry import (
    DEFAULT_AGENT_ROUTES,
    REGISTERED_MODELS,
    AgentModelRoute,
    ModelDefinition,
    get_model_definition,
)
from marlow.llm.hf_client import HFInferenceClient
from marlow.llm.provider_health import ProviderHealthTracker, global_health_tracker
from marlow.llm.model_metrics import ModelMetricsTracker, global_metrics_tracker
from marlow.llm.fallback_manager import FallbackManager

logger = structlog.get_logger("marlow.llm.model_router")


class CentralModelRouter:
    """Central router managing multi-level LLM execution across all 18 specialized agents."""

    def __init__(
        self,
        hf_client: Optional[HFInferenceClient] = None,
        health_tracker: Optional[ProviderHealthTracker] = None,
        metrics_tracker: Optional[ModelMetricsTracker] = None,
    ) -> None:
        self.hf_client = hf_client or HFInferenceClient()
        self.health_tracker = health_tracker or global_health_tracker
        self.metrics_tracker = metrics_tracker or global_metrics_tracker
        self.fallback_manager = FallbackManager(
            hf_client=self.hf_client,
            health_tracker=self.health_tracker,
            metrics_tracker=self.metrics_tracker,
        )
        self._routes: Dict[str, AgentModelRoute] = {}
        self._initialize_routes()

    def _initialize_routes(self) -> None:
        """Instantiate runtime route definitions for all 18 agents from the registry."""
        for aid, cfg in DEFAULT_AGENT_ROUTES.items():
            primary_def = get_model_definition(cfg["primary"])
            active_provider = primary_def.origin.value if primary_def else "Chinese AI Providers"
            self._routes[aid] = AgentModelRoute(
                agent_id=aid,
                agent_name=cfg["name"],
                primary_model=cfg["primary"],
                backup_1_model=cfg["backup_1"],
                backup_2_model=cfg["backup_2"],
                active_model=cfg["primary"],
                active_provider=active_provider,
                fallback_level=0,
                model_status="primary_active",
            )
        logger.info("Initialized 18 agent model routes", total_agents=len(self._routes))

    def get_agent_route(self, agent_id: str) -> Optional[AgentModelRoute]:
        """Fetch routing state for an agent."""
        return self._routes.get(agent_id.lower().strip())

    def get_all_routes(self) -> Dict[str, AgentModelRoute]:
        """Return all active agent routes."""
        return self._routes

    def get_route_snapshot(self) -> Dict[str, Dict[str, Any]]:
        """Return serialized state of all agent routes for API/WebSocket transmission."""
        return {aid: route.model_dump() for aid, route in self._routes.items()}

    async def generate(
        self,
        agent_id: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        timeout: Optional[float] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Route and execute chat completion for an agent through the 3-level fallback loop."""
        norm_id = agent_id.lower().strip()
        route = self.get_agent_route(norm_id)
        if not route:
            # Fallback route for dynamic or unregistered agent IDs
            default_primary = "moonshotai/Kimi-K3.1-Pro"
            default_backup1 = "google/gemma-3-27b-it"
            default_backup2 = "sarvamai/sarvam-30b"
            route = AgentModelRoute(
                agent_id=norm_id,
                agent_name=agent_id.capitalize(),
                primary_model=default_primary,
                backup_1_model=default_backup1,
                backup_2_model=default_backup2,
                active_model=default_primary,
                active_provider="Chinese AI Providers",
                fallback_level=0,
                model_status="primary_active",
            )
            self._routes[norm_id] = route

        return await self.fallback_manager.execute_with_fallback(
            route=route,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            **kwargs,
        )

    async def generate_text(
        self,
        agent_id: str,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> str:
        """Convenience method returning plain generated text string."""
        messages: List[Dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await self.generate(
            agent_id=agent_id,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )
        return response.get("content", "")

    def recover_primary(self, agent_id: Optional[str] = None) -> bool:
        """Attempt to restore an agent (or all agents) back to its Primary model.

        Resets the circuit breaker for the primary model and resets the route's fallback state.
        """
        if agent_id:
            route = self.get_agent_route(agent_id)
            if not route:
                return False
            self.health_tracker.force_reset(route.primary_model)
            primary_def = get_model_definition(route.primary_model)
            route.active_model = route.primary_model
            route.active_provider = primary_def.origin.value if primary_def else "Chinese AI Providers"
            route.fallback_level = 0
            route.model_status = "primary_active"
            route.consecutive_failures = 0
            logger.info("Restored agent to Primary model", agent=agent_id, model=route.primary_model)
            return True
        else:
            self.health_tracker.force_reset()
            for aid, route in self._routes.items():
                primary_def = get_model_definition(route.primary_model)
                route.active_model = route.primary_model
                route.active_provider = primary_def.origin.value if primary_def else "Chinese AI Providers"
                route.fallback_level = 0
                route.model_status = "primary_active"
                route.consecutive_failures = 0
            logger.info("Restored all 18 agents to Primary models")
            return True

    def update_agent_model(
        self,
        agent_id: str,
        tier: str,
        new_model_repo: str,
    ) -> bool:
        """Dynamically update an agent's assigned model repository."""
        route = self.get_agent_route(agent_id)
        if not route:
            return False

        tier_lower = tier.lower().strip()
        if tier_lower in ("primary", "0"):
            route.primary_model = new_model_repo
            if route.fallback_level == 0:
                route.active_model = new_model_repo
        elif tier_lower in ("backup_1", "backup1", "1"):
            route.backup_1_model = new_model_repo
            if route.fallback_level == 1:
                route.active_model = new_model_repo
        elif tier_lower in ("backup_2", "backup2", "2"):
            route.backup_2_model = new_model_repo
            if route.fallback_level == 2:
                route.active_model = new_model_repo
        else:
            return False

        logger.info("Updated agent model mapping", agent=agent_id, tier=tier, model=new_model_repo)
        return True


# Global router singleton
central_model_router = CentralModelRouter()
