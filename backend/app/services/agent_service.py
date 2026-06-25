import json
import asyncio
from openai import OpenAI
from app.core.config import settings
from app.core.logging import get_logger
from app.services.prompt_loader import PromptLoader
from app.services.vector_store import VectorStore
from app.services.embedding_service import EmbeddingService
from app.services.retriever import Retriever
from app.services.intent_classifier import IntentClassifier, IntentResult
from app.services.answer_checker import AnswerChecker
from app.services.memory_service import MemoryService

logger = get_logger(__name__)


class AgentService:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.prompt_loader = PromptLoader()
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.retriever = Retriever(self.vector_store, self.embedding_service)
        self.intent_classifier = IntentClassifier()
        self.answer_checker = AnswerChecker()
        self.memory_service = MemoryService()

    async def answer(
        self,
        query: str,
        user_id: str,
        conversation_id: str = None,
        history: list[dict] = None,
        mode: str = "auto",
        doc_ids: list[str] = None,
    ) -> dict:
        if mode == "auto":
            intent_result = await self.intent_classifier.classify(query)
        else:
            intent_result = self._mode_to_intent(mode)

        retrieved_chunks = []
        if intent_result.need_document_retrieval:
            retrieved_chunks = await self.retriever.retrieve_for_qa(
                query, user_id, doc_ids=doc_ids
            )

        user_profile = None
        if intent_result.need_user_profile:
            user_profile = await self.memory_service.get_profile(user_id)

        system_prompt = self.prompt_loader.load("system_prompt.md")

        context_parts = []
        if retrieved_chunks:
            context_parts.append("=== 检索到的文档片段 ===")
            for i, chunk in enumerate(retrieved_chunks):
                meta = chunk.get("metadata", {})
                context_parts.append(
                    f"[片段{i+1}] 来源: {meta.get('section', '未知')} 第{meta.get('page', '?')}页\n"
                    f"{chunk['content']}"
                )
            context_parts.append("=== 文档片段结束 ===")

        user_prompt = self._build_user_prompt(query, intent_result, user_profile, doc_ids)
        if context_parts:
            user_prompt = "\n\n".join(context_parts) + "\n\n" + user_prompt

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            for h in history[-20:]:
                messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": user_prompt})

        response = self.client.chat.completions.create(
            model=settings.chat_model,
            messages=messages,
            temperature=0.7,
            max_tokens=4096,
        )
        answer_text = response.choices[0].message.content

        sources = []
        for chunk in retrieved_chunks:
            meta = chunk.get("metadata", {})
            sources.append({
                "chunk_id": chunk.get("id", ""),
                "doc_id": meta.get("doc_id", ""),
                "page": meta.get("page", 0),
                "section": meta.get("section", ""),
                "content": chunk.get("content", "")[:300],
                "relevance": round(1.0 - chunk.get("_score", 0), 2),
            })

        check_result = await self.answer_checker.check(query, answer_text, intent_result.intent)
        risk_notes = []
        if not check_result.get("pass", True):
            risk_notes = check_result.get("issues", [])

        return {
            "answer": answer_text,
            "sources": sources,
            "mode_used": self._intent_to_mode(intent_result.intent),
            "risk_notes": risk_notes,
            "intent": intent_result.intent,
        }

    async def answer_stream(self, query: str, user_id: str, conversation_id: str = None,
                            history: list[dict] = None, mode: str = "auto", doc_ids: list[str] = None):
        if mode == "auto":
            intent_result = await self.intent_classifier.classify(query)
        else:
            intent_result = self._mode_to_intent(mode)

        retrieved_chunks = []
        if intent_result.need_document_retrieval:
            retrieved_chunks = await self.retriever.retrieve_for_qa(
                query, user_id, doc_ids=doc_ids
            )

        user_profile = None
        if intent_result.need_user_profile:
            user_profile = await self.memory_service.get_profile(user_id)

        system_prompt = self.prompt_loader.load("system_prompt.md")

        context_parts = []
        if retrieved_chunks:
            context_parts.append("=== 检索到的文档片段 ===")
            for i, chunk in enumerate(retrieved_chunks):
                meta = chunk.get("metadata", {})
                context_parts.append(
                    f"[片段{i+1}] 来源: {meta.get('section', '未知')} 第{meta.get('page', '?')}页\n"
                    f"{chunk['content']}"
                )
            context_parts.append("=== 文档片段结束 ===")

        user_prompt = self._build_user_prompt(query, intent_result, user_profile, doc_ids)
        if context_parts:
            user_prompt = "\n\n".join(context_parts) + "\n\n" + user_prompt

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            for h in history[-20:]:
                messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": user_prompt})

        stream = self.client.chat.completions.create(
            model=settings.chat_model,
            messages=messages,
            temperature=0.7,
            max_tokens=4096,
            stream=True,
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                yield f"data: {json.dumps({'type': 'delta', 'content': content}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0)

        sources = []
        for chunk_data in retrieved_chunks:
            meta = chunk_data.get("metadata", {})
            sources.append({
                "chunk_id": chunk_data.get("id", ""),
                "doc_id": meta.get("doc_id", ""),
                "page": meta.get("page", 0),
                "section": meta.get("section", ""),
                "content": chunk_data.get("content", "")[:300],
                "relevance": round(1.0 - chunk_data.get("_score", 0), 2),
            })

        yield f"data: {json.dumps({'type': 'sources', 'sources': sources}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'type': 'done', 'mode_used': self._intent_to_mode(intent_result.intent), 'intent': intent_result.intent}, ensure_ascii=False)}\n\n"

    def _build_user_prompt(self, query: str, intent: IntentResult, profile, doc_ids: list[str] = None) -> str:
        parts = [f"用户问题：{query}"]
        parts.append(f"问题类型：{intent.intent} ({intent.reason})")
        if doc_ids:
            parts.append(f"用户选择的文档范围：{doc_ids}")
        if profile:
            parts.append(f"用户画像：{json.dumps(profile, ensure_ascii=False)}")
        if intent.risk_level == "high":
            parts.append("注意：这是高风险问题，请谨慎回答，不确定的信息必须明确说明。")
        return "\n".join(parts)

    def _mode_to_intent(self, mode: str) -> IntentResult:
        mapping = {
            "doc_qa": {"intent": "H", "need_document_retrieval": True},
            "study_plan": {"intent": "C", "need_user_profile": True},
            "school_select": {"intent": "B", "need_document_retrieval": True, "risk_level": "high"},
            "general": {"intent": "I"},
        }
        data = mapping.get(mode, {"intent": "I"})
        return IntentResult(data)

    def _intent_to_mode(self, intent: str) -> str:
        mapping = {"H": "doc_qa", "C": "study_plan", "B": "school_select", "D": "general", "E": "general"}
        return mapping.get(intent, "general")
