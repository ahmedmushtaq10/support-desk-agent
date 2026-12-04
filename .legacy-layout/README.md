# Support Desk

A local learning project with one page, one SQLite table, and three operations: create, list, and resolve support tickets. Flask is the only direct Python dependency for the basic app. The frontend uses browser APIs and has no build step.

## Step 1. Run the app

In PowerShell, use Python 3.11 or newer:

```powershell
Set-Location 'D:\Support_Desk'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app run --debug
```

Open <http://127.0.0.1:5000>. Flask creates the local database at `instance/tickets.sqlite3` on first start. Use fictional data. This version is intended for localhost and has no login.

## Step 2. Follow a ticket from the browser to disk

1. Open DevTools → Network. Reload to see `GET /api/tickets`, then submit a ticket and inspect `POST /api/tickets`. The browser sends JSON. Flask responds with `201 Created` and the saved row, including its generated ID.
2. Read `createTicket` in `static/app.js`. It collects native form values with `FormData`, sends them with `fetch`, then renders from the response. Ticket text is displayed using `textContent` so browser markup in a title is treated as text.
3. Read `create_ticket` in `tickets.py`. Flask matches the URL and method to a function. That function validates input before calling the store. The API returns a JSON error for a title containing only spaces, even if the browser lets it through.
4. Read `create_ticket` in `ticket_store.py`. SQLite's `?` placeholders bind data separately from the SQL statement. The connection context commits on success or rolls back on error, and `closing` closes the connection afterward.
5. Mark the ticket resolved. Inspect the `PATCH` response, refresh, then restart Flask and confirm the resolved status persists.

To read the rows directly in a second PowerShell window:

```powershell
Set-Location 'D:\Support_Desk'
.\.venv\Scripts\python.exe -c "import sqlite3; db=sqlite3.connect('instance/tickets.sqlite3'); print(db.execute('SELECT id, title, status FROM tickets').fetchall()); db.close()"
```

## Step 3. Run the API tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The Flask test client exercises the same routes without starting an HTTP server. Each test uses its own temporary database. This lets you test validation and persistence without touching your tickets.

## Step 4. Enable optional Gemini replies

Create a key in [Google AI Studio](https://aistudio.google.com/apikey), and check that [Gemini 3.1 Flash-Lite](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite) is on your project's free tier. Stop Flask, then start it again from PowerShell with the key set for that session:

```powershell
$env:GEMINI_API_KEY = Read-Host 'Gemini API key' -MaskInput
.\.venv\Scripts\python.exe -m flask --app app run --debug
```

`-MaskInput` requires PowerShell 7. Keep the key out of source files. Only send fictional tickets. Google may use free-tier inputs and outputs to improve its products. To disable Gemini, remove the variable with `Remove-Item Env:GEMINI_API_KEY` and restart Flask.

Click **Suggest reply** on a sample ticket such as “My password reset link expired.” In `gemini.py`, follow three steps:

1. Python sends the ticket and a tool description to Gemini using the standard library’s HTTP client.
2. Gemini can request `search_articles`. Python validates the arguments, searches three sample articles, and sends the results back with the original model turn.
3. Gemini writes a draft. The browser displays it as text for review. The app allows up to one tool call, and the tests simulate Gemini without credentials or API usage. The displayed sources are the articles consulted, so you can compare them with the draft.

Try an unrelated question such as “Can I export an audit log?” Compare it with the reset example. Check whether the draft avoids making up instructions.

## Project files

- `app.py` creates the application, sets configuration, and registers routes.
- `tickets.py` translates HTTP requests to ticket operations.
- `ticket_store.py` owns the SQL and connection lifetime.
- `templates/index.html` contains the page. Flask shows the draft button only when Gemini is configured.
- `static/` contains CSS and browser-side JavaScript.
- `gemini.py` contains the optional REST client, sample articles, and tool-calling flow.
- `tests/` checks the API from the caller's point of view.