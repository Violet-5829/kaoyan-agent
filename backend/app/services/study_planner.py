from datetime import datetime, timezone
from openai import OpenAI
from app.core.config import settings
from app.services.prompt_loader import PromptLoader
from app.core.logging import get_logger

logger = get_logger(__name__)


class StudyPlanner:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
        self.prompt_loader = PromptLoader()

    async def generate(self, user_profile: dict) -> dict:
        exam_year = user_profile.get("exam_year", "")
        time_left = self._estimate_time_left(exam_year)

        variables = {
            "exam_year": exam_year,
            "major": user_profile.get("target_major", "未指定"),
            "school": user_profile.get("target_school", "未指定"),
            "subjects": ", ".join(user_profile.get("subjects", ["未指定"])),
            "current_level": user_profile.get("current_level", "未填写"),
            "daily_hours": str(user_profile.get("daily_hours", 0)),
            "time_left": time_left,
            "weak_subjects": ", ".join(user_profile.get("weak_subjects", ["未指定"])),
        }

        system_prompt = self.prompt_loader.render("study_plan_prompt.md", variables)

        response = self.client.chat.completions.create(
            model=settings.chat_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"请根据上述信息为我制定考研复习计划。"},
            ],
            temperature=0.7,
            max_tokens=4096,
        )

        return {
            "content": response.choices[0].message.content,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "profile_snapshot": user_profile,
        }

    def _estimate_time_left(self, exam_year: str) -> str:
        now = datetime.now(timezone.utc)
        try:
            year = int(exam_year)
            exam_date = datetime(year, 12, 20)
            days_left = (exam_date - now.replace(tzinfo=None)).days
            if days_left < 0:
                return "考试年份已过，请确认目标年份"
            months = days_left // 30
            if months > 12:
                return f"约{months}个月（{days_left}天），时间充裕"
            elif months > 6:
                return f"约{months}个月（{days_left}天），处于基础强化阶段"
            elif months > 3:
                return f"约{months}个月（{days_left}天），处于冲刺阶段"
            else:
                return f"约{months}个月（{days_left}天），时间非常紧迫"
        except ValueError:
            return "无法估计（请提供正确考试年份）"
