"""
Simple in-memory vector store for the COB synthetic knowledge base.

This implementation uses Gemini Embeddings API (text-embedding-004) to provide
semantic search with excellent support for Arabic text. It includes:
- Document embeddings cached in memory (computed once during indexing)
- LRU cache for query embeddings (max 100 queries)
- Distance threshold (0.6) to prevent hallucination
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from collections import OrderedDict

import numpy as np
from numpy.linalg import norm

from agent.kb_data import KBDocument, get_kb_documents


logger = logging.getLogger(__name__)


# Similarity threshold to prevent hallucination
# If the best similarity score is below this, return empty results
SIMILARITY_THRESHOLD = 0.6

# Gemini embedding model name
EMBEDDING_MODEL = "text-embedding-004"

# Query cache size (LRU cache)
QUERY_CACHE_SIZE = 100


@dataclass
class VectorStoreResult:
    """Represents a single search result from the vector store."""

    document: KBDocument
    score: float


class SimpleVectorStore:
    """
    In-memory Gemini Embeddings based vector store for KB documents.

    This class uses Gemini's text-embedding-004 model to compute embeddings
    for documents and queries, enabling semantic search with excellent Arabic support.
    
    Features:
    - Document embeddings are cached in memory (computed once during indexing)
    - Query embeddings are cached using LRU cache (max 100 queries)
    - Distance threshold to prevent returning irrelevant results
    """

    def __init__(self, gemini_client=None) -> None:
        """
        Initialize the vector store.
        
        Args:
            gemini_client: Gemini client instance (from agent.llm_client.get_gemini_client)
        """
        self._gemini_client = gemini_client
        self._document_embeddings: List[np.ndarray] = []
        self._documents: List[KBDocument] = []
        self._query_cache: OrderedDict[str, np.ndarray] = OrderedDict()
        self._is_indexed = False

    def _ensure_client(self) -> None:
        """Ensure Gemini client is available."""
        if self._gemini_client is None:
            from agent.llm_client import get_gemini_client
            self._gemini_client = get_gemini_client()
            logger.debug("Gemini client initialized for vector store.")

    def _get_query_embedding(self, query: str) -> np.ndarray:
        """
        Get embedding for a query, using LRU cache.
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector as numpy array
        """
        # Check cache first
        if query in self._query_cache:
            # Move to end (most recently used)
            self._query_cache.move_to_end(query)
            logger.debug("Query embedding retrieved from cache.")
            return self._query_cache[query]
        
        # Compute embedding via Gemini API
        self._ensure_client()
        logger.debug("Computing query embedding via Gemini API for: %s", query)
        
        try:
            response = self._gemini_client._client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=[query],
            )
            
            if not response.embeddings or len(response.embeddings) == 0:
                logger.error("Empty embeddings response from Gemini API.")
                raise ValueError("Empty embeddings response")
            
            if not response.embeddings[0].values:
                logger.error("Empty embedding values in response.")
                raise ValueError("Empty embedding values")
            
            embedding = np.array(response.embeddings[0].values, dtype=np.float32)
            
            # Add to cache (with LRU eviction)
            if len(self._query_cache) >= QUERY_CACHE_SIZE:
                # Remove oldest entry
                self._query_cache.popitem(last=False)
            self._query_cache[query] = embedding
            
            logger.debug("Query embedding computed and cached.")
            return embedding
            
        except Exception as exc:
            logger.error("Error computing query embedding: %s", exc, exc_info=True)
            raise

    def index_documents(self, documents: List[KBDocument]) -> None:
        """
        Build embeddings for all documents using Gemini API.
        
        Document embeddings are computed once and cached in memory.
        This method can be safely called multiple times (it will rebuild the index).

        Args:
            documents: List of KB documents to index
        """
        if not documents:
            logger.warning("Empty documents list provided for indexing.")
            return

        logger.info("Indexing %d KB documents into vector store using Gemini embeddings.", len(documents))
        
        self._ensure_client()
        self._documents = documents
        self._document_embeddings = []
        
        # Compute embeddings for all documents
        doc_texts = [doc.content for doc in documents]
        
        try:
            # Batch embed all documents at once (more efficient)
            logger.debug("Computing document embeddings via Gemini API (batch).")
            response = self._gemini_client._client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=doc_texts,
            )
            
            if not response.embeddings or len(response.embeddings) != len(documents):
                logger.error(
                    "Mismatch in embeddings count: expected %d, got %d",
                    len(documents),
                    len(response.embeddings) if response.embeddings else 0,
                )
                raise ValueError("Embeddings count mismatch")
            
            # Convert to numpy arrays
            for idx, emb in enumerate(response.embeddings):
                if not emb.values:
                    logger.error("Empty embedding values for document %d.", idx)
                    raise ValueError(f"Empty embedding values for document {idx}")
                self._document_embeddings.append(np.array(emb.values, dtype=np.float32))
            
            self._is_indexed = True
            logger.info(
                "Vector store index built successfully. Document embeddings cached in memory."
            )
            
        except Exception as exc:
            logger.error("Error indexing documents: %s", exc, exc_info=True)
            self._is_indexed = False
            raise

    def is_ready(self) -> bool:
        """Return True if the index has been built."""
        return self._is_indexed and len(self._document_embeddings) > 0

    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Compute cosine similarity between two vectors.
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Cosine similarity score (0-1)
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = norm(vec1)
        norm2 = norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))

    def _compute_keyword_boost(self, query: str, document: KBDocument) -> float:
        """
        Compute a keyword-based boost score for a document.
        
        This helps rank documents that contain query keywords higher,
        especially for Arabic text where embeddings might not capture
        exact matches well.
        
        Args:
            query: Search query
            document: Document to score
            
        Returns:
            Boost score between 0.0 and 0.15 (added to semantic similarity)
        """
        query_lower = query.lower()
        doc_text = (document.title + " " + document.content).lower()
        
        # Extract important keywords (non-stop words, length > 2)
        # Remove common Arabic stop words
        stop_words = {'في', 'هي', 'من', 'عن', 'على', 'مع', 'إلى', 'أن', 'إن', 'ما', 'هذا', 'هذه', 'ذلك'}
        query_words = set(word for word in query_lower.split() 
                         if len(word) > 2 and word not in stop_words)
        doc_words = set(word for word in doc_text.split() 
                       if len(word) > 2 and word not in stop_words)
        
        if not query_words:
            return 0.0
        
        # Count exact word matches
        exact_matches = len(query_words.intersection(doc_words))
        
        # Also check substring matches (for partial word matches in Arabic)
        substring_matches = 0
        for qw in query_words:
            if any(qw in dw or dw in qw for dw in doc_words):
                substring_matches += 1
        
        # Combine exact and substring matches
        total_matches = exact_matches + (substring_matches * 0.5)
        
        # Boost: up to 0.15 based on keyword overlap
        # Higher boost for title matches (title is more important)
        title_matches = sum(1 for qw in query_words if qw in document.title.lower())
        title_boost = (title_matches / len(query_words)) * 0.05 if query_words else 0
        
        content_boost = min(0.1, (total_matches / len(query_words)) * 0.1)
        boost = content_boost + title_boost
        
        return boost

    def search(self, query: str, top_k: int = 3) -> List[VectorStoreResult]:
        """
        Search the KB documents for the given query and return top_k results.

        If the index is not ready, the query is empty, or the best similarity
        score is below the threshold, an empty list is returned.
        
        This method uses a hybrid approach: semantic similarity + keyword boosting
        to improve ranking, especially for Arabic text.
        
        Args:
            query: Search query text
            top_k: Number of top results to return
            
        Returns:
            List of VectorStoreResult objects, sorted by similarity score (descending)
        """
        if not query:
            logger.warning("Vector store search called with empty query.")
            return []

        if not self.is_ready():
            logger.warning("Vector store search called before index was built.")
            return []

        logger.debug("Running vector store search for query: %s", query)
        
        # Get query embedding (with caching)
        try:
            query_embedding = self._get_query_embedding(query)
        except Exception as exc:
            logger.error("Failed to get query embedding: %s", exc)
            return []

        # Compute similarities with all document embeddings
        similarities = []
        for idx, doc_emb in enumerate(self._document_embeddings):
            semantic_sim = self._cosine_similarity(query_embedding, doc_emb)
            # Add keyword boost for better ranking
            doc = self._documents[idx]
            keyword_boost = self._compute_keyword_boost(query, doc)
            combined_score = semantic_sim + keyword_boost
            similarities.append(combined_score)
            logger.debug(
                "Similarity for doc[%d] id=%s, title=%s: semantic=%.4f, boost=%.4f, total=%.4f",
                idx, doc.id, doc.title, semantic_sim, keyword_boost, combined_score
            )
        
        if not similarities:
            logger.warning("No similarities computed.")
            return []
        
        similarities = np.array(similarities)
        
        # Log all similarities for debugging
        logger.info("All similarity scores (with keyword boost):")
        for idx, sim in enumerate(similarities):
            doc = self._documents[idx]
            logger.info("  [%d] %s - %s: %.4f", idx, doc.id, doc.title, sim)
        
        # Check threshold - prevent hallucination
        best_score = float(np.max(similarities))
        if best_score < SIMILARITY_THRESHOLD:
            logger.warning(
                "Best similarity score %.4f below threshold %.2f for query: %s",
                best_score,
                SIMILARITY_THRESHOLD,
                query,
            )
            return []

        # Get top_k indices
        ranked_indices = similarities.argsort()[::-1][:top_k]
        results: List[VectorStoreResult] = []

        for idx in ranked_indices:
            score = float(similarities[idx])
            doc = self._documents[idx]
            logger.debug(
                "Vector store match - id=%s, title=%s, score=%.4f",
                doc.id,
                doc.title,
                score,
            )
            results.append(VectorStoreResult(document=doc, score=score))

        logger.info(
            "Vector store search completed for query '%s' with %d result(s). Best score: %.4f",
            query,
            len(results),
            best_score,
        )
        return results


_VECTOR_STORE: Optional[SimpleVectorStore] = None


def get_vector_store() -> SimpleVectorStore:
    """
    Get the global vector store instance, initializing and indexing it
    on first use.
    
    The vector store uses Gemini Embeddings API for semantic search
    with excellent Arabic language support.
    """

    global _VECTOR_STORE

    if _VECTOR_STORE is None:
        logger.info("Initializing global SimpleVectorStore instance with Gemini embeddings.")
        # Get Gemini client for embeddings
        from agent.llm_client import get_gemini_client
        gemini_client = get_gemini_client()
        _VECTOR_STORE = SimpleVectorStore(gemini_client=gemini_client)
        documents = get_kb_documents()
        _VECTOR_STORE.index_documents(documents)

    return _VECTOR_STORE


def kb_search(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Convenience function to perform KB search and return a serializable list
    of results with document metadata and scores.
    """

    logger.info("Performing KB search through helper for query: %s", query)
    store = get_vector_store()
    results = store.search(query, top_k=top_k)

    serialized: List[Dict[str, Any]] = []
    for res in results:
        serialized.append(
            {
                "id": res.document.id,
                "title": res.document.title,
                "category": res.document.category,
                "content": res.document.content,
                "score": res.score,
            }
        )

    logger.info("KB search helper returning %d serialized result(s).", len(serialized))
    return serialized


