import os
from pathlib import Path

from dotenv import dotenv_values
from flask import Flask, abort, jsonify, request
from werkzeug.exceptions import HTTPException

from . import ticket_store
from .tickets import tickets


def create_app(config=None):
    app = Flask(__name__, static_folder=None)
    project_root = Path(__file__).resolve().parents[1]

    # Deployment environment variables take precedence over local file settings.
    settings = dotenv_values(project_root / ".env", interpolate=False)
    settings.update(os.environ)

    app.config.from_mapping(
        DATABASE=settings.get("SUPPORT_DESK_DATABASE"),
        MAX_CONTENT_LENGTH=16 * 1024,
        FRONTEND_ORIGIN=settings.get("SUPPORT_DESK_FRONTEND_ORIGIN"),
        GEMINI_API_KEY=settings.get("GEMINI_API_KEY"),
        GEMINI_MODEL=settings.get("GEMINI_MODEL"),
    )

    # Tests pass in a temporary database through these configuration overrides.
    if config:
        app.config.update(config)

    # Fail before opening SQLite so a missing setting cannot create a database elsewhere.
    database_setting = app.config["DATABASE"]
    if not database_setting or not str(database_setting).strip():
        raise RuntimeError(
            "Set SUPPORT_DESK_DATABASE in .env or the process environment."
        )

    if app.config["GEMINI_API_KEY"] and not app.config["GEMINI_MODEL"]:
        raise RuntimeError(
            "Set GEMINI_MODEL when GEMINI_API_KEY is configured."
        )

    database = project_root / database_setting
    app.config["DATABASE"] = database
    database.parent.mkdir(parents=True, exist_ok=True)
    ticket_store.initialize(database)
    app.register_blueprint(tickets, url_prefix="/api/tickets")

    @app.get("/api/config")
    def frontend_config():
        # The browser needs to know whether drafting is enabled; the key stays here.
        return jsonify(gemini_enabled=bool(app.config["GEMINI_API_KEY"]))

    @app.before_request
    def check_write_origin():
        # CORS headers can block a browser from reading a response. This guard
        # also rejects writes from unexpected browser origins before they run.
        origin = request.headers.get("Origin")
        if (
            request.path.startswith("/api/")
            and request.method in {"POST", "PATCH"}
            and origin
            and origin not in {
                app.config["FRONTEND_ORIGIN"],
                request.host_url.rstrip("/"),
            }
        ):
            abort(403, description="This origin cannot change tickets.")

    @app.after_request
    def allow_frontend(response):
        if request.path.startswith("/api/"):
            response.vary.add("Origin")
            frontend_origin = app.config["FRONTEND_ORIGIN"]

            # Without an extra origin, the API remains usable on the same origin.
            if frontend_origin and request.headers.get("Origin") == frontend_origin:
                response.headers["Access-Control-Allow-Origin"] = frontend_origin

                if request.method == "OPTIONS":
                    # A browser preflight asks what methods and headers it can send.
                    response.headers["Access-Control-Allow-Methods"] = (
                        "GET, POST, PATCH"
                    )
                    response.headers["Access-Control-Allow-Headers"] = "Content-Type"

        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        # Keep Flask's HTTP status and headers, but send API errors as JSON.
        if not request.path.startswith("/api/"):
            return error

        response = error.get_response()
        response.set_data(app.json.dumps({"error": error.description}))
        response.mimetype = "application/json"
        return response

    return app
