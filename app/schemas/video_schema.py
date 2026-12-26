from pydantic import BaseModel, Field, ConfigDict


class VideoIngestRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    url: str = Field(
        min_length=1,
        max_length=2048
    )