"""
BCOS — Vector Memory Store (ChromaDB)
=======================================
Stores past decisions, reasoning traces, and business events as embeddings.
Enables semantic retrieval: "find past decisions similar to this question."

Gracefully degrades if ChromaDB is not installed — returns empty results.
"""

import json
import os
import logging
import hashlib
from typing import Dict, List, Optional

logger = logging.getLogger("bcos.knowledge.vector_store")

CHROMA_COLLECTION = "bcos_decisions"
CHROMA_PATH       = ".bcos_memory/chromadb"


# ── ChromaDB Client ───────────────────────────────────────────────────────────

_client     = None
_collection = None


def _get_collection():
    """Lazily initialize ChromaDB client and collection."""
    global _client, _collection
    if _collection is not None:
        return _collection
    try:
        import chromadb
        from chromadb.config import Settings
        _client     = chromadb.PersistentClient(path=CHROMA_PATH)
        _collection = _client.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("[VectorStore] ChromaDB collection ready.")
        return _collection
    except ImportError:
        logger.warning("[VectorStore] chromadb not installed. Vector memory disabled.")
        return None
    except Exception as e:
        logger.warning("[VectorStore] ChromaDB init failed: %s", e)
        return None


# ── Store Decision ────────────────────────────────────────────────────────────

def store_decision(workspace: dict, owner_approved: Optional[bool] = None):
    """
    Store a completed decision cycle as a vector document.
    The document text is built from question + final decision + action items.
    """
    collection = _get_collection()
    if collection is None:
        return

    question = workspace.get("owner_question", "")
    decision = workspace.get("final_decision", "")
    actions  = " ".join(workspace.get("action_items", []))
    industry = workspace.get("industry", "General")
    mode     = workspace.get("operating_mode", "Normal")

    document = f"Industry: {industry}. Mode: {mode}. Question: {question}. Decision: {decision}. Actions: {actions}"

    # Stable ID from question hash
    doc_id = hashlib.md5(f"{workspace['cycle_id']}{question}".encode()).hexdigest()

    metadata = {
        "cycle_id":      workspace["cycle_id"],
        "industry":      industry,
        "operating_mode":mode,
        "confidence":    str(workspace.get("confidence", 0)),
        "gov_passed":    str(workspace.get("governance_passed", False)),
        "approved":      str(owner_approved),
        "question":      question[:200],
    }

    try:
        collection.upsert(
            documents=[document],
            metadatas=[metadata],
            ids=[doc_id],
        )
        logger.info("[VectorStore] Stored decision %s", doc_id)
    except Exception as e:
        logger.warning("[VectorStore] Failed to store: %s", e)


# ── Retrieve Similar Decisions ────────────────────────────────────────────────

def retrieve_similar_decisions(question: str, n_results: int = 3) -> List[Dict]:
    """
    Find the N most semantically similar past decisions for a new question.
    Returns a list of dicts with the past decision context.
    """
    collection = _get_collection()
    if collection is None:
        return []

    try:
        results = collection.query(
            query_texts=[question],
            n_results=min(n_results, collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        similar = []
        docs      = results.get("documents", [[]])[0]
        metas     = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, meta, dist in zip(docs, metas, distances):
            similarity = round((1 - dist) * 100, 1)
            similar.append({
                "similarity":    similarity,
                "past_question": meta.get("question", ""),
                "industry":      meta.get("industry", ""),
                "confidence":    meta.get("confidence", "?"),
                "approved":      meta.get("approved", "?"),
                "document":      doc[:300],
            })

        return similar
    except Exception as e:
        logger.warning("[VectorStore] Retrieval failed: %s", e)
        return []


# ── GraphRAG Combo ────────────────────────────────────────────────────────────

def graphrag_retrieve(question: str, workspace: dict) -> Dict:
    """
    GraphRAG = Graph + Vector retrieval combined.
    1. Get semantically similar past decisions from vector store
    2. Use knowledge graph to expand context with related business entities
    3. Return enriched context for the pipeline
    """
    from bcos.knowledge.graph import get_graph_insights

    # Step 1: Vector retrieval
    similar_decisions = retrieve_similar_decisions(question, n_results=3)

    # Step 2: Graph reasoning
    kg_insights = get_graph_insights(workspace)

    # Step 3: Build enriched context
    context_parts = []

    if similar_decisions:
        context_parts.append("📚 Relevant Past Decisions:")
        for sd in similar_decisions:
            context_parts.append(
                f"  [{sd['similarity']}% match] {sd['past_question'][:80]} "
                f"→ Confidence: {sd['confidence']}% | Approved: {sd['approved']}"
            )

    if kg_insights.get("available"):
        context_parts.append(f"🕸️ Graph Insight: {kg_insights.get('insight', '')}")
        chains = kg_insights.get("root_cause_chains", [])
        if chains:
            context_parts.append(f"🔗 Root Cause Chain: {chains[0]['path']}")

    return {
        "similar_decisions": similar_decisions,
        "kg_insights":       kg_insights,
        "enriched_context":  "\n".join(context_parts),
        "has_context":       bool(similar_decisions or kg_insights.get("available")),
    }
