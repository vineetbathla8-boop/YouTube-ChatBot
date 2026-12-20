from langchain_core.documents import Document


def load_document(transcript_data: dict) -> Document:

    video_id = transcript_data["video_id"]

    transcript = " ".join(

        segment["text"]

        for segment in transcript_data["segments"]

    )

    document = Document(

        page_content=transcript,

        metadata={

            "source": "youtube",

            "video_id": video_id,

            "language": transcript_data["language"],

            "is_generated": transcript_data["is_generated"],

            "url": f"https://www.youtube.com/watch?v={video_id}"

        }
    )

    return document