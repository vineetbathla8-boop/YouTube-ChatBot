from app.utils.url_parser import extract_video_id

from app.services.youtube_service import fetch_transcript

from app.rag.document_loader import load_document

from app.rag.text_splitter import (
    split_document,
    save_chunks
)


url = "https://www.youtube.com/watch?v=zeJD6dqJ5lo"


video_id = extract_video_id(url)

print("Video ID:", video_id)


transcript_data = fetch_transcript(video_id)

print("Transcript loaded successfully")


document = load_document(transcript_data)

print("Document created successfully")


chunks = split_document(
    document,
    transcript_data
)

print("Total chunks:", len(chunks))


chunks_path = save_chunks(chunks, video_id)

print("Chunks saved at:", chunks_path)


token_counts = [
    chunk.metadata["token_count"]
    for chunk in chunks
]

print("Minimum tokens:", min(token_counts))

print("Maximum tokens:", max(token_counts))


print("\nFirst Chunk Metadata:")

print(chunks[0].metadata)