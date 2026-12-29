from flask import Blueprint, request, jsonify

from app.schemas.video_schema import VideoIngestRequest

from app.services.ingestion_service import ingest_video


video_bp = Blueprint(
    "video",
    __name__
)


@video_bp.route("/video/ingest", methods=["POST"])
def process_video():

    payload = VideoIngestRequest.model_validate(
        request.get_json()
    )

    result = ingest_video(payload.url)

    return jsonify(result), 200