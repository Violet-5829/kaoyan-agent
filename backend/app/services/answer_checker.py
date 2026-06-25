import json
import re
from openai import OpenAI
from app.core.config import settings
from app.services.prompt_loader import PromptLoader
from app.core.logging import get_logger

logger = get_logger(__name__)


class AnswerChecker:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.prompt_loader = PromptLoader()

    async def check(self, query: str, answer: str, intent: str) -> dict:
        if intent not in ("A", "B", "H"):
            return {"pass": True, "issues": [], "rewrite_suggestions": []}

        try:
            system_prompt = self.prompt_loader.load("answer_checker.md")
            user_content = f"用户问题：{query}\n\n待检查回答：\n{answer}"
            response = self.client.chat.completions.create(
                model=settings.chat_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.1,
                max_tokens=500,
            )
            content = response.choices[0].message.content
            return self._parse_json(content)
        except Exception as e:
            logger.error(f"回答检查失败: {e}")
            return {"pass": True, "issues": [], "rewrite_suggestions": []}

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {"pass": True, "issues": [], "rewrite_suggestions": []}
