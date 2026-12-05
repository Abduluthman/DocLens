"""HTTP input/output boundary; model calls belong to the application service."""
from flask import Blueprint, current_app, jsonify, request
from werkzeug.exceptions import BadRequest
from ..rag.generation.errors import GenerationError

api = Blueprint("api", __name__)


def error_response(code, message, http_status):
    return jsonify({"status": "error", "answer": None, "citations": [], "evidence": [],
                    "error": {"code": code, "message": message}}), http_status


@api.get("/health")
def health():
    # Liveness only, not model readiness.
    return {"status": "ok", "service": "doclens"}


@api.post("/api/ask")
def ask():
    if not request.is_json:
        return error_response("unsupported_media_type", "Send a JSON request body", 415)
    try:
        data = request.get_json()
    except BadRequest:
        return error_response("invalid_json", "Request body is not valid JSON", 400)
    if not isinstance(data, dict) or set(data) != {"question"}:
        return error_response("invalid_request", "Provide exactly one field: question", 400)
    question = data["question"]
    if not isinstance(question, str) or not question.strip() or len(question) > 1000:
        return error_response("invalid_question", "Question must be nonblank text of at most 1000 characters", 400)
    try:
        response = current_app.extensions["doclens"].ask(question.strip())
        if not isinstance(response, dict) or response.get("status") not in ("answered", "insufficient_evidence"):
            raise RuntimeError("Unexpected application-service response")
        return jsonify(response), 200
    except GenerationError as error:
        return error_response(error.code, str(error), error.http_status)
    except Exception:
        current_app.logger.exception("Question service failed")
        return error_response("internal_error", "An unexpected server error occurred", 500)
