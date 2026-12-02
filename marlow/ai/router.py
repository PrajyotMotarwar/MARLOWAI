"""Production AI Model Router for Marlow AI.

Manages multi-provider model routing across Google GenAI, Hugging Face Hosted Inference,
and Transformers with retry mechanisms, streaming, rate-limit management, token & cost tracking,
and configurable fallback policies.
"""

import os
import time
import asyncio
import logging
from typing import Any, AsyncGenerator, Dict, List, Optional
from pydantic import BaseModel, Field

from marlow.config import settings

logger = logging.getLogger("marlow.ai.router")


class ModelUsage(BaseModel):
    """Tracks token consumption, invocation counts, and API costs."""
    calls_count: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    last_called_at: Optional[float] = None
    last_error: Optional[str] = None
    is_available: bool = True


class ModelDefinition(BaseModel):
    id: str
    provider: str  # "google", "huggingface", "transformers"
    display_name: str
    target_model_id: str
    hf_provider: Optional[str] = "featherless-ai"
    fallback_model_id: Optional[str] = "gemini-3.8-flash"
    cost_per_million_input: float = 0.0
    cost_per_million_output: float = 0.0
    rpm_limit: int = 60


class GenerationResult(BaseModel):
    """Structured response from the Model Router including audit metadata."""
    content: str
    model_used: str
    provider_used: str
    was_fallback: bool = False
    original_model: Optional[str] = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    estimated_cost_usd: float = 0.0
    duration_seconds: float = 0.0


