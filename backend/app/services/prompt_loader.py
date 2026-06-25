from pathlib import Path
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class PromptLoader:
    def __init__(self):
        self.cache: dict[str, str] = {}

    def load(self, name: str) -> str:
        if name in self.cache:
            return self.cache[name]

        file_path = settings.prompts_dir / name
        if file_path.exists():
            content = file_path.read_text(encoding="utf-8")
            self.cache[name] = content
            return content

        logger.warning(f"Prompt 文件不存在: {file_path}")
        return ""

    def render(self, name: str, variables: dict[str, str] = None) -> str:
        template = self.load(name)
        if variables:
            for key, value in variables.items():
                template = template.replace(f"{{{{{key}}}}}", str(value))
        return template
