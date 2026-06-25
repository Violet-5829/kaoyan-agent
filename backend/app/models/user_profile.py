from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.sqlite import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    exam_year: Mapped[str] = mapped_column(String(10), default="")
    target_school: Mapped[str] = mapped_column(String(200), default="")
    target_major: Mapped[str] = mapped_column(String(200), default="")
    subjects_json: Mapped[str] = mapped_column(Text, default="[]")
    current_level: Mapped[str] = mapped_column(Text, default="")
    daily_hours: Mapped[int] = mapped_column(Integer, default=0)
    weak_subjects_json: Mapped[str] = mapped_column(Text, default="[]")
    status: Mapped[str] = mapped_column(String(50), default="")
