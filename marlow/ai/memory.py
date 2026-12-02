"""Vector Memory Engine and Long-Term Knowledge Retrieval powered by Qdrant for Marlow AI."""

import hashlib
import json
import logging
import math
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from qdrant_client import QdrantClient, models
from marlow.config import settings

logger = logging.getLogger("marlow.ai.memory")

COLLECTION_NAME = "marlow_project_memory"
VECTOR_DIMENSION = 384


@dataclass
class MemoryEntry:
    id: str
    topic: str
    content: str
    category: str
    author: str
    timestamp: int
    score: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class DeterministicEmbedder:
    """High-speed deterministic 384-dimensional dense embedding generator.

    Provides reproducible dense embeddings using character n-grams and term-frequency
    hash projections, ensuring instant semantic similarity clustering without external model downloads.
    """

    def __init__(self, dimension: int = VECTOR_DIMENSION) -> None:
        self.dimension = dimension

    def encode(self, text: str) -> List[float]:
        vec = [0.0] * self.dimension
        clean = text.lower().strip()
        if not clean:
            return vec

        # Tokenize words and n-grams
        words = clean.split()
        tokens = list(words)
        for w in words:
            if len(w) >= 3:
                for i in range(len(w) - 2):
                    tokens.append(w[i:i + 3])

        for t in tokens:
            h = int(hashlib.md5(t.encode("utf-8")).hexdigest(), 16)
            idx = h % self.dimension
            sign = 1.0 if ((h >> 8) & 1) == 1 else -1.0
            weight = math.log1p(len(t))
            vec[idx] += sign * weight

        # Normalize vector to unit length (L2 norm)
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec


