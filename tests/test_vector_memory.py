"""Test Phase 11: Vector Memory Engine & Semantic Search using Qdrant."""

import pytest
from marlow.ai.memory import VectorMemoryEngine, DeterministicEmbedder, VECTOR_DIMENSION


@pytest.fixture
def memory_engine():
    """In-memory vector engine for testing."""
    return VectorMemoryEngine(in_memory=True)


def test_embedder_dimension_and_normalization():
    """Verify deterministic embedder produces unit-normalized vectors of expected dimension."""
    embedder = DeterministicEmbedder(dimension=VECTOR_DIMENSION)
    vec = embedder.encode("FastAPI async routing and dependency injection")

    assert len(vec) == VECTOR_DIMENSION
    # Check L2 norm is ~1.0
    norm = sum(v * v for v in vec) ** 0.5
    assert abs(norm - 1.0) < 1e-4

    # Empty string should yield zero vector
    empty_vec = embedder.encode("")
    assert all(v == 0.0 for v in empty_vec)


def test_qdrant_store_and_count(memory_engine):
    """Verify storing points in Qdrant updates total memory count."""
    initial_count = memory_engine.count()
    assert initial_count >= 5  # Pre-seeded organization guidelines

    mem_id = memory_engine.store(
        topic="PostgreSQL Connection Pool Sizing",
        content="Configure max_connections to 20 with min_connections 5 for async asyncpg pools.",
        category="database",
        author="birch",
    )
    assert mem_id.startswith("mem-")
    assert memory_engine.count() == initial_count + 1


def test_semantic_vector_search(memory_engine):
    """Verify semantic search retrieves the most relevant memories."""
    # Search for async routing guidelines
    results = memory_engine.search("async HTTP web routes and Pydantic", limit=3)
    assert len(results) > 0

    top = results[0]
    assert "FastAPI" in top.topic or "Async" in top.topic
    assert top.score > 0.0
    assert top.author in ["kit", "marlow", "piper"]


def test_category_filtering(memory_engine):
    """Verify category filtering isolates domain-specific guidelines."""
    sec_results = memory_engine.search("safety rules", category="security", limit=5)
    assert len(sec_results) > 0
    for r in sec_results:
        assert r.category == "security"

    qa_results = memory_engine.list_all(category="qa")
    assert len(qa_results) > 0
    for r in qa_results:
        assert r.category == "qa"
