"""Embedding generation using intfloat/multilingual-e5-small with fallback."""

from typing import List
import numpy as np

from app.core.config import settings


class EmbeddingService:
    """Generates text embeddings using the multilingual-e5-small model.

    The E5 model family requires specific prefixes:
    - "query: " for search queries (candidate CV)
    - "passage: " for documents being searched (job descriptions)
    """

    _model = None
    _load_attempted: bool = False
    _model_name: str = settings.EMBEDDING_MODEL

    @classmethod
    def _get_model(cls):
        """Lazy-load the sentence transformer model."""
        if not cls._load_attempted:
            cls._load_attempted = True
            try:
                from sentence_transformers import SentenceTransformer
                cls._model = SentenceTransformer(cls._model_name)
            except Exception as e:
                print(f"Warning: Could not load embedding model '{cls._model_name}': {e}")
                cls._model = None
        return cls._model

    def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a query (CV text) with 'query: ' prefix."""
        model = self._get_model()
        if model is None:
            return self._fallback_embedding(text)

        prefixed = f"query: {text[:2000]}"
        embedding = model.encode(prefixed, normalize_embeddings=True)
        return embedding.tolist()

    def embed_passage(self, text: str) -> List[float]:
        """Generate embedding for a passage (job description) with 'passage: ' prefix."""
        model = self._get_model()
        if model is None:
            return self._fallback_embedding(text)

        prefixed = f"passage: {text[:2000]}"
        embedding = model.encode(prefixed, normalize_embeddings=True)
        return embedding.tolist()

    def cosine_similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if not vec_a or not vec_b:
            return 0.0

        a = np.array(vec_a, dtype=np.float32)
        b = np.array(vec_b, dtype=np.float32)

        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return float(dot_product / (norm_a * norm_b))

    def _fallback_embedding(self, text: str) -> List[float]:
        """Deterministic bag-of-words style 384-dim fallback when model is unavailable."""
        words = text.lower().split()
        vec = np.zeros(384, dtype=np.float32)
        for word in words[:500]:
            # Use stable hash via sum of character ordinals
            idx = sum(ord(c) * (i + 1) for i, c in enumerate(word)) % 384
            vec[idx] += 1.0
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()
