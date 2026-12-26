import time
import re

from app.rag.memory import (
    get_memory_chain,
    get_session_key,
    get_session_history,
    trim_history,
    clear_history
)

from app.rag.vector_store import is_video_indexed

from app.utils.timestamp import get_sources

from app.utils.token_tracker import (
    get_token_callback,
    get_token_usage
)


def chat_with_video(
    question: str,
    video_id: str,
    session_id: str
):

    question = question.strip()

    # Input validation

    if not question:

        raise ValueError("Question cannot be empty")

    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):

        raise ValueError("Invalid video ID")

    if not session_id or not session_id.strip():

        raise ValueError("Session ID cannot be empty")

    if not is_video_indexed(video_id):

        raise ValueError(
            "Video is not indexed. Ingest the video first."
        )

    start_time = time.perf_counter()

    # Session isolation

    session_key = get_session_key(
        session_id,
        video_id
    )

    # Initialize callback

    callback = get_token_callback()

    # Initialize memory chain

    memory_chain = get_memory_chain(video_id)

    # Chain configuration

    config = {

        "configurable": {
            "session_id": session_key
        },

        "callbacks": [callback]

    }

    # Generate response

    result = memory_chain.invoke(

        {"question": question},

        config=config

    )

    # Automatic history trimming

    trim_history(session_key)

    # Timestamp mapping

    sources = get_sources(

        result["cited_chunk_ids"],

        video_id

    )

    # Token tracking

    token_usage = get_token_usage(callback)

    # Conversation history

    history = get_session_history(session_key)

    # Response time

    response_time = round(
        time.perf_counter() - start_time,
        3
    )

    # Final response

    return {

        "status": "success",

        "session_id": session_id,

        "video_id": video_id,

        "question": question,

        "answer": result["answer"],

        "cited_chunk_ids": [
            source["chunk_id"]
            for source in sources
        ],

        "sources": sources,

        "token_usage": token_usage,

        "response_time_seconds": response_time,

        "conversation_turns": len(history.messages) // 2

    }


def reset_conversation(
    session_id: str,
    video_id: str
):

    session_key = get_session_key(
        session_id,
        video_id
    )

    clear_history(session_key)

    return {

        "status": "success",

        "session_id": session_id,

        "video_id": video_id,

        "message": "Conversation cleared successfully"

    }