from app.services.vector_store import VectorStore
from app.services.embedding_service import EmbeddingService
from app.services.reranker import Reranker
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class Retriever:
    def __init__(self, vector_store: VectorStore, embedding_service: EmbeddingService):
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.reranker = Reranker()

    async def retrieve(
        self,
        query: str,
        user_id: str,
        top_k: int = None,
        doc_ids: list[str] = None,
    ) -> list[dict]:
        top_k = top_k or settings.retrieval_top_k
        fetch_k = top_k * 2

        query_embedding = await self.embedding_service.embed_single(query)

        results = self.vector_store.query(
            query_embedding=query_embedding,
            user_id=user_id,
            n_results=fetch_k,
            doc_ids=doc_ids,
        )

        if not results:
            return []

        reranked = self.reranker.rerank(query, results)
        deduped = self._deduplicate(reranked)
        return deduped[:top_k]

    async def retrieve_for_qa(
        self,
        query: str,
        user_id: str,
        doc_ids: list[str] = None,
    ) -> list[dict]:
        return await self.retrieve(query, user_id, doc_ids=doc_ids)

    def _deduplicate(self, chunks: list[dict]) -> list[dict]:
        if len(chunks) <= 1:
            return chunks

        result = [chunks[0]]
        for chunk in chunks[1:]:
            is_dup = False
            for existing in result:
                if self._jaccard_similarity(chunk["content"], existing["content"]) > 0.7:
                    is_dup = True
                    break
            if not is_dup:
                result.append(chunk)

        return result

    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        set1 = set(text1)
        set2 = set(text2)
        if not set1 or not set2:
            return 0.0
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        return intersection / union if union > 0 else 0.0
