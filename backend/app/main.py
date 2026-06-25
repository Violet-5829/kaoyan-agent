from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.sqlite import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    settings.raw_docs_dir.mkdir(parents=True, exist_ok=True)
    settings.parsed_docs_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_db_dir.mkdir(parents=True, exist_ok=True)
    init_db()
    yield


app = FastAPI(
    title="考研问答助手 API",
    description="考研问答 Agent 后端服务",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "0.1.0"}


from app.api.documents import router as documents_router
from app.api.chat import router as chat_router
from app.api.plans import router as plans_router
from app.api.users import router as users_router

app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(plans_router)
app.include_router(users_router)