class VectorMemoryEngine:
    """Manages Qdrant vector memory collection, semantic search, and knowledge archiving."""

    def __init__(self, storage_path: Optional[str] = None, in_memory: bool = False) -> None:
        self.embedder = DeterministicEmbedder(VECTOR_DIMENSION)
        self.in_memory = in_memory
        self.storage_path = storage_path or settings.qdrant_local_path

        self._client: Optional[QdrantClient] = None
        self._init_qdrant()

    def _init_qdrant(self) -> None:
        """Initialize Qdrant client and collection."""
        try:
            if self.in_memory or os.getenv("MARLOW_TEST_ENV") == "true":
                self._client = QdrantClient(":memory:")
            else:
                Path(self.storage_path).mkdir(parents=True, exist_ok=True)
                self._client = QdrantClient(path=self.storage_path)

            # Create collection if not exists
            collections = self._client.get_collections().collections
            exists = any(c.name == COLLECTION_NAME for c in collections)
            if not exists:
                self._client.create_collection(
                    collection_name=COLLECTION_NAME,
                    vectors_config=models.VectorParams(
                        size=VECTOR_DIMENSION,
                        distance=models.Distance.COSINE,
                    ),
                )
                logger.info(f"Created Qdrant memory collection '{COLLECTION_NAME}'.")
                self._seed_default_guidelines()

        except Exception as e:
            logger.warning(f"Falling back to in-memory Qdrant client due to: {e}")
            self._client = QdrantClient(":memory:")
            self._client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=models.VectorParams(
                    size=VECTOR_DIMENSION,
                    distance=models.Distance.COSINE,
                ),
            )
            self._seed_default_guidelines()

    def _seed_default_guidelines(self) -> None:
        """Seed initial architectural guidelines and engineering knowledge."""
        seeds = [
            {
                "topic": "FastAPI Async Architecture Standards",
                "content": "All HTTP route handlers should be async def where non-blocking I/O is performed. Use Pydantic BaseModel for request payloads.",
                "category": "backend",
                "author": "kit",
            },
            {
                "topic": "Git Worktree Sandbox Safety Protocol",
                "content": "Agent task execution must occur within isolated git worktrees in .git/marlow_worktrees. Untracked file leaks must trigger dirty merge blocks.",
                "category": "security",
                "author": "sable",
            },
            {
                "topic": "Pytest Deterministic Unit Testing Guidelines",
                "content": "All tests must be deterministic, isolated from network fluctuations via fixtures or mock handlers, and assert concrete output fields.",
                "category": "qa",
                "author": "finch",
            },
            {
                "topic": "AppSec Secret Detection & OWASP Defenses",
                "content": "Never hardcode API secrets, private keys, or credentials. Use .env files and pydantic-settings. Avoid unsafe eval/exec constructs.",
                "category": "security",
                "author": "sable",
            },
            {
                "topic": "Cross-Department Collaboration and Task Handover",
                "content": "Juniper requirements feed Alder architecture RFCs, which unblock parallel development across Kit, Wren, and Birch.",
                "category": "architecture",
                "author": "marlow",
            },
        ]
        for s in seeds:
            self.store(
                topic=s["topic"],
                content=s["content"],
                category=s["category"],
                author=s["author"],
            )

    def store(
        self,
        topic: str,
        content: str,
        category: str,
        author: str = "piper",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Store a semantic memory point into Qdrant vector database."""
        text_corpus = f"{topic} {category} {content}"
        vector = self.embedder.encode(text_corpus)
        mem_id = f"mem-{int(hashlib.md5(text_corpus.encode('utf-8')).hexdigest()[:12], 16)}"
        ts = int(time.time() * 1000)

        payload = {
            "id": mem_id,
            "topic": topic,
            "content": content,
            "category": category.lower(),
            "author": author,
            "timestamp": ts,
            "metadata": metadata or {},
        }

        # Point ID in Qdrant must be int or UUID
        int_id = int(hashlib.md5(mem_id.encode("utf-8")).hexdigest()[:8], 16)

        self._client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                models.PointStruct(
                    id=int_id,
                    vector=vector,
                    payload=payload,
                )
            ],
        )
        logger.info(f"Stored memory point '{topic}' (category: {category}) in Qdrant.")
        return mem_id

    def search(
        self,
        query: str,
        category: Optional[str] = None,
        limit: int = 5,
    ) -> List[MemoryEntry]:
        """Perform semantic similarity vector search across project memories."""
        vector = self.embedder.encode(query)

        query_filter = None
        if category:
            query_filter = models.Filter(
                must=[
                    models.FieldCondition(
                        key="category",
                        match=models.MatchValue(value=category.lower()),
                    )
                ]
            )

        response = self._client.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            query_filter=query_filter,
            limit=limit,
        )
        results = response.points

        entries = []
        for r in results:
            p = r.payload or {}
            entries.append(
                MemoryEntry(
                    id=p.get("id", str(r.id)),
                    topic=p.get("topic", "Untitled"),
                    content=p.get("content", ""),
                    category=p.get("category", "general"),
                    author=p.get("author", "unknown"),
                    timestamp=p.get("timestamp", int(time.time() * 1000)),
                    score=float(r.score),
                    metadata=p.get("metadata", {}),
                )
            )
        return entries

    def list_all(self, category: Optional[str] = None, limit: int = 50) -> List[MemoryEntry]:
        """List stored memories with optional category filter."""
        filter_cond = None
        if category:
            filter_cond = models.Filter(
                must=[
                    models.FieldCondition(
                        key="category",
                        match=models.MatchValue(value=category.lower()),
                    )
                ]
            )

        res = self._client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=filter_cond,
            limit=limit,
            with_payload=True,
            with_vectors=False,
        )

        points = res[0]
        entries = []
        for p in points:
            payload = p.payload or {}
            entries.append(
                MemoryEntry(
                    id=payload.get("id", str(p.id)),
                    topic=payload.get("topic", "Untitled"),
                    content=payload.get("content", ""),
                    category=payload.get("category", "general"),
                    author=payload.get("author", "unknown"),
                    timestamp=payload.get("timestamp", int(time.time() * 1000)),
                    score=1.0,
                    metadata=payload.get("metadata", {}),
                )
            )
        return entries

    def count(self) -> int:
        """Count total stored memory points."""
        return self._client.count(collection_name=COLLECTION_NAME).count


vector_memory = VectorMemoryEngine()
