import re
from pathlib import Path
from app.core.logging import get_logger

logger = get_logger(__name__)


class DocumentLoader:
    async def load(self, file_path: str, file_type: str) -> tuple[str, int]:
        if file_type == "pdf":
            return self._load_pdf(file_path)
        elif file_type == "docx":
            return self._load_docx(file_path)
        elif file_type in ("txt", "md"):
            return self._load_text(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")

    def _load_pdf(self, file_path: str) -> tuple[str, int]:
        try:
            from pypdf import PdfReader
            reader = PdfReader(file_path)

            if reader.is_encrypted:
                raise ValueError("PDF 文件已加密，无法解析。请先解密后再上传。")

            pages_text = []
            empty_pages = 0
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                cleaned = self._clean_text(text)
                if cleaned.strip():
                    pages_text.append(f"[第{i+1}页]\n{cleaned}")
                else:
                    empty_pages += 1

            total = len(reader.pages)
            if not pages_text:
                if empty_pages == total:
                    raise ValueError(
                        f"PDF 共 {total} 页，全部无法提取文字。"
                        "该 PDF 可能是扫描版（图片格式）或包含特殊字体编码。"
                        "建议：使用 OCR 工具转换后再上传，或将内容另存为 TXT/Markdown 格式。"
                    )
                raise ValueError("PDF 解析后没有有效文字内容")

            logger.info(f"PDF 解析完成: {len(pages_text)}/{total} 页有效, {empty_pages} 页为空")
            full_text = "\n\n".join(pages_text)
            return full_text, total
        except Exception as e:
            logger.error(f"PDF 解析失败: {e}")
            raise ValueError(f"PDF 解析失败: {e}")

    def _load_docx(self, file_path: str) -> tuple[str, int]:
        try:
            from docx import Document as DocxDocument
            doc = DocxDocument(file_path)
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())
            full_text = "\n\n".join(paragraphs)
            cleaned = self._clean_text(full_text)
            page_estimate = max(1, len(cleaned) // 3000)
            return cleaned, page_estimate
        except Exception as e:
            logger.error(f"DOCX 解析失败: {e}")
            raise ValueError(f"DOCX 解析失败: {e}")

    def _load_text(self, file_path: str) -> tuple[str, int]:
        for encoding in ("utf-8", "gb2312", "gbk", "latin-1"):
            try:
                text = Path(file_path).read_text(encoding=encoding)
                cleaned = self._clean_text(text)
                page_estimate = max(1, len(cleaned) // 3000)
                return cleaned, page_estimate
            except (UnicodeDecodeError, UnicodeError):
                continue
        raise ValueError("文本文件编码识别失败，请转换为 UTF-8 后重试")

    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                cleaned_lines.append('')
                continue
            if re.match(r'^[-_=]{3,}$', stripped):
                continue
            cleaned_lines.append(stripped)
        text = '\n'.join(cleaned_lines)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
