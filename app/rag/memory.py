from functools import lru_cache

from langchain_core.chat_history import (
    InMemoryChatMessageHistory
)

from langchain_core.runnables.history import (
    RunnableWithMessageHistory
)

from langchain_core.runnables import RunnableLambda

from langchain_core.output_parsers import StrOutputParser

from app.rag.llm import get_llm

from app.rag.prompts import get_rewrite_prompt

from app.rag.rag_chain import get_rag_chain

from config.settings import MAX_HISTORY_MESSAGES


# Session memory storage

store = {}


def get_session_key(session_id: str, video_id: str):

    return f"{session_id}_{video_id}"


def get_session_history(session_id: str):

    if session_id not in store:

        store[session_id] = InMemoryChatMessageHistory()

    return store[session_id]


# Question rewriting chain

@lru_cache(maxsize=1)
def get_rewrite_chain():

    rewrite_prompt = get_rewrite_prompt()

    llm = get_llm()

    return rewrite_prompt | llm | StrOutputParser()


def rewrite_question(inputs):

    question = inputs["question"]

    history = inputs["chat_history"]

    if not history:

        return question

    rewrite_chain = get_rewrite_chain()

    rewritten_question = rewrite_chain.invoke({

        "question": question,

        "chat_history": history[-MAX_HISTORY_MESSAGES:]

    })

    return rewritten_question.strip() or question


# Conversational chain

def get_memory_chain(video_id: str):

    rag_chain = get_rag_chain(video_id)

    conversational_chain = (

        RunnableLambda(rewrite_question)

        | rag_chain

        | RunnableLambda(
            lambda response: response.model_dump()
        )

    )

    memory_chain = RunnableWithMessageHistory(

        conversational_chain,

        get_session_history,

        input_messages_key="question",

        history_messages_key="chat_history",

        output_messages_key="answer"

    )

    return memory_chain


# Limit conversation history

def trim_history(session_id: str):

    history = get_session_history(session_id)

    history.messages = (
        history.messages[-MAX_HISTORY_MESSAGES:]
    )


# Clear conversation

def clear_history(session_id: str):

    store.pop(session_id, None)