import json
from openai import OpenAI
from app.core.config import settings
from app.services.prompt_loader import PromptLoader
from app.core.logging import get_logger

logger = get_logger(__name__)


class SchoolSelector:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.prompt_loader = PromptLoader()

    async def analyze(self, user_profile: dict, candidates: list[dict] = None) -> str:
        variables = {
            "user_profile": json.dumps(user_profile, ensure_ascii=False, indent=2),
            "school_candidates": json.dumps(candidates or [], ensure_ascii=False, indent=2),
        }

        system_prompt = self.prompt_loader.render("school_selection_prompt.md", variables)

        response = self.client.chat.completions.create(
            model=settings.chat_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "请帮我分析目标院校和专业选择。"},
            ],
            temperature=0.7,
            max_tokens=4096,
        )

        return response.choices[0].message.content
