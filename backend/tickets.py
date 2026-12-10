from flask import Blueprint, current_app, jsonify, request

from . import gemini, ticket_store

tickets = Blueprint("tickets", __name__)


# The app mounts this Blueprint at /api/tickets, so "" addresses the queue itself.
@tickets.get("")
def list_tickets():
    return jsonify(ticket_store.list_tickets(current_app.config["DATABASE"]))


@tickets.post("")
def create_ticket():
    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object."), 400

    title = data.get("title")
    description = data.get("description")

    # Browser form checks can be bypassed; validate trimmed values before saving.
    if (
        not isinstance(title, str)
        or chr(0) in title
        or not 1 <= len(title.strip()) <= 100
    ):
        return jsonify(error="Enter a title between 1 and 100 characters."), 400

    if (
        not isinstance(description, str)
        or chr(0) in description
        or not 1 <= len(description.strip()) <= 2000
    ):
        return jsonify(error="Enter a description between 1 and 2,000 characters."), 400

    ticket = ticket_store.create_ticket(
        current_app.config["DATABASE"],
        title.strip(),
        description.strip(),
    )

    # Return the stored row so the browser gets its generated ID and defaults.
    return jsonify(ticket), 201


@tickets.patch("/<int:ticket_id>/resolve")
def resolve_ticket(ticket_id):
    ticket = ticket_store.resolve_ticket(current_app.config["DATABASE"], ticket_id)

    if ticket is None:
        return jsonify(error="Ticket not found."), 404

    return jsonify(ticket)


@tickets.post("/<int:ticket_id>/draft")
def draft_reply(ticket_id):
    config = current_app.config

    if not config["GEMINI_API_KEY"]:
        return jsonify(
            error="Gemini is disabled. Set GEMINI_API_KEY and restart Flask.",
        ), 503

    ticket = ticket_store.get_ticket(config["DATABASE"], ticket_id)

    if ticket is None:
        return jsonify(error="Ticket not found."), 404

    try:
        # Drafting reads the ticket and returns text for review without updating it.
        return jsonify(
            gemini.draft_reply(
                ticket,
                config["GEMINI_API_KEY"],
                config["GEMINI_MODEL"],
            ),
        )
    except gemini.GeminiError as error:
        return jsonify(error=str(error)), 502