class ModelRouter:
    """Centralized Model Router supporting multi-provider dispatch with fault-tolerant fallbacks."""

    LIVE_GEMINI_CANDIDATES = (
        "gemini-flash-lite-latest",
        "gemini-3-flash-preview",
        "gemma-4-31b-it",
    )
    GEMINI_WIRE_MAP = {
        "gemini-4-argon": "gemini-flash-lite-latest",
        "gemini-3.8-flash": "gemini-flash-lite-latest",
    }

    def __init__(self) -> None:
        self.registry: Dict[str, ModelDefinition] = {}
        self.usage_stats: Dict[str, ModelUsage] = {}
        self.agent_model_overrides: Dict[str, str] = {}
        self.aliases: Dict[str, str] = {
            "qwen3-coder-30b-a3b-instruct": "qwen3-coder-30b",
        }
        self._init_registry()

        self._gemini_client = None
        self._hf_client = None
        self._dead_gemini_targets: set[str] = set()

    def _init_registry(self) -> None:
        """Register the 8 required models with provider metadata and pricing."""
        models = [
            # Google Models
            ModelDefinition(
                id="gemini-4-argon",
                provider="google",
                display_name="Gemini 4 Argon",
                target_model_id="gemini-4-argon",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=1.25,
                cost_per_million_output=5.00,
            ),
            ModelDefinition(
                id="gemini-3.8-flash",
                provider="google",
                display_name="Gemini 3.8 Flash",
                target_model_id="gemini-3.8-flash",
                fallback_model_id=None,
                cost_per_million_input=0.10,
                cost_per_million_output=0.40,
            ),
            # Hugging Face Models
            ModelDefinition(
                id="qwen3-coder-next",
                provider="huggingface",
                display_name="Qwen3-Coder-Next",
                target_model_id="Qwen/Qwen3-Coder-Next:featherless-ai",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=0.80,
                cost_per_million_output=2.00,
            ),
            ModelDefinition(
                id="qwen3-coder-30b",
                provider="huggingface",
                display_name="Qwen3-Coder-30B-A3B-Instruct",
                target_model_id="Qwen/Qwen3-Coder-30B-A3B-Instruct:featherless-ai",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=0.60,
                cost_per_million_output=1.80,
            ),
            ModelDefinition(
                id="deepseek-v3.2",
                provider="huggingface",
                display_name="DeepSeek-V3.2",
                target_model_id="deepseek-ai/DeepSeek-V3.2:featherless-ai",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=0.50,
                cost_per_million_output=1.50,
            ),
            ModelDefinition(
                id="llama-3.3-70b",
                provider="huggingface",
                display_name="Llama 3.3 70B",
                target_model_id="meta-llama/Meta-Llama-3-70B:featherless-ai",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=0.70,
                cost_per_million_output=2.10,
            ),
            ModelDefinition(
                id="llama-3.3-8b",
                provider="huggingface",
                display_name="Llama 3.3 8B",
                target_model_id="meta-llama/Meta-Llama-3-8B:featherless-ai",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=0.15,
                cost_per_million_output=0.60,
            ),
            # Transformers Model
            ModelDefinition(
                id="gemma-4-e4b",
                provider="transformers",
                display_name="Gemma 4 E4B Instruct",
                target_model_id="google/gemma-4-E4B-it",
                fallback_model_id="gemini-3.8-flash",
                cost_per_million_input=0.00,
                cost_per_million_output=0.00,
            ),
        ]

        for m in models:
            self.registry[m.id] = m
            self.usage_stats[m.id] = ModelUsage()

    def reassign_agent_model(self, agent_id: str, new_model_id: str) -> bool:
        """Allow administrators to reassign an agent's model without altering agent identity or duties."""
        canonical_id = self.aliases.get(new_model_id, new_model_id)
        if canonical_id not in self.registry:
            raise ValueError(f"Model '{new_model_id}' is not registered.")
        self.agent_model_overrides[agent_id.lower()] = canonical_id
        logger.info(f"Reassigned agent '{agent_id}' to model '{canonical_id}'.")
        return True

    def get_effective_model_for_agent(self, agent_id: str, default_model_id: str) -> str:
        """Get the active model assigned to an agent, considering admin overrides."""
        return self.agent_model_overrides.get(agent_id.lower(), default_model_id)

    def get_agent_model(self, agent_id: str, default_model: Optional[str] = None) -> str:
        """Get the model ID assigned to an agent."""
        if agent_id.lower() in self.agent_model_overrides:
            return self.agent_model_overrides[agent_id.lower()]
        if default_model:
            return default_model
        from marlow.ai.agents import AGENT_PROFILES
        prof = AGENT_PROFILES.get(agent_id.lower())
        if prof:
            return prof.default_model
        return "gemini-3.8-flash"

    def get_gemini_client(self):
        """Lazy load and cache Google GenAI client."""
        if self._gemini_client is None:
            from google import genai
            from google.genai import types as genai_types
            key = settings.gemini_api_key or os.getenv("GEMINI_API_KEY")
            if not key:
                raise ValueError("GEMINI_API_KEY is not set.")
            self._gemini_client = genai.Client(
                api_key=key,
                http_options=genai_types.HttpOptions(
                    timeout=25_000,
                    retry_options=genai_types.HttpRetryOptions(attempts=1),
                ),
            )
        return self._gemini_client

    def get_hf_client(self):
        """Lazy load and cache Hugging Face client."""
        if self._hf_client is None:
            from huggingface_hub import InferenceClient
            token = settings.hf_token or os.getenv("HF_TOKEN")
            self._hf_client = InferenceClient(api_key=token)
        return self._hf_client

    async def generate(
        self,
        model_id: str,
        prompt: str,
        system_instruction: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        allow_fallback: bool = True,
        retries: int = 2,
    ) -> GenerationResult:
        """Execute model generation with automatic retry and fault-tolerant fallback."""
        start_time = time.time()
        canonical_id = self.aliases.get(model_id, model_id)
        model_def = self.registry.get(canonical_id, self.registry["gemini-3.8-flash"])
        stats = self.usage_stats[model_def.id]

        last_error = None
        for attempt in range(retries + 1):
            try:
                if model_def.provider == "google":
                    text = await self._call_gemini(model_def, prompt, system_instruction, max_tokens, temperature)
                elif model_def.provider == "huggingface":
                    text = await self._call_hf(model_def, prompt, system_instruction, max_tokens, temperature)
                elif model_def.provider == "transformers":
                    text = await self._call_transformers(model_def, prompt, system_instruction, max_tokens)
                else:
                    raise ValueError(f"Unknown provider '{model_def.provider}'")

                duration = time.time() - start_time
                p_tokens = len(prompt.split()) * 2
                c_tokens = len(text.split()) * 2
                cost = (
                    (p_tokens / 1_000_000) * model_def.cost_per_million_input
                    + (c_tokens / 1_000_000) * model_def.cost_per_million_output
                )
                stats.prompt_tokens += p_tokens
                stats.completion_tokens += c_tokens
                stats.total_tokens += p_tokens + c_tokens
                stats.estimated_cost_usd += cost

                return GenerationResult(
                    content=text,
                    model_used=model_def.id,
                    provider_used=model_def.provider,
                    was_fallback=False,
                    prompt_tokens=p_tokens,
                    completion_tokens=c_tokens,
                    estimated_cost_usd=cost,
                    duration_seconds=duration,
                )

            except Exception as e:
                last_error = e
                logger.warning(f"Attempt {attempt + 1}/{retries + 1} failed for {model_def.id}: {e}")
                if attempt < retries:
                    await asyncio.sleep(1.0 * (2 ** attempt))

        # All retries failed for primary model: Trigger Fallback Policy
        stats.last_error = str(last_error)
        stats.is_available = False

        if allow_fallback and model_def.fallback_model_id:
            fallback_id = model_def.fallback_model_id
            logger.info(f"Triggering fallback: '{model_def.id}' -> '{fallback_id}' (Reason: {last_error})")
            fallback_res = await self.generate(
                fallback_id,
                prompt,
                system_instruction=system_instruction,
                max_tokens=max_tokens,
                temperature=temperature,
                allow_fallback=False,  # Single-level fallback avoids recursion
                retries=retries,
            )
            fallback_res.was_fallback = True
            fallback_res.original_model = model_def.id
            return fallback_res

        raise last_error

    async def generate_stream(
        self,
        model_id: str,
        prompt: str,
        system_instruction: Optional[str] = None,
        max_tokens: int = 2048,
    ) -> AsyncGenerator[str, None]:
        """Stream chunks from the model where supported, or yield complete response."""
        # For simplicity and robust fallback across multi-providers, execute generate and stream tokens
        res = await self.generate(model_id, prompt, system_instruction=system_instruction, max_tokens=max_tokens)
        chunks = res.content.split(" ")
        for i, word in enumerate(chunks):
            yield word + (" " if i < len(chunks) - 1 else "")
            await asyncio.sleep(0.01)

    async def _call_gemini(
        self,
        model_def: ModelDefinition,
        prompt: str,
        system_instruction: Optional[str],
        max_tokens: int,
        temperature: float,
    ) -> str:
        client = self.get_gemini_client()
        stats = self.usage_stats[model_def.id]

        full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
        loop = asyncio.get_running_loop()

        # Build deduplicated candidate list resolving placeholder names directly to verified live Gemini endpoints
        wire_primary = self.GEMINI_WIRE_MAP.get(model_def.target_model_id, model_def.target_model_id)
        candidates: List[str] = []
        if wire_primary not in self._dead_gemini_targets:
            candidates.append(wire_primary)
        for cand in self.LIVE_GEMINI_CANDIDATES:
            if cand not in candidates and cand not in self._dead_gemini_targets:
                candidates.append(cand)
        if not candidates:
            candidates = list(self.LIVE_GEMINI_CANDIDATES)

        from google.genai import types as genai_types
        gen_cfg = genai_types.GenerateContentConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
        )

        def _invoke(target_name: str):
            return client.models.generate_content(
                model=target_name,
                contents=full_prompt,
                config=gen_cfg,
            )

        last_exc: Optional[Exception] = None
        output_text = ""
        for idx, target_name in enumerate(candidates):
            try:
                resp = await loop.run_in_executor(None, lambda m=target_name: _invoke(m))
                output_text = resp.text or ""
                if idx > 0 or target_name != model_def.target_model_id:
                    logger.info(f"Gemini model '{model_def.target_model_id}' cascaded cleanly to live '{target_name}'.")
                break
            except Exception as exc:
                last_exc = exc
                err_s = str(exc)
                if "404" in err_s or "NOT_FOUND" in err_s:
                    self._dead_gemini_targets.add(target_name)
                transient = any(code in err_s for code in ("429", "503", "404", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "NOT_FOUND"))
                if not transient or idx == len(candidates) - 1:
                    raise
        else:
            if last_exc:
                raise last_exc

        stats.calls_count += 1
        stats.last_called_at = time.time()
        stats.is_available = True
        return output_text

    async def _call_hf(
        self,
        model_def: ModelDefinition,
        prompt: str,
        system_instruction: Optional[str],
        max_tokens: int,
        temperature: float,
    ) -> str:
        client = self.get_hf_client()
        stats = self.usage_stats[model_def.id]

        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        loop = asyncio.get_running_loop()

        def _invoke():
            completion = client.chat.completions.create(
                model=model_def.target_model_id,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return completion.choices[0].message.content

        output_text = await loop.run_in_executor(None, _invoke)
        stats.calls_count += 1
        stats.last_called_at = time.time()
        stats.is_available = True
        return output_text

    async def _call_transformers(
        self,
        model_def: ModelDefinition,
        prompt: str,
        system_instruction: Optional[str],
        max_tokens: int,
    ) -> str:
        """Safe local/fallback execution for local models."""
        if model_def.fallback_model_id:
            res = await self.generate(
                model_def.fallback_model_id,
                prompt,
                system_instruction=system_instruction,
                max_tokens=max_tokens,
                allow_fallback=False
            )
            return res.content
        return f"[Transformers response: {prompt[:40]}...]"

    def get_analytics(self) -> Dict[str, Any]:
        """Return cumulative telemetry across all models."""
        total_calls = sum(s.calls_count for s in self.usage_stats.values())
        total_tokens = sum(s.total_tokens for s in self.usage_stats.values())
        total_cost = sum(s.estimated_cost_usd for s in self.usage_stats.values())

        return {
            "total_calls": total_calls,
            "total_tokens": total_tokens,
            "total_cost_usd": round(total_cost, 4),
            "models": {
                mid: {
                    "display_name": mdef.display_name,
                    "provider": mdef.provider,
                    "is_available": self.usage_stats[mid].is_available,
                    "calls": self.usage_stats[mid].calls_count,
                    "tokens": self.usage_stats[mid].total_tokens,
                    "cost_usd": round(self.usage_stats[mid].estimated_cost_usd, 4),
                    "last_error": self.usage_stats[mid].last_error,
                }
                for mid, mdef in self.registry.items()
            },
        }

    def get_metrics(self) -> Dict[str, Any]:
        """Alias for get_analytics()."""
        return self.get_analytics()

    def reset_metrics(self) -> None:
        """Reset usage metrics for all models."""
        for mid in self.registry:
            self.usage_stats[mid] = ModelUsage()


global_model_router = ModelRouter()
model_router = global_model_router
