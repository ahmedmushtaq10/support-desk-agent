import os
from pathlib import Path

from flask import Flask, render_template, request
from werkzeug.exceptions import HTTPException

import ticket_store
from tickets import tickets


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("SUPPORT_DESK_DATABASE")
        or str(Path(app.instance_path) / "tickets.sqlite3"),
        MAX_CONTENT_LENGTH=16 * 1024,
        GEMINI_API_KEY=os.environ.get('GEMINI_API_KEY'),
        GEMINI_MODEL=os.environ.get('GEMINI_MODEL', 'gemini-3.1-flash-lite'),
    )
    if config:
        app.config.update(config)

    database = Path(app.config["DATABASE"])
    database.parent.mkdir(parents=True, exist_ok=True)
    ticket_store.initialize(database)

    app.register_blueprint(tickets, url_prefix="/api/tickets")

    @app.get("/")
    def index():
        return render_template("index.html", gemini_enabled=bool(app.config["GEMINI_API_KEY"]))

    @app.errorhandler(HTTPException)
    def http_error(error):
        if not request.path.startswith("/api/"):
            return error
        response = error.get_response()
        response.set_data(app.json.dumps({"error": error.description}))
        response.mimetype = "application/json"
        return response

    return app