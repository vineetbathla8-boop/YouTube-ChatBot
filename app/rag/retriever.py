from app.rag.vector_store import get_vector_store

from config.settings import (
    RETRIEVER_K,
    RETRIEVER_FETCH_K,
    RETRIEVER_LAMBDA_MULT
)


def get_retriever(video_id: str):

    vector_store = get_vector_store()

    retriever = vector_store.as_retriever(

        search_type="mmr",

        search_kwargs={

            "k": RETRIEVER_K,

            "fetch_k": RETRIEVER_FETCH_K,

            "lambda_mult": RETRIEVER_LAMBDA_MULT,

            "filter": {
                "video_id": video_id
            }

        }

    )

    return retriever