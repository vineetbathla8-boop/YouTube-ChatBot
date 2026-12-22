from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from config.settings import (
    EMBEDDING_MODEL,
    EMBEDDING_DEVICE,
    QUERY_INSTRUCTION
)


@lru_cache(maxsize=1)
def get_embedding_model():

    embedding_model = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,

        model_kwargs={
            "device": EMBEDDING_DEVICE,
            "local_files_only": True
        },

        encode_kwargs={
            "normalize_embeddings": True
        },

        query_encode_kwargs={
            "normalize_embeddings": True,
            "prompt": QUERY_INSTRUCTION
        }
    )

    return embedding_model