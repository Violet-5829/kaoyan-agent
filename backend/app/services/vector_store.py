import uuid
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings as app_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(app_settings.vector_db_dir.absolute()),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name="kaoyan_chunks",
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(
        self,
        chunks: list[dict],
        embeddings: list[list[float]],
        user_id: str,
        doc_id: str,
    ) -> list[str]:
        if not chunks:
            return []

        ids = [str(uuid.uuid4()) for _ in chunks]
        documents = [c["content"] for c in chunks]
        metadatas = [
            {
                "user_id": user_id,
                "doc_id": doc_id,
                "page": c.get("page", 0),
                "section": c.get("section", ""),
                "doc_type": c.get("doc_type", ""),
            }
            for c in chunks
        ]

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

        return ids

    def query(
        self,
        query_embedding: list[float],
        user_id: str,
        n_results: int = 5,
        doc_ids: list[str] = None,
    ) -> list[dict]:
        where = {"user_id": user_id}
        if doc_ids:
            where["doc_id"] = {"$in": doc_ids}

        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where,
                include=["documents", "metadatas", "distances"],
            )
        except Exception:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where={"user_id": user_id},
                include=["documents", "metadatas", "distances"],
            )

        output = []
        if results["ids"] and results["ids"][0]:
            for i, id_ in enumerate(results["ids"][0]):
                output.append({
                    "id": id_,
                    "content": results["documents"][0][i] if results["documents"] else "",
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 1.0,
                })

        return output

    def delete_by_doc(self, doc_id: str):
        try:
            results = self.collection.get(where={"doc_id": doc_id})
            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                logger.info(f"已从向量库删除文档 {doc_id} 的 {len(results['ids'])} 个 chunk")
        except Exception as e:
            logger.error(f"删除向量失败: {e}")

    def delete_by_user(self, user_id: str):
        try:
            results = self.collection.get(where={"user_id": user_id})
            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                logger.info(f"已从向量库删除用户 {user_id} 的 {len(results['ids'])} 个 chunk")
        except Exception as e:
            logger.error(f"删除用户向量失败: {e}")
