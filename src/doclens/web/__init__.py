"""Flask factory; constructing the app does not load a language model."""
from pathlib import Path
from flask import Flask, request
from werkzeug.exceptions import HTTPException
from .routes import api, error_response
from .services import AnswerServiceSlot
from .pages import pages


def create_app(test_config=None, *, answer_service=None, service_factory=None):
    app = Flask(__name__)
    app.config.from_mapping(MAX_CONTENT_LENGTH=16384,
                            DOCLENS_PROJECT_ROOT=str(Path(__file__).resolve().parents[3]),
                            DOCLENS_PROMPT_PROFILE="grounded-v1", DOCLENS_ANSWER_MODE="generative")
    if test_config is not None:
        app.config.from_mapping(test_config)

    def default_factory():
        from ..rag.generation.service import load_answer_service
        return load_answer_service(app.config["DOCLENS_PROJECT_ROOT"],
                                   prompt_profile=app.config["DOCLENS_PROMPT_PROFILE"],
                                   answer_mode=app.config["DOCLENS_ANSWER_MODE"])

    app.extensions["doclens"] = AnswerServiceSlot(
        service_factory if service_factory is not None else default_factory, answer_service)
    app.register_blueprint(api)
    app.register_blueprint(pages)

    @app.errorhandler(HTTPException)
    def api_http_error(error):
        if request.path.startswith("/api/"):
            payload, _ = error_response(error.name.lower().replace(" ", "_"), error.description, error.code)
            response = error.get_response()
            response.set_data(payload.get_data())
            response.content_type = "application/json"
            return response
        return error

    return app
