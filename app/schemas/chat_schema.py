from pydantic import BaseModel, Field, ConfigDict

from config.settings import MAX_QUESTION_LENGTH


class RAGResponse(BaseModel):

    answer: str = Field(
        description="Answer based on the provided video context"
    )

    cited_chunk_ids: list[int] = Field(
        description="Chunk IDs supporting the generated answer"
    )


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    question: str = Field(
        min_length=1,
        max_length=MAX_QUESTION_LENGTH
    )

    video_id: str = Field(
        pattern=r"^[A-Za-z0-9_-]{11}$"
    )

    session_id: str = Field(
        min_length=1,
        max_length=128
    )


class ChatResetRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    video_id: str = Field(
        pattern=r"^[A-Za-z0-9_-]{11}$"
    )

    session_id: str = Field(
        min_length=1,
        max_length=128
    )