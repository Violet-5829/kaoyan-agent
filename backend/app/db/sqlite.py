from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

engine = create_engine(
    f"sqlite:///{settings.metadata_db_path}",
    connect_args={"check_same_thread": False},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from app.models.document import Document  # noqa
    from app.models.chunk import Chunk  # noqa
    from app.models.conversation import Conversation, Message  # noqa
    from app.models.user_profile import UserProfile  # noqa
    from app.models.plan import Plan  # noqa
    Base.metadata.create_all(bind=engine)
