from functools import lru_cache

from langchain_groq import ChatGroq

from app.core.config import settings


@lru_cache
def get_llm(model_name: str, temperature: float = 0.7) -> ChatGroq:
    if not settings.ENABLE_LEGACY_REMOTE_INFERENCE or settings.GROQ_API_KEY is None:
        raise RuntimeError("Remote inference is not configured")
    return ChatGroq(
        model=model_name,
        temperature=temperature,
        api_key=settings.GROQ_API_KEY,
        max_retries=2,
        timeout=30,
    )
