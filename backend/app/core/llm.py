import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.4-mini")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not configured")


llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=0,
    timeout=60,
    max_retries=2
)
