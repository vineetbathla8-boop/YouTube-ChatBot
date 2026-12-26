import json

from youtube_transcript_api import YouTubeTranscriptApi

from config.settings import (
    TRANSCRIPT_DIR,
    SUPPORTED_LANGUAGES
)


def fetch_transcript(video_id: str) -> dict:

    transcript_path = TRANSCRIPT_DIR / f"{video_id}.json"

    # Reuse existing transcript

    if transcript_path.exists():

        with open(
            transcript_path, "r", encoding="utf-8"
        ) as file:

            return json.load(file)

    # Fetch transcript from YouTube

    api = YouTubeTranscriptApi()

    transcript = api.fetch(
        video_id,
        languages=SUPPORTED_LANGUAGES
    )

    transcript_data = {

        "video_id": video_id,

        "language": transcript.language_code,

        "is_generated": transcript.is_generated,

        "segments": [

            {
                "text": segment.text,

                "start": segment.start,

                "duration": segment.duration,

                "end": segment.start + segment.duration
            }

            for segment in transcript

        ]
    }

    # Save transcript

    with open(
        transcript_path, "w", encoding="utf-8"
    ) as file:

        json.dump(
            transcript_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return transcript_data