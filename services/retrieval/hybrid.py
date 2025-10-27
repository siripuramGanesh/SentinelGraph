from typing import List, Dict, Any, Optional
from .elastic_client import es_client, ensure_index, bm25_search
from .weaviate_client import vec_client, ensure_class, dense_search
from .reranker import rerank

class HybridRetriever:
    def __init__(self):
        try:
            self.es = es_client()
            ensure_index(self.es)
        except Exception:
            self.es = None
        try:
            self.vec = vec_client()
            ensure_class(self.vec)
        except Exception:
            self.vec = None

    def search(self, query: str, k: int = 8, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        bm25_hits = []
        dense_hits = []
        if self.es:
            try:
                bm25_hits = bm25_search(self.es, query, filters, k=20)
            except Exception:
                bm25_hits = []
        if self.vec:
            try:
                dense_hits = dense_search(self.vec, query, filters, k=50)
            except Exception:
                dense_hits = []

        # Fallback stubs if nothing reachable
        if not bm25_hits and not dense_hits:
            bm25_hits = [{
                "id": f"bm25-{i}",
                "score": 1.0/(i+1),
                "text": f"[BM25] Result {i} for '{query}' (stub)",
                "source": "DOJ Press Release",
                "url": "https://example.org/doc",
            } for i in range(3)]
            dense_hits = [{
                "id": f"dense-{i}",
                "score": 1.0/(i+1.5),
                "text": f"[Dense] Result {i} for '{query}' (stub)",
                "source": "OFAC SDN",
                "url": "https://example.org/sdn",
            } for i in range(5)]

        merged = bm25_hits + dense_hits
        reranked = rerank(query, merged)
        return reranked[:k]
