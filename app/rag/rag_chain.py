from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda
)

from langchain_core.output_parsers import (
    PydanticOutputParser
)

from app.rag.retriever import get_retriever

from app.rag.llm import get_llm

from app.rag.prompts import get_rag_prompt

from app.schemas.chat_schema import RAGResponse


def format_documents(documents):

    context = []

    for doc in documents:

        chunk_id = doc.metadata["chunk_id"]

        content = doc.page_content

        context.append(
            f"Chunk ID: {chunk_id}\nContent: {content}"
        )

    return "\n\n".join(context)


def get_rag_chain(video_id: str):

    retriever = get_retriever(video_id)

    llm = get_llm()

    parser = PydanticOutputParser(
        pydantic_object=RAGResponse
    )

    prompt = get_rag_prompt(parser)

    parallel_chain = RunnableParallel({

        "context": (
            retriever | RunnableLambda(format_documents)
        ),

        "question": RunnablePassthrough()

    })

    rag_chain = parallel_chain | prompt | llm | parser

    return rag_chain