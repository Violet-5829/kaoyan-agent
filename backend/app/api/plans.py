import json
from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from app.db.sqlite import SessionLocal
from app.models.plan import Plan
from app.services.memory_service import MemoryService
from app.services.study_planner import StudyPlanner
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/plans", tags=["plans"])

memory_service = MemoryService()
study_planner = StudyPlanner()


def _plan_to_dict(plan: Plan) -> dict:
    return {
        "id": plan.id,
        "content": plan.content,
        "created_at": plan.created_at.isoformat() if plan.created_at else None,
    }


@router.post("/generate")
async def generate_plan(body: dict):
    user_id = body.get("user_id", "")
    if not user_id:
        raise HTTPException(400, "user_id 为必填项")

    profile_data = {k: v for k, v in body.items() if k != "user_id"}
    profile_data["user_id"] = user_id

    if not profile_data.get("exam_year"):
        existing = await memory_service.get_profile(user_id)
        if existing:
            profile_data = existing

    await memory_service.update_profile(user_id, profile_data)
    profile = await memory_service.get_profile(user_id)
    plan = await study_planner.generate(profile)

    # 持久化保存规划
    db = SessionLocal()
    try:
        plan_record = Plan(
            user_id=user_id,
            content=plan["content"],
            profile_snapshot=json.dumps(profile, ensure_ascii=False),
        )
        db.add(plan_record)
        db.commit()
        plan_id = plan_record.id
    finally:
        db.close()

    return {
        "plan_id": plan_id,
        "content": plan["content"],
        "generated_at": plan["generated_at"],
    }


@router.get("")
async def list_plans(user_id: str):
    db = SessionLocal()
    try:
        records = (
            db.query(Plan)
            .filter(Plan.user_id == user_id)
            .order_by(Plan.created_at.desc())
            .all()
        )
        return {
            "total": len(records),
            "items": [_plan_to_dict(r) for r in records],
        }
    finally:
        db.close()


@router.get("/{plan_id}")
async def get_plan(plan_id: str):
    db = SessionLocal()
    try:
        plan = db.query(Plan).filter(Plan.id == plan_id).first()
        if not plan:
            raise HTTPException(404, "规划不存在")
        return _plan_to_dict(plan)
    finally:
        db.close()


@router.get("/current")
async def get_current_plan(user_id: str):
    db = SessionLocal()
    try:
        latest = (
            db.query(Plan)
            .filter(Plan.user_id == user_id)
            .order_by(Plan.created_at.desc())
            .first()
        )
        if not latest:
            return {
                "content": "",
                "generated_at": None,
            }
        return {
            "id": latest.id,
            "content": latest.content,
            "generated_at": latest.created_at.isoformat() if latest.created_at else None,
        }
    finally:
        db.close()


@router.patch("/current")
async def update_plan(body: dict):
    user_id = body.get("user_id", "")
    if not user_id:
        raise HTTPException(400, "user_id 为必填项")

    profile = await memory_service.get_profile(user_id)
    if not profile:
        raise HTTPException(404, "请先完善个人画像")

    for key in ("daily_hours", "exam_year", "status", "current_level", "weak_subjects", "subjects"):
        if key in body:
            profile[key] = body[key]

    await memory_service.update_profile(user_id, profile)
    plan = await study_planner.generate(profile)

    db = SessionLocal()
    try:
        plan_record = Plan(
            user_id=user_id,
            content=plan["content"],
            profile_snapshot=json.dumps(profile, ensure_ascii=False),
        )
        db.add(plan_record)
        db.commit()
        plan_id = plan_record.id
    finally:
        db.close()

    return {
        "plan_id": plan_id,
        "content": plan["content"],
        "generated_at": plan["generated_at"],
    }
