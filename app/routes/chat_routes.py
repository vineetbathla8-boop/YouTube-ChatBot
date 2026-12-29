from flask import Blueprint, request, jsonify

from app.schemas.chat_schema import (
    ChatRequest,
    ChatResetRequest
)

from app.services.chat_service import (
    chat_with_video,
    reset_conversation
)


chat_bp = Blueprint(
    "chat",
    __name__
)


@chat_bp.route("/chat", methods=["POST"])
def chat():

    payload = ChatRequest.model_validate(
        request.get_json()
    )

    result = chat_with_video(

        question=payload.question,

        video_id=payload.video_id,

        session_id=payload.session_id

    )

    return jsonify(result), 200


@chat_bp.route("/chat/reset", methods=["POST"])
def reset_chat():

    payload = ChatResetRequest.model_validate(
        request.get_json()
    )

    result = reset_conversation(

        session_id=payload.session_id,

        video_id=payload.video_id

    )

    return jsonify(result), 200