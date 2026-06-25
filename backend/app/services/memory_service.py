import json
from sqlalchemy.orm import Session
from app.db.sqlite import SessionLocal
from app.models.user_profile import UserProfile
from app.core.logging import get_logger

logger = get_logger(__name__)


class MemoryService:
    async def get_profile(self, user_id: str) -> dict | None:
        db = SessionLocal()
        try:
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            if not profile:
                return None
            return {
                "user_id": profile.user_id,
                "exam_year": profile.exam_year,
                "target_school": profile.target_school,
                "target_major": profile.target_major,
                "subjects": json.loads(profile.subjects_json) if profile.subjects_json else [],
                "current_level": profile.current_level,
                "daily_hours": profile.daily_hours,
                "weak_subjects": json.loads(profile.weak_subjects_json) if profile.weak_subjects_json else [],
                "status": profile.status,
            }
        finally:
            db.close()

    async def update_profile(self, user_id: str, data: dict) -> dict:
        db = SessionLocal()
        try:
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            if not profile:
                profile = UserProfile(user_id=user_id)
                db.add(profile)

            if "exam_year" in data:
                profile.exam_year = data["exam_year"]
            if "target_school" in data:
                profile.target_school = data["target_school"]
            if "target_major" in data:
                profile.target_major = data["target_major"]
            if "subjects" in data:
                profile.subjects_json = json.dumps(data["subjects"], ensure_ascii=False)
            if "current_level" in data:
                profile.current_level = data["current_level"]
            if "daily_hours" in data:
                profile.daily_hours = data["daily_hours"]
            if "weak_subjects" in data:
                profile.weak_subjects_json = json.dumps(data["weak_subjects"], ensure_ascii=False)
            if "status" in data:
                profile.status = data["status"]

            db.commit()
            db.refresh(profile)

            return {
                "user_id": profile.user_id,
                "exam_year": profile.exam_year,
                "target_school": profile.target_school,
                "target_major": profile.target_major,
                "subjects": json.loads(profile.subjects_json) if profile.subjects_json else [],
                "current_level": profile.current_level,
                "daily_hours": profile.daily_hours,
                "weak_subjects": json.loads(profile.weak_subjects_json) if profile.weak_subjects_json else [],
                "status": profile.status,
            }
        finally:
            db.close()

    async def delete_profile(self, user_id: str) -> None:
        db = SessionLocal()
        try:
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            if profile:
                db.delete(profile)
                db.commit()
        finally:
            db.close()
