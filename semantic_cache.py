
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from langchain_huggingface import HuggingFaceEmbeddings


class SemanticCache:
    def __init__(
        self,
        similarity_threshold: float = 0.90,
        ttl_seconds: int = 3600
    ):
        self.similarity_threshold = similarity_threshold
        self.ttl_seconds = ttl_seconds

        self.entries: List[Dict[str, Any]] = []
        self.hits = 0
        self.misses = 0

        self._embeddings: Optional[HuggingFaceEmbeddings] = None

    def _get_embeddings_model(self) -> HuggingFaceEmbeddings:
        if self._embeddings is None:
            self._embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

        return self._embeddings

    def _embed(self, text: str) -> List[float]:
        model = self._get_embeddings_model()
        return model.embed_query(text)

    @staticmethod
    def _cosine_similarity(
        vec_a: List[float],
        vec_b: List[float]
    ) -> float:
        a = np.array(vec_a, dtype=float)
        b = np.array(vec_b, dtype=float)

        denom = np.linalg.norm(a) * np.linalg.norm(b)

        if denom == 0:
            return 0.0

        return float(np.dot(a, b) / denom)

    def _cleanup_expired(self) -> None:
        now = time.time()

        self.entries = [
            e for e in self.entries
            if (now - e["created_at"]) <= self.ttl_seconds
        ]

    def lookup(self, sanitized_query: str) -> Tuple[Optional[str], float]:
        self._cleanup_expired()

        if not self.entries:
            self.misses += 1
            return None, 0.0

        query_vec = self._embed(sanitized_query)

        best_score = -1.0
        best_answer: Optional[str] = None

        for entry in self.entries:
            score = self._cosine_similarity(
                query_vec,
                entry["embedding"]
            )

            if score > best_score:
                best_score = score
                best_answer = entry["answer"]

        if best_score >= self.similarity_threshold and best_answer is not None:
            self.hits += 1
            return best_answer, round(best_score, 4)

        self.misses += 1
        return None, round(max(best_score, 0.0), 4)

    def store(self, sanitized_query: str, answer: str) -> None:
        self._cleanup_expired()

        query_vec = self._embed(sanitized_query)

        self.entries.append({
            "query": sanitized_query,
            "embedding": query_vec,
            "answer": answer,
            "created_at": time.time(),
        })

    def stats(self) -> Dict[str, Any]:
        total = self.hits + self.misses

        hit_rate = (
            round((self.hits / total) * 100, 2)
            if total > 0 else 0.0
        )

        return {
            "cached_items": len(self.entries),
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate_percent": hit_rate,
            "similarity_threshold": self.similarity_threshold,
        }
