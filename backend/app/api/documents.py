import uuid
import shutil
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.db.sqlite import get_db
from app.models.document import Document
from app.models.chunk import Chunk
from app.services.document_loader import DocumentLoader
from app.services.chunker import Chunker, ChunkResult
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore

logger = get_logger(__name__)
router = APIRouter(prefix="/api/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "md"}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    title: Optional[str] = Form(None),
    doc_type: Optional[str] = Form("其他"),
    subject: Optional[str] = Form(""),
    school: Optional[str] = Form(""),
    major: Optional[str] = Form(""),
    year: Optional[str] = Form(""),
    db: Session = Depends(get_db),
):
    ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"不支持的文件格式: .{ext}，支持: {', '.join(ALLOWED_EXTENSIONS)}")

    content = await file.read()
    file_size_mb = len(content) / (1024 * 1024)
    if file_size_mb > settings.max_file_size_mb:
        raise HTTPException(400, f"文件过大 ({file_size_mb:.1f}MB)，最大支持 {settings.max_file_size_mb}MB")

    doc_id = str(uuid.uuid4())
    user_dir = settings.raw_docs_dir / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    file_path = user_dir / f"{doc_id}.{ext}"
    file_path.write_bytes(content)

    doc = Document(
        id=doc_id,
        user_id=user_id,
        title=title or (file.filename.rsplit(".", 1)[0] if file.filename else "未命名"),
        file_name=file.filename or "unknown",
        file_type=ext,
        doc_type=doc_type or "其他",
        subject=subject or "",
        school=school or "",
        major=major or "",
        year=year or "",
        file_path=str(file_path),
        parse_status="pending",
    )
    db.add(doc)
    db.commit()

    try:
        await _process_document(doc, db, user_id)
    except Exception as e:
        logger.error(f"文档处理失败 {doc_id}: {e}")
        doc.parse_status = "failed"
        db.commit()
        raise HTTPException(500, f"文档解析失败: {e}")

    return {
        "doc_id": doc.id,
        "title": doc.title,
        "file_type": doc.file_type,
        "parse_status": doc.parse_status,
        "chunk_count": doc.chunk_count,
    }


@router.get("")
async def list_documents(
    user_id: str = Query(...),
    subject: Optional[str] = Query(None),
    doc_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Document).filter(Document.user_id == user_id)
    if subject:
        q = q.filter(Document.subject == subject)
    if doc_type:
        q = q.filter(Document.doc_type == doc_type)

    total = q.count()
    items = q.order_by(Document.upload_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [
            {
                "doc_id": d.id,
                "title": d.title,
                "file_name": d.file_name,
                "file_type": d.file_type,
                "doc_type": d.doc_type,
                "subject": d.subject,
                "school": d.school,
                "major": d.major,
                "year": d.year,
                "upload_time": d.upload_time.isoformat() if d.upload_time else None,
                "parse_status": d.parse_status,
                "chunk_count": d.chunk_count,
                "page_count": d.page_count,
            }
            for d in items
        ],
    }


@router.get("/{doc_id}")
async def get_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "文档不存在")
    return {
        "doc_id": doc.id,
        "user_id": doc.user_id,
        "title": doc.title,
        "file_name": doc.file_name,
        "file_type": doc.file_type,
        "doc_type": doc.doc_type,
        "subject": doc.subject,
        "school": doc.school,
        "major": doc.major,
        "year": doc.year,
        "source": doc.source,
        "upload_time": doc.upload_time.isoformat() if doc.upload_time else None,
        "parse_status": doc.parse_status,
        "chunk_count": doc.chunk_count,
        "page_count": doc.page_count,
    }


@router.patch("/{doc_id}")
async def update_document(
    doc_id: str,
    body: dict,
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "文档不存在")

    for field in ("title", "doc_type", "subject", "school", "major", "year"):
        if field in body:
            setattr(doc, field, body[field])
    db.commit()
    return {"doc_id": doc.id, "updated": True}


@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "文档不存在")

    vs = VectorStore()
    vs.delete_by_doc(doc_id)

    db.query(Chunk).filter(Chunk.doc_id == doc_id).delete()
    db.delete(doc)
    db.commit()

    if doc.file_path and Path(doc.file_path).exists():
        Path(doc.file_path).unlink()

    return {"deleted": True}


@router.post("/{doc_id}/reindex")
async def reindex_document(doc_id: str, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "文档不存在")

    vs = VectorStore()
    vs.delete_by_doc(doc_id)
    db.query(Chunk).filter(Chunk.doc_id == doc_id).delete()
    doc.chunk_count = 0
    doc.parse_status = "pending"
    db.commit()

    try:
        await _process_document(doc, db, doc.user_id)
    except Exception as e:
        doc.parse_status = "failed"
        db.commit()
        raise HTTPException(500, f"重新索引失败: {e}")

    return {"doc_id": doc.id, "parse_status": doc.parse_status, "chunk_count": doc.chunk_count}


async def _process_document(doc: Document, db: Session, user_id: str):
    doc.parse_status = "processing"
    db.commit()

    loader = DocumentLoader()
    text, page_count = await loader.load(doc.file_path, doc.file_type)
    doc.page_count = page_count

    chunker = Chunker()
    chunks: list[ChunkResult] = chunker.chunk(text, doc.doc_type)

    if not chunks:
        raise ValueError("文档解析后没有有效内容")

    embed_service = EmbeddingService()
    chunk_texts = [c.content for c in chunks]
    embeddings = await embed_service.embed_batched(chunk_texts)

    vs = VectorStore()
    chunk_dicts = [
        {
            "content": c.content,
            "page": c.page,
            "section": c.section,
            "doc_type": doc.doc_type,
        }
        for c in chunks
    ]
    chroma_ids = vs.add_chunks(chunk_dicts, embeddings, user_id, doc.id)

    for i, chunk in enumerate(chunks):
        db.add(Chunk(
            doc_id=doc.id,
            user_id=user_id,
            content=chunk.content,
            page=chunk.page,
            section=chunk.section or "",
            token_count=chunk.token_count,
            metadata_json=str(chunk.metadata),
            chroma_id=chroma_ids[i] if i < len(chroma_ids) else "",
        ))

    doc.parse_status = "completed"
    doc.chunk_count = len(chunks)
    db.commit()
    logger.info(f"文档处理完成 {doc.id}: {len(chunks)} chunks")
