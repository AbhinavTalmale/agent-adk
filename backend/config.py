"""
App configuration — loaded from .env in this directory.
Like dotenv + zod in TS.
"""

from pathlib import Path
from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).parent.parent


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://agent:agent_password@localhost:5433/deployagent"
    google_api_key: str = ""
    google_model: str = "gemini-2.5-flash"
    sample_apps_dir: str = str(PROJECT_ROOT / "sample-apps")
    deploy_port_start: int = 3001
    deploy_port_end: int = 3099

    class Config:
        env_file = ".env"  # Reads from backend/.env (CWD)


settings = Settings()
