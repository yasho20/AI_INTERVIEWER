import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def env(key: str, default: str = "") -> str:
    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)


GROQ_API_KEY = env("GROQ_API_KEY")
GROQ_MODEL = env("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_TRANSCRIPTION_MODEL = env(
    "GROQ_TRANSCRIPTION_MODEL", "whisper-large-v3-turbo"
)
BEYOND_PRESENCE_EMBED_URL = env("BEYOND_PRESENCE_EMBED_URL")
BEYOND_PRESENCE_API_KEY = env("BEYOND_PRESENCE_API_KEY")
BEYOND_PRESENCE_AGENT_ID = env("BEYOND_PRESENCE_AGENT_ID")
MAX_RESUME_MB = int(env("MAX_RESUME_MB", "5"))
DATABASE_PATH = PROJECT_ROOT / "ai_interviewer.db"
UPLOAD_DIR = PROJECT_ROOT / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

