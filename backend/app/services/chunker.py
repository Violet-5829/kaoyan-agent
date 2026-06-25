import re
from dataclasses import dataclass, field
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ChunkResult:
    content: str
    page: int = 0
    section: str = ""
    token_count: int = 0
    metadata: dict = field(default_factory=dict)


class Chunker:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

    def chunk(self, text: str, doc_type: str = "其他") -> list[ChunkResult]:
        if doc_type in ("招生简章", "专业目录"):
            self.chunk_size = 800

        sections = self._split_by_sections(text)
        chunks = []

        for section in sections:
            section_title = section["title"]
            section_text = section["text"]
            current_page = section.get("page", 0)

            if len(section_text) <= self.chunk_size:
                if section_text.strip():
                    chunks.append(ChunkResult(
                        content=section_text,
                        page=current_page,
                        section=section_title,
                        token_count=self._estimate_tokens(section_text),
                        metadata={"section": section_title, "page": current_page},
                    ))
            else:
                sub_chunks = self._split_long_text(section_text)
                for sc in sub_chunks:
                    if sc.strip():
                        chunks.append(ChunkResult(
                            content=sc,
                            page=current_page,
                            section=section_title,
                            token_count=self._estimate_tokens(sc),
                            metadata={"section": section_title, "page": current_page},
                        ))

        if len(chunks) > settings.max_chunks_per_doc:
            logger.warning(f"chunk 数量 {len(chunks)} 超过上限，截断")
            chunks = chunks[:settings.max_chunks_per_doc]

        return chunks

    def _split_by_sections(self, text: str) -> list[dict]:
        section_patterns = [
            r'(?:第[一二三四五六七八九十\d]+[章节篇]|第\s*\d+\s*[章节篇]).*?(?:\n|$)',
            r'^[一二三四五六七八九十]、.*?(?:\n|$)',
            r'^\d+[\.\、\)]\s+.+?(?:\n|$)',
            r'^[（(][一二三四五六七八九十\d]+[）)].*?(?:\n|$)',
        ]

        combined = "|".join(f"({p})" for p in section_patterns)
        parts = re.split(combined, text, flags=re.MULTILINE)

        sections = []
        current_title = "正文"
        current_text = []
        current_page = 0

        for part in parts:
            if not part:
                continue
            part = part.strip()
            if not part:
                continue

            page_match = re.match(r'\[第(\d+)页\]', part)
            if page_match:
                current_page = int(page_match.group(1))
                continue

            is_heading = False
            for p in section_patterns:
                if re.match(p, part.strip(), re.MULTILINE):
                    if current_text:
                        sections.append({
                            "title": current_title,
                            "text": "\n".join(current_text),
                            "page": current_page,
                        })
                    current_title = part.strip()
                    current_text = []
                    is_heading = True
                    break

            if not is_heading:
                current_text.append(part)

        if current_text:
            sections.append({
                "title": current_title,
                "text": "\n".join(current_text),
                "page": current_page,
            })

        if not sections:
            sections = [{"title": "正文", "text": text, "page": 0}]

        return sections

    def _split_long_text(self, text: str) -> list[str]:
        chunks = []
        sentences = re.split(r'(?<=[。！？\!\?])\s*', text)
        current = ""
        for sent in sentences:
            if len(current) + len(sent) <= self.chunk_size:
                current += sent
            else:
                if current:
                    chunks.append(current.strip())
                if len(sent) > self.chunk_size:
                    for i in range(0, len(sent), self.chunk_size - self.chunk_overlap):
                        chunks.append(sent[i:i + self.chunk_size].strip())
                    current = ""
                else:
                    current = sent
        if current.strip():
            chunks.append(current.strip())
        return chunks

    def _estimate_tokens(self, text: str) -> int:
        chinese_chars = len(re.findall(r'[一-鿿]', text))
        other_chars = len(text) - chinese_chars
        return chinese_chars // 2 + other_chars // 4
