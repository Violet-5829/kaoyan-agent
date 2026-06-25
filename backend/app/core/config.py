from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/"
    chat_model: str = "deepseek-v4-pro"
    embedding_model: str = "deepseek-v4-flash"

    storage_dir: Path = Path(__file__).parent.parent.parent.parent / "storage"
    raw_docs_dir: Path = storage_dir / "raw_docs"
    parsed_docs_dir: Path = storage_dir / "parsed_docs"
    vector_db_dir: Path = storage_dir / "vector_db"
    metadata_db_path: str = str(storage_dir / "metadata.db")
    prompts_dir: Path = Path(__file__).parent.parent.parent.parent / "prompts"

    max_file_size_mb: int = 10
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_chunks_per_doc: int = 500
    retrieval_top_k: int = 5

    model_config = {
        "env_file": str(Path(__file__).parent.parent.parent.parent / ".env"),
        "env_file_encoding": "utf-8",
    }


settings = Settings()
