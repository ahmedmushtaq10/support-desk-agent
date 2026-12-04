# Support Desk

The frontend is a static site and the backend is a Flask JSON API. There is no JavaScript build step. Flask is the only direct Python dependency.

```text
frontend/
    index.html        Page and ticket template
    styles.css        Layout and styling
    app.js            UI events, fetch requests, and rendering
    config.js         Public API URL
backend/
    app.py            Flask app factory, configuration, and CORS
    tickets.py        Ticket routes and validation
    ticket_store.py   SQLite queries and transactions
    gemini.py         Optional reply drafting and article search
    requirements.txt
    tests/
instance/
    tickets.sqlite3   Local ticket data
```

## Start the backend

From PowerShell with Python 3.11 or newer:

```powershell
Set-Location 'D:\Support_Desk'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m flask --app backend.app run --debug --port 5001
```

Skip virtual environment creation and installation if they are already set up. The API is at <http://127.0.0.1:5001/api/tickets>. It keeps using the existing database at `instance/tickets.sqlite3`.

## Start the frontend

In a second PowerShell window:

```powershell
Set-Location 'D:\Support_Desk'
python -m http.server 8000 --bind 127.0.0.1 --directory frontend
```

Open <http://127.0.0.1:8000>. The browser treats different ports as different origins. Flask grants CORS access to the frontend's origin. If you change the frontend address, set `SUPPORT_DESK_FRONTEND_ORIGIN` before starting Flask. If you change the backend address, update `frontend/config.js`. Both servers are for local development. This app has no login.

## Follow a request

1. In DevTools > Network, submit a ticket. The browser may send an `OPTIONS` request to check cross-origin permissions before sending the JSON `POST`.
2. In `frontend/app.js`, `createTicket` reads the form, sends JSON to Flask, and renders the saved ticket returned by the server.
3. In `backend/tickets.py`, `create_ticket` validates the input. Try an all-spaces title and check the `400` response.
4. In `backend/ticket_store.py`, `create_ticket` binds values to a SQL insert, commits the transaction, and returns the saved row. Flask sends that row back with `201 Created`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -v
```

Tests use temporary SQLite databases and simulate Gemini calls.

## Enable optional Gemini replies

Create a key in [Google AI Studio](https://aistudio.google.com/apikey) and check free-tier availability for your project. Stop Flask and restart it from PowerShell with the key in the backend's environment:

```powershell
$env:GEMINI_API_KEY = Read-Host 'Gemini API key' -MaskInput
.\.venv\Scripts\python.exe -m flask --app backend.app run --debug --port 5001
```

`-MaskInput` requires PowerShell 7. The frontend reads only an enabled flag from `GET /api/config`. Reload the page and click **Suggest reply** on a fictional ticket about an expired password reset link. Follow `draft_reply` in `backend/gemini.py` to see the model request one article search and use its results to draft a reply. Use fictional data with the free tier. To disable Gemini, run `Remove-Item Env:GEMINI_API_KEY` and restart Flask.
