import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.db.sqlite import get_db, SessionLocal
from app.models.conversation import Conversation, Message
from app.services.agent_service import AgentService

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])

agent_service = AgentService()


def _get_or_create_conversation(user_id: str, conversation_id: str | None, mode: str, query: str) -> str:
    """获取已有对话或创建新对话，返回 conversation_id"""
    db = SessionLocal()
    try:
        if conversation_id:
            conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
            if conv:
                conv.updated_at = datetime.now(timezone.utc)
                db.commit()
                return conversation_id

        title = query[:40] + ("..." if len(query) > 40 else "")
        conv = Conversation(
            id=str(uuid.uuid4()),
            user_id=user_id,
            title=title,
            mode=mode,
        )
        db.add(conv)
        db.commit()
        return conv.id
    finally:
        db.close()


def _save_message(conversation_id: str, role: str, content: str, sources: list | None = None):
    if not content:
        return
    db = SessionLocal()
    try:
        msg = Message(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources_json=json.dumps(sources or [], ensure_ascii=False),
        )
        db.add(msg)
        db.commit()
        conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if conv:
            conv.updated_at = datetime.now(timezone.utc)
            db.commit()
    except Exception as e:
        logger.error(f"保存消息失败: {e}")
    finally:
        db.close()


def _load_history(conversation_id: str, limit: int = 20) -> list[dict]:
    db = SessionLocal()
    try:
        msgs = (
            db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )
        msgs.reverse()
        return [
            {"role": m.role, "content": m.content}
            for m in msgs
        ]
    finally:
        db.close()


@router.post("/chat")
async def chat(body: dict):
    query = body.get("query", "")
    user_id = body.get("user_id", "")
    mode = body.get("mode", "auto")
    doc_ids = body.get("doc_ids")
    conversation_id = body.get("conversation_id")

    if not query or not user_id:
        raise HTTPException(400, "query 和 user_id 为必填项")

    conversation_id = _get_or_create_conversation(user_id, conversation_id, mode, query)
    _save_message(conversation_id, "user", query)
    history = _load_history(conversation_id)

    result = await agent_service.answer(
        query=query,
        user_id=user_id,
        history=history,
        mode=mode,
        doc_ids=doc_ids,
    )

    _save_message(conversation_id, "assistant", result["answer"], result.get("sources", []))

    return {
        "conversation_id": conversation_id,
        "answer": result["answer"],
        "sources": result["sources"],
        "mode_used": result["mode_used"],
        "risk_notes": result.get("risk_notes", []),
    }


@router.post("/chat/stream")
async def chat_stream(body: dict):
    query = body.get("query", "")
    user_id = body.get("user_id", "")
    mode = body.get("mode", "auto")
    doc_ids = body.get("doc_ids")
    conversation_id = body.get("conversation_id")

    if not query or not user_id:
        raise HTTPException(400, "query 和 user_id 为必填项")

    conversation_id = _get_or_create_conversation(user_id, conversation_id, mode, query)
    _save_message(conversation_id, "user", query)
    history = _load_history(conversation_id)

    full_answer = ""
    sources = []

    async def stream_with_save():
        nonlocal full_answer, sources
        try:
            async for event in agent_service.answer_stream(
                query=query,
                user_id=user_id,
                history=history,
                mode=mode,
                doc_ids=doc_ids,
            ):
                yield event
                if not event.startswith("data: "):
                    continue
                try:
                    data = json.loads(event[6:].strip())
                    t = data.get("type")
                    if t == "delta":
                        full_answer += data.get("content", "")
                    elif t == "sources":
                        sources = data.get("sources", [])
                except (json.JSONDecodeError, KeyError):
                    pass
        except Exception as e:
            logger.error(f"流式生成异常: {e}")
        finally:
            _save_message(conversation_id, "assistant", full_answer, sources)

    return StreamingResponse(
        stream_with_save(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/conversations")
async def list_conversations(
    user_id: str = Query(...),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Conversation).filter(Conversation.user_id == user_id)
    total = q.count()
    items = q.order_by(Conversation.updated_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "total": total,
        "items": [
            {
                "id": c.id,
                "title": c.title,
                "mode": c.mode,
                "created_at": c.created_at.isoformat() if c.created_at else None,
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in items
        ],
    }


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "对话不存在")

    messages = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at).all()

    return {
        "id": conv.id,
        "title": conv.title,
        "mode": conv.mode,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "sources": json.loads(m.sources_json) if m.sources_json else [],
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ],
    }


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(404, "对话不存在")
    db.query(Message).filter(Message.conversation_id == conversation_id).delete()
    db.delete(conv)
    db.commit()
    return {"deleted": True}
