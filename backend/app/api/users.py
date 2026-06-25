from fastapi import APIRouter, HTTPException, Query
from app.services.memory_service import MemoryService
from app.services.subject_qa import SubjectQAService
from app.services.school_selector import SchoolSelector
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["users"])

memory_service = MemoryService()
subject_qa = SubjectQAService()
school_selector = SchoolSelector()


@router.get("/profile")
async def get_profile(user_id: str = Query(...)):
    profile = await memory_service.get_profile(user_id)
    if not profile:
        return {
            "user_id": user_id,
            "exam_year": "",
            "target_school": "",
            "target_major": "",
            "subjects": [],
            "current_level": "",
            "daily_hours": 0,
            "weak_subjects": [],
            "status": "",
        }
    return profile


@router.patch("/profile")
async def update_profile(body: dict):
    user_id = body.get("user_id", "")
    if not user_id:
        raise HTTPException(400, "user_id 为必填项")
    profile = await memory_service.update_profile(user_id, body)
    return profile


@router.delete("/profile/memory")
async def clear_memory(user_id: str = Query(...)):
    await memory_service.delete_profile(user_id)
    return {"cleared": True}


@router.post("/subject-qa")
async def subject_qa_endpoint(body: dict):
    query = body.get("query", "")
    user_id = body.get("user_id", "")
    subject = body.get("subject")

    if not query:
        raise HTTPException(400, "query 为必填项")

    profile = await memory_service.get_profile(user_id) if user_id else None
    answer = await subject_qa.answer(query, subject=subject, context=profile)
    return {"answer": answer, "subject": subject}


@router.post("/school-select")
async def school_select_endpoint(body: dict):
    user_id = body.get("user_id", "")
    candidates = body.get("candidates", [])

    if not user_id:
        raise HTTPException(400, "user_id 为必填项")

    profile = await memory_service.get_profile(user_id)
    if not profile:
        raise HTTPException(404, "请先在个人中心完善备考画像")

    analysis = await school_selector.analyze(profile, candidates)
    return {"analysis": analysis}
