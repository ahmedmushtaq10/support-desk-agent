# Support Desk

The frontend is a static site and the backend is a Flask JSON API. There is no JavaScript build step. The backend uses Flask and python-dotenv.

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
```

If `.env` is missing, copy `.env.example` to `.env` before starting Flask:

```powershell
if (!(Test-Path -LiteralPath '.env')) {
    Copy-Item -LiteralPath '.env.example' -Destination '.env'
}
```

Set `SUPPORT_DESK_DATABASE` explicitly. The template points to the existing local database at `instance/tickets.sqlite3`. Paths relative to the project work from any working directory. Process environment variables override the local file. Keep `.env` local and commit only the template.

Start the API at <http://127.0.0.1:5001/api/tickets>:

```powershell
.\.venv\Scripts\python.exe -m flask --app backend.app run --debug --port 5001
```

## Start the frontend

In a second PowerShell window:

```powershell
Set-Location 'D:\Support_Desk'
python -m http.server 8000 --bind 127.0.0.1 --directory frontend
```

Open <http://127.0.0.1:8000>. The browser treats different ports as different origins. Set `SUPPORT_DESK_FRONTEND_ORIGIN` in `.env` to allow the separate frontend. Leave it unset for same-origin hosting. If you change the backend address, update the public URL in `frontend/config.js`. The static frontend does not load `.env`. Both servers are for local development. This app has no login.

## Follow a request

1. In DevTools > Network, submit a ticket. The browser may send an `OPTIONS` request to check cross-origin permissions before sending the JSON `POST`.
2. In `frontend/app.js`, `createTicket` reads the form, sends JSON to Flask, and renders the saved ticket returned by the server.
3. In `backend/tickets.py`, `create_ticket` validates the input. Try an all-spaces title and check the `400` response.
4. In `backend/ticket_store.py`, `create_ticket` binds values to a SQL insert, commits the transaction, and returns the saved row. Flask sends that row back with `201 Created`.

## Debug the frontend and backend together

1. Open the `D:\Support_Desk` folder in VS Code. Use the **Python** and **Python Debugger** extensions and make sure the project's `.venv` and `.env` are set up. This launch uses Microsoft Edge for JavaScript debugging.
2. Stop any manually started Support Desk servers so ports 5001 and 8000 are free. In **Run and Debug**, select **Support Desk: Full stack** and press **F5**. VS Code starts Flask, then the static frontend server, then a debug window in Edge.
3. Set a breakpoint at `const fields = Object.fromEntries(new FormData(form));` in `frontend/app.js` and another at `data = request.get_json()` in `backend/tickets.py`.
4. Submit a sample ticket in the Edge window. Execution pauses in JavaScript before it sends the request. Press **F5** to continue to Flask and inspect the parsed body by stepping over `request.get_json()`. Continue again to see the page update.

Stop the **Support Desk: Full stack** session to stop the sessions it launched. Flask's own debugger and reloader are disabled for this profile so VS Code can debug the single process handling API requests. Restart the session after changing Python code.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -v
```

Tests use temporary SQLite databases and simulate Gemini calls.

## Enable optional Gemini replies

Create a key in [Google AI Studio](https://aistudio.google.com/apikey) and check free-tier availability for your project. Set `GEMINI_API_KEY` and `GEMINI_MODEL` in the local `.env` or in the backend's process environment, then restart Flask.

The frontend reads only an enabled flag from `GET /api/config`. Reload the page and click **Suggest reply** on a fictional ticket about an expired password reset link. Follow `draft_reply` in `backend/gemini.py` to see the model request one article search and use its results to draft a reply. Use fictional data with the free tier. To disable Gemini, clear the key from both `.env` and the process environment, then restart Flask.

## When part of the app is unavailable

- If the browser cannot check Gemini availability, it shows a notice and keeps ticket management available. Drafting is optional and should never hold up the queue.
- If a completed article search finds no match, the draft asks for clarification instead of giving advice without a source. If Gemini skips the search or returns an incomplete response, the app reports an error.
- If an API error arrives without the expected JSON message, the browser shows the HTTP status. This gives the user a useful signal when the server or a proxy sends a non-API error page.
