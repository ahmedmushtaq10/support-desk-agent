import sqlite3
from contextlib import closing


def connect(database):
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    return connection


def initialize(database):
    with closing(connect(database)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL CHECK (length(title) BETWEEN 1 AND 100),
                description TEXT NOT NULL CHECK (length(description) BETWEEN 1 AND 2000),
                status TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open', 'resolved')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def list_tickets(database):
    with closing(connect(database)) as connection:
        rows = connection.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]


def create_ticket(database, title, description):
    with closing(connect(database)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO tickets (title, description) VALUES (?, ?)",
            (title, description),
        )
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return dict(row)


def resolve_ticket(database, ticket_id):
    with closing(connect(database)) as connection, connection:
        cursor = connection.execute(
            "UPDATE tickets SET status = 'resolved' WHERE id = ?", (str(ticket_id),)
        )
        if cursor.rowcount == 0:
            return None
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (str(ticket_id),)
        ).fetchone()
        return dict(row)

def get_ticket(database, ticket_id):
    with closing(connect(database)) as connection:
        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ?", (str(ticket_id),)
        ).fetchone()
        return dict(row) if row else None
