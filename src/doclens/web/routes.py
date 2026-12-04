"""HTTP endpoints for DocLens."""
from flask import Blueprint

api = Blueprint("api", __name__)


@api.get("/health")
def health():
    # Process health only; this does not claim RAG dependencies are ready.
    return {"status": "ok", "service": "doclens"}
