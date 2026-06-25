import json
import re
from openai import OpenAI
from app.core.config import settings
from app.services.prompt_loader import PromptLoader
from app.core.logging import get_logger

logger = get_logger(__name__)


class SubjectQAService:
    SUBJECT_PROMPTS = {
        "math": "math_tutor_prompt.md",
        "english": "english_tutor_prompt.md",
        "politics": "politics_tutor_prompt.md",
        "professional": "professional_course_prompt.md",
    }

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.prompt_loader = PromptLoader()

    async def classify_subject(self, query: str) -> str:
        try:
            system_prompt = self.prompt_loader.load("subject_router_prompt.md")
            response = self.client.chat.completions.create(
                model=settings.chat_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query},
                ],
                temperature=0.1,
                max_tokens=200,
            )
            content = response.choices[0].message.content
            data = self._parse_json(content)
            subject = data.get("subject", "D")
            subject_map = {"A": "math", "B": "english", "C": "politics", "D": "professional"}
            return subject_map.get(subject, "professional")
        except Exception as e:
            logger.error(f"科目分类失败: {e}")
            return "professional"

    async def answer(self, query: str, subject: str = None, context: dict = None) -> str:
        if not subject:
            subject = await self.classify_subject(query)

        prompt_file = self.SUBJECT_PROMPTS.get(subject, self.SUBJECT_PROMPTS["professional"])
        system_prompt = self.prompt_loader.load(prompt_file)

        user_prompt = query
        if context:
            user_prompt = f"用户画像：{json.dumps(context, ensure_ascii=False)}\n\n用户问题：{query}"

        response = self.client.chat.completions.create(
            model=settings.chat_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=4096,
        )

        return response.choices[0].message.content

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {"subject": "D"}
