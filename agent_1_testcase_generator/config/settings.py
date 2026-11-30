import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True)

MODEL_NAME = os.getenv("LLM_MODEL", "gpt-6-luna")
MAX_ATTEMPTS = int(os.getenv("MAX_ATTEMPTS", "3"))
CONFIDENT_AI_OFFICIAL = os.getenv("CONFIDENT_AI_OFFICIAL", "false").lower() == "true"

def get_llm() -> ChatOpenAI:
    return ChatOpenAI(model=MODEL_NAME)