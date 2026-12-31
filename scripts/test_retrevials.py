from app.utils.url_parser import extract_video_id

from app.services.youtube_service import fetch_transcript

from app.rag.document_loader import load_document

from app.rag.text_splitter import split_document

from app.rag.vector_store import (
    index_documents,
    get_indexed_chunk_ids,
    is_video_indexed
)

from app.rag.retriever import get_retriever


url = "https://www.youtube.com/watch?v=zeJD6dqJ5lo"

video_id = extract_video_id(url)


# Load transcript

transcript_data = fetch_transcript(video_id)


# Create document

document = load_document(transcript_data)


# Create chunks

chunks = split_document(
    document,
    transcript_data
)


# Index chunks

indexing_result = index_documents(
    chunks,
    video_id
)

print("Indexing Result:")

print(indexing_result)


# Check indexed chunks

print("\nVideo Indexed:", is_video_indexed(video_id))

print(
    "Total Indexed Chunks:",
    len(get_indexed_chunk_ids(video_id))
)


# Initialize retriever

retriever = get_retriever(video_id)


# Test retrieval

question = "What is the Central Limit Theorem?"

documents = retriever.invoke(question)


print("\nRetrieved Documents:", len(documents))


for i, doc in enumerate(documents, start=1):

    print(f"\nResult {i}")

    print("Chunk ID:", doc.metadata["chunk_id"])

    print("Video ID:", doc.metadata["video_id"])

    print("Timestamp:", doc.metadata["timestamp_url"])

    print("Content:", doc.page_content[:200])

    print("-" * 60)