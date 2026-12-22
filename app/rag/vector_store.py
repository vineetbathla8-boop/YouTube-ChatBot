from functools import lru_cache

from langchain_chroma import Chroma

from app.rag.embeddings import get_embedding_model

from config.settings import (
    COLLECTION_NAME,
    CHROMA_DIR,
    DISTANCE_METRIC
)


@lru_cache(maxsize=1)
def get_vector_store():

    vector_store = Chroma(

        collection_name=COLLECTION_NAME,

        embedding_function=get_embedding_model(),

        persist_directory=str(CHROMA_DIR),

        collection_metadata={
            "hnsw:space": DISTANCE_METRIC
        }

    )

    return vector_store


def get_indexed_chunk_ids(video_id: str):

    vector_store = get_vector_store()

    existing_data = vector_store.get(

        where={"video_id": video_id},

        include=["metadatas"]

    )

    return {

        metadata["chunk_id"]

        for metadata in existing_data["metadatas"]

    }


def is_video_indexed(video_id: str):

    return bool(get_indexed_chunk_ids(video_id))


def index_documents(chunks, video_id: str):

    vector_store = get_vector_store()

    existing_chunk_ids = get_indexed_chunk_ids(
        video_id
    )

    new_chunks = []

    new_ids = []

    for chunk in chunks:

        if chunk.metadata["video_id"] != video_id:

            raise ValueError("Video ID mismatch")

        chunk_id = chunk.metadata["chunk_id"]

        if chunk_id not in existing_chunk_ids:

            new_chunks.append(chunk)

            new_ids.append(
                f"{video_id}_chunk_{chunk_id}"
            )

            existing_chunk_ids.add(chunk_id)

    if new_chunks:

        vector_store.add_documents(
            documents=new_chunks,
            ids=new_ids
        )

    return {

        "video_id": video_id,

        "total_chunks": len(chunks),

        "newly_indexed": len(new_chunks),

        "skipped_chunks": len(chunks) - len(new_chunks)

    }


def delete_video_index(video_id: str):

    vector_store = get_vector_store()

    existing_data = vector_store.get(
        where={"video_id": video_id},
        include=[]
    )

    existing_ids = existing_data["ids"]

    if existing_ids:

        vector_store.delete(
            ids=existing_ids
        )

    return len(existing_ids)