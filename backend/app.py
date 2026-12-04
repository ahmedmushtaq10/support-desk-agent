import os
from pathlib import Path

from flask import Flask, abort, jsonify, request
from werkzeug.exceptions import HTTPException

from . import ticket_store
from .tickets import tickets


def create_app(config=None):
    app = Flask(__name__, static_folder=None)
    project_root = Path(__file__).resolve().parents[1]
    app.config.from_mapping(
        DATABASE=os.environ.get("SUPPORT_DESK_DATABASE")
        or str(project_root / "instance" / "tickets.sqlite3"),
        MAX_CONTENT_LENGTH=16 * 1024,
        FRONTEND_ORIGIN=os.environ.get("SUPPORT_DESK_FRONTEND_ORIGIN", "http://127.0.0.1:8000"),
        GEMINI_API_KEY=os.environ.get("GEMINI_API_KEY"),
        GEMINI_MODEL=os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite"),
    )
    if config:
        app.config.update(config)

    database = Path(app.config["DATABASE"])
    database.parent.mkdir(parents=True, exist_ok=True)
    ticket_store.initialize(database)
    app.register_blueprint(tickets, url_prefix="/api/tickets")

    @app.get("/api/config")
    def frontend_config():
        return jsonify(gemini_enabled=bool(app.config["GEMINI_API_KEY"]))

    @app.before_request
    def check_write_origin():
        origin = request.headers.get("Origin")
        if (
            request.path.startswith("/api/")
            and request.method in {"POST", "PATCH"}
            and origin
            and origin not in {app.config["FRONTEND_ORIGIN"], request.host_url.rstrip("/")}
        ):
            abort(403, description="This origin cannot change tickets.")

    @app.after_request
    def allow_frontend(response):
        if request.path.startswith("/api/"):
            response.vary.add("Origin")
            if request.headers.get("Origin") == app.config["FRONTEND_ORIGIN"]:
                response.headers["Access-Control-Allow-Origin"] = app.config["FRONTEND_ORIGIN"]
                if request.method == "OPTIONS":
                    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH"
                    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        if not request.path.startswith("/api/"):
            return error
        response = error.get_response()
        response.set_data(app.json.dumps({"error": error.description}))
        response.mimetype = "application/json"
        return response

    return app