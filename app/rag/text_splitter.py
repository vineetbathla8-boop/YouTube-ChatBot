import json

from functools import lru_cache

from transformers import AutoTokenizer

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from langchain_core.documents import Document

from config.settings import (
    EMBEDDING_MODEL,
    EMBEDDING_MAX_TOKENS,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    CHUNKS_DIR
)


@lru_cache(maxsize=1)
def get_tokenizer():

    return AutoTokenizer.from_pretrained(
        EMBEDDING_MODEL,
        local_files_only=True
    )


def create_segment_mapping(segments):

    segment_mapping = []

    current_position = 0

    for segment in segments:

        text = segment["text"]

        start_char = current_position

        end_char = start_char + len(text)

        segment_mapping.append({

            "start_char": start_char,

            "end_char": end_char,

            "start_time": segment["start"],

            "end_time": (
                segment["start"] + segment["duration"]
            )

        })

        current_position = end_char + 1

    return segment_mapping


def split_document(
    document: Document,
    transcript_data: dict
) -> list[Document]:

    video_id = transcript_data["video_id"]

    tokenizer = get_tokenizer()

    text_splitter = RecursiveCharacterTextSplitter(

        chunk_size=CHUNK_SIZE,

        chunk_overlap=CHUNK_OVERLAP,

        length_function=len,

        separators=["\n\n", "\n", ". ", " ", ""],

        add_start_index=True

    )

    chunks = text_splitter.split_documents([document])

    segment_mapping = create_segment_mapping(
        transcript_data["segments"]
    )

    for i, chunk in enumerate(chunks, start=1):

        # Token validation

        token_count = len(
            tokenizer.encode(
                chunk.page_content,
                add_special_tokens=True,
                truncation=False
            )
        )

        if token_count > EMBEDDING_MAX_TOKENS:

            raise ValueError(
                f"Chunk {i} exceeds embedding token limit"
            )

        # Character position

        chunk_start = chunk.metadata["start_index"]

        chunk_end = chunk_start + len(chunk.page_content)

        if chunk_start < 0:

            raise ValueError(
                f"Invalid start index for chunk {i}"
            )

        # Find overlapping transcript segments

        overlapping_segments = [

            segment

            for segment in segment_mapping

            if segment["start_char"] < chunk_end

            and segment["end_char"] > chunk_start

        ]

        if not overlapping_segments:

            raise ValueError(
                f"No timestamp found for chunk {i}"
            )

        start_time = min(

            segment["start_time"]

            for segment in overlapping_segments

        )

        end_time = max(

            segment["end_time"]

            for segment in overlapping_segments

        )

        # Update metadata

        chunk.metadata.update({

            "chunk_id": i,

            "start_time": start_time,

            "end_time": end_time,

            "duration": end_time - start_time,

            "token_count": token_count,

            "timestamp_url": (
                f"https://www.youtube.com/watch"
                f"?v={video_id}&t={int(start_time)}s"
            )

        })

    return chunks


def save_chunks(chunks, video_id):

    chunks_path = CHUNKS_DIR / f"{video_id}.json"

    chunks_data = [

        {
            "page_content": chunk.page_content,

            "metadata": chunk.metadata
        }

        for chunk in chunks

    ]

    with open(
        chunks_path, "w", encoding="utf-8"
    ) as file:

        json.dump(
            chunks_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return chunks_path