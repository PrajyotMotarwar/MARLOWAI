"""Metrics tracking and observability for MARLOW AI Multi-Provider LLM Routing.

Tracks latency, token usage, fallback levels, error classifications,
and cost estimations per agent and per model.
"""

import time
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import structlog

from marlow.llm.model_registry import get_model_definition

logger = structlog.get_logger("marlow.llm.metrics")


class RequestMetric(BaseModel):
    """Telemetry recorded for a single LLM request."""
    timestamp: float = Field(default_factory=time.time)
    agent_id: str
    model_id: str
    provider: str
    fallback_level: int  # 0: Primary, 1: Backup 1, 2: Backup 2
    latency_ms: float
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: float = 0.0
    success: bool = True
    error_type: Optional[str] = None
    error_message: Optional[str] = None


class AgentMetricsSummary(BaseModel):
    """Aggregated usage metrics for an agent."""
    agent_id: str
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    total_prompt_tokens: int = 0
    total_completion_tokens: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0
    avg_latency_ms: float = 0.0
    primary_calls: int = 0
    backup_1_calls: int = 0
    backup_2_calls: int = 0
    recent_requests: List[RequestMetric] = Field(default_factory=list)


class ModelMetricsTracker:
    """Central store for LLM routing telemetry and agent statistics."""

    def __init__(self, max_recent_per_agent: int = 50) -> None:
        self.max_recent_per_agent = max_recent_per_agent
        self._agent_metrics: Dict[str, AgentMetricsSummary] = {}
        self._total_tokens_across_system: int = 0
        self._total_cost_across_system: float = 0.0

    def get_agent_summary(self, agent_id: str) -> AgentMetricsSummary:
        """Get or initialize metric summary for an agent."""
        norm_id = agent_id.lower().strip()
        if norm_id not in self._agent_metrics:
            self._agent_metrics[norm_id] = AgentMetricsSummary(agent_id=norm_id)
        return self._agent_metrics[norm_id]

    def record_request(
        self,
        agent_id: str,
        model_id: str,
        provider: str,
        fallback_level: int,
        latency_ms: float,
        prompt_tokens: int,
        completion_tokens: int,
        success: bool = True,
        error: Optional[Exception] = None,
    ) -> RequestMetric:
        """Record an LLM request execution and update aggregated metrics."""
        summary = self.get_agent_summary(agent_id)
        total_tokens = prompt_tokens + completion_tokens

        # Calculate estimated cost
        model_def = get_model_definition(model_id)
        cost = 0.0
        if model_def:
            cost = (
                (prompt_tokens / 1_000_000.0) * model_def.cost_per_million_input
                + (completion_tokens / 1_000_000.0) * model_def.cost_per_million_output
            )

        metric = RequestMetric(
            agent_id=agent_id,
            model_id=model_id,
            provider=provider,
            fallback_level=fallback_level,
            latency_ms=latency_ms,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            estimated_cost=round(cost, 6),
            success=success,
            error_type=error.__class__.__name__ if error else None,
            error_message=str(error) if error else None,
        )

        summary.total_calls += 1
        if success:
            summary.successful_calls += 1
        else:
            summary.failed_calls += 1

        summary.total_prompt_tokens += prompt_tokens
        summary.total_completion_tokens += completion_tokens
        summary.total_tokens += total_tokens
        summary.total_cost += cost

        # Running average for latency on success
        if success:
            if summary.successful_calls == 1:
                summary.avg_latency_ms = latency_ms
            else:
                summary.avg_latency_ms = (
                    (summary.avg_latency_ms * (summary.successful_calls - 1) + latency_ms)
                    / summary.successful_calls
                )

        if fallback_level == 0:
            summary.primary_calls += 1
        elif fallback_level == 1:
            summary.backup_1_calls += 1
        elif fallback_level == 2:
            summary.backup_2_calls += 1

        summary.recent_requests.insert(0, metric)
        if len(summary.recent_requests) > self.max_recent_per_agent:
            summary.recent_requests.pop()

        self._total_tokens_across_system += total_tokens
        self._total_cost_across_system += cost

        return metric

    def get_all_summaries(self) -> Dict[str, Dict[str, Any]]:
        """Return serialized summaries of all agents."""
        return {aid: summary.model_dump() for aid, summary in self._agent_metrics.items()}


# Global singleton instance
global_metrics_tracker = ModelMetricsTracker()
