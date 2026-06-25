import json
import re
from openai import OpenAI
from app.core.config import settings
from app.services.prompt_loader import PromptLoader
from app.core.logging import get_logger

logger = get_logger(__name__)


class IntentResult:
    def __init__(self, data: dict):
        self.intent = data.get("intent", "I")
        self.need_document_retrieval = data.get("need_document_retrieval", False)
        self.need_user_profile = data.get("need_user_profile", False)
        self.need_clarification = data.get("need_clarification", False)
        self.clarification_questions = data.get("clarification_questions", [])
        self.risk_level = data.get("risk_level", "low")
        self.reason = data.get("reason", "")


class IntentClassifier:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.prompt_loader = PromptLoader()

    async def classify(self, query: str) -> IntentResult:
        quick = self._quick_rules(query)
        if quick:
            return quick

        try:
            system_prompt = self.prompt_loader.load("intent_classifier.md")
            response = self.client.chat.completions.create(
                model=settings.chat_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query},
                ],
                temperature=0.1,
                max_tokens=300,
            )
            content = response.choices[0].message.content
            data = self._parse_json(content)
            return IntentResult(data)
        except Exception as e:
            logger.error(f"意图分类失败: {e}")
            return IntentResult({"intent": "I", "reason": f"分类失败: {e}"})

    def _quick_rules(self, query: str) -> IntentResult | None:
        doc_keywords = ["根据我上传", "上传的文档", "这份文档", "这份资料", "我的笔记里", "我上传的", "文档里"]
        if any(kw in query for kw in doc_keywords):
            return IntentResult({
                "intent": "H",
                "need_document_retrieval": True,
                "need_user_profile": False,
                "need_clarification": False,
                "risk_level": "low",
                "reason": "用户明确要求基于上传文档回答",
            })

        plan_keywords = ["学习计划", "复习计划", "备考计划", "怎么规划", "如何安排时间", "每日时间", "作息"]
        if any(kw in query for kw in plan_keywords):
            return IntentResult({
                "intent": "C",
                "need_document_retrieval": False,
                "need_user_profile": True,
                "need_clarification": False,
                "risk_level": "low",
                "reason": "用户询问学习规划",
            })

        school_keywords = ["择校", "选学校", "哪个学校", "院校推荐", "报录比", "分数线", "招生人数", "录取"]
        if any(kw in query for kw in school_keywords):
            return IntentResult({
                "intent": "B",
                "need_document_retrieval": True,
                "need_user_profile": False,
                "risk_level": "high",
                "reason": "涉及院校数据，属于高风险问题",
            })

        return None

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {"intent": "I", "reason": "JSON 解析失败"}
