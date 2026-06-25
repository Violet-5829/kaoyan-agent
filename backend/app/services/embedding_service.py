import asyncio
from openai import OpenAI
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# 本地 embedding 模型（仅在 API 不可用时加载）
_local_model = None
_local_api_failed = False


def _get_local_model():
    global _local_model
    if _local_model is None:
        from sentence_transformers import SentenceTransformer
        from pathlib import Path
        # 优先用本地模型，没有则自动下载
        local_path = Path(__file__).parent.parent.parent.parent / "model" / "bge-large-zh-v1___5"
        if local_path.exists():
            model_name = str(local_path)
        else:
            model_name = "BAAI/bge-large-zh-v1.5"
        logger.info(f"加载 embedding 模型: {model_name}")
        _local_model = SentenceTransformer(model_name)
    return _local_model


class EmbeddingService:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.model = settings.embedding_model

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return await self._embed_local(texts)

    async def _embed_local(self, texts: list[str]) -> list[list[float]]:
        global _local_api_failed
        _local_api_failed = True
        model = _get_local_model()
        # sentence-transformers encode 是同步的，用 run_in_executor 避免阻塞
        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            lambda: model.encode(texts, normalize_embeddings=True).tolist()
        )
        return embeddings

    async def embed_single(self, text: str) -> list[float]:
        results = await self.embed([text])
        return results[0]

    async def embed_batched(self, texts: list[str], batch_size: int = 10) -> list[list[float]]:
        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            embeddings = await self.embed(batch)
            all_embeddings.extend(embeddings)
            if i + batch_size < len(texts):
                await asyncio.sleep(0.5)
        return all_embeddings
