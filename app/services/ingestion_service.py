import time

from app.utils.url_parser import extract_video_id

from app.services.youtube_service import fetch_transcript

from app.rag.document_loader import load_document

from app.rag.text_splitter import (
    split_document,
    save_chunks
)

from app.rag.vector_store import (
    index_documents,
    get_indexed_chunk_ids,
    delete_video_index
)


def ingest_video(url: str):

    start_time = time.perf_counter()

    # Extract video ID

    video_id = extract_video_id(url)

    # Fetch or load transcript

    transcript_data = fetch_transcript(video_id)

    # Create LangChain document

    document = load_document(transcript_data)

    # Generate chunks

    chunks = split_document(
        document,
        transcript_data
    )

    if not chunks:

        raise ValueError("No chunks generated from transcript")

    # Save chunks

    save_chunks(chunks, video_id)

    # Check existing index

    indexed_chunk_ids = get_indexed_chunk_ids(video_id)

    expected_chunk_ids = {
        chunk.metadata["chunk_id"]
        for chunk in chunks
    }

    # Detect stale chunks

    extra_chunk_ids = indexed_chunk_ids - expected_chunk_ids

    if extra_chunk_ids:

        deleted_count = delete_video_index(video_id)

        print(
            f"Removed {deleted_count} stale indexed records "
            f"for video {video_id}"
        )

    # Index documents

    indexing_result = index_documents(
        chunks,
        video_id
    )

    # Verify indexing

    indexed_chunk_ids = get_indexed_chunk_ids(video_id)

    if indexed_chunk_ids != expected_chunk_ids:

        raise RuntimeError(
            "Indexed chunks do not match generated chunks"
        )

    processing_time = round(
        time.perf_counter() - start_time,
        3
    )

    return {

        "status": "success",

        "video_id": video_id,

        "video_url": (
            f"https://www.youtube.com/watch?v={video_id}"
        ),

        "language": transcript_data["language"],

        "is_generated": transcript_data["is_generated"],

        "total_segments": len(
            transcript_data["segments"]
        ),

        "total_chunks": len(chunks),

        "newly_indexed": indexing_result["newly_indexed"],

        "skipped_chunks": indexing_result["skipped_chunks"],

        "processing_time_seconds": processing_time

    }