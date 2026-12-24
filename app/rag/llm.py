from functools import lru_cache

from langchain_groq import ChatGroq

from config.settings import (
    GROQ_API_KEY,
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
    LLM_REASONING_EFFORT,
    LLM_REASONING_FORMAT
)


@lru_cache(maxsize=1)
def get_llm():

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing")

    llm = ChatGroq(
        model=LLM_MODEL,
        api_key=GROQ_API_KEY,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        reasoning_effort=LLM_REASONING_EFFORT,
        reasoning_format=LLM_REASONING_FORMAT
    )

    return llm