# Full-Stack Web and AI Learning Roadmap

This roadmap describes the learning path for building the Support Desk as a small, working product. Each phase introduces a few connected ideas, applies them to the app, and ends with something you can run or explain.

`REQUIREMENTS.md` remains the app's feature and acceptance-check tracker. This file is the curriculum: it records what we are learning, why it matters, and the intended order. Update both when a lesson changes the product and its acceptance criteria.

## Learning principles

- Build a minimal working version before adding infrastructure or optional features.
- Trace each request across the browser, HTTP, Flask, database, and response before abstracting it.
- Prefer HTML, CSS, browser JavaScript, Python, SQL, and standard tools where they teach the underlying concept clearly.
- Keep modules small and responsibilities separate so new features can be added without rewriting unrelated parts.
- Add a library or framework when it solves a concrete need, and understand what work it takes over.
- Keep code readable, commented where a decision or boundary needs explanation, and consistent with `AGENTS.md`.
- Use explicit configuration. Keep secrets in the ignored local `.env` or deployment environment, never in frontend code or Git.
- Learn each concept by following a real app flow, then inspect the behavior with browser DevTools, logs, a debugger, or a focused check.
- For security lessons, first discuss an illustrative vulnerable approach and its impact. Stop there until the learner asks for the secure implementation. Then implement and verify the fix.
- Treat AI output as a draft that needs evaluation. Keep core ticket work available when the model is unconfigured or unavailable.

## Roadmap

### Phase 1: Browser and web foundations

**Goal:** Understand what the browser does and how a page is built before introducing a frontend framework.

**Concepts:** Semantic HTML, forms and labels, CSS selectors and layout, the DOM, events, browser execution, same-origin rules, and how a page loads static files.

**In the Support Desk:** Follow the ticket form from its HTML controls to JavaScript event handling and rendered ticket cards. Use the Network and Elements panels to connect code to browser behavior.

**Checkpoint:** Explain which parts run in the browser, what data the page submits, and how a saved ticket appears without a full page reload.

### Phase 2: JavaScript, fetch, and the single-page interface

**Goal:** Learn browser-side application flow using vanilla JavaScript.

**Concepts:** Functions, objects, arrays, modules, form data, JSON, promises and `async`/`await`, `fetch`, HTTP status handling, DOM updates, and separating UI work from network work.

**In the Support Desk:** Trace create, list, resolve, and optional reply-suggestion requests. Keep API calls and rendering understandable as separate responsibilities. Learn what a single-page application does and where routing becomes useful.

**Checkpoint:** Trace one action from a click through the request and response to the updated DOM, and explain how a failed request is shown to the user.

### Phase 3: HTTP, Flask, and API boundaries

**Goal:** Understand a backend request from arrival to response using Flask.

**Concepts:** Routes, methods, headers, JSON bodies, status codes, request parsing, validation, response serialization, app configuration, and CORS in local development.

**In the Support Desk:** Follow ticket creation from `fetch` to the Flask route, validate the submitted fields on the server, and return a clear JSON response. Relate the frontend's separate local origin to the CORS configuration.

**Checkpoint:** Explain why browser validation improves usability but server validation is required, and identify the request and response for a successful and invalid ticket submission.

### Phase 4: Python structure and maintainable backend design

**Goal:** Organize backend code around clear responsibilities without hiding the basics behind a large framework.

**Concepts:** Modules, imports, functions, exceptions, app factories, configuration, dependency boundaries, and small reusable units.

**In the Support Desk:** Keep HTTP handling, ticket rules, database access, and Gemini integration in distinct modules. Follow how values cross each boundary and why each module owns its work.

**Checkpoint:** Describe where a new ticket rule belongs and how the route can use it without containing SQL or browser-specific behavior.

### Phase 5: SQL and SQLite persistence

**Goal:** Understand relational data and persistence before using an ORM or another database.

**Concepts:** Tables, columns, primary keys, constraints, SQL queries, parameter binding, transactions, database files, and schema changes.

**In the Support Desk:** Trace ticket inserts, queue reads, and resolve updates in SQLite. Practice reading the SQL and observing what changes after restarting Flask.

**Checkpoint:** Explain how a ticket is stored, why bound parameters are used, and how a transaction affects a successful write.

### Phase 6: Debugging and verification

**Goal:** Use evidence from tools to understand behavior and find defects.

**Concepts:** Breakpoints, stepping, call stacks, variable inspection, browser Network and Console panels, backend logs, unit tests, and integration boundaries.

**In the Support Desk:** Debug JavaScript and Flask in one VS Code session. Follow a request across both processes. Run backend tests that use temporary SQLite data and simulated Gemini calls.

**Checkpoint:** Set a breakpoint on each side of one request and explain how its values change from form input to database row to JSON response.

### Phase 7: Configuration and dependable local development

**Goal:** Make local setup repeatable and keep configuration explicit.

**Concepts:** Environment variables, `.env`, `.env.example`, ignored files, process configuration, development settings, and clear startup errors.

**In the Support Desk:** Set database location, frontend origin, and optional Gemini settings explicitly. Confirm the template documents supported settings and contains no real secrets.

**Checkpoint:** Set up the app from its documented template and explain which settings are public, private, required, or optional.

### Phase 8: Security, taught in two stages

**Goal:** Recognize common web risks and understand how controls reduce them.

**Concepts:** Trust boundaries, input handling, SQL injection, cross-site scripting, authentication, authorization, password storage, session or token handling, CSRF, secret handling, rate limits, and safe error responses.

**Learning sequence:** For each selected topic, first inspect a short illustrative vulnerable example outside the runnable app and discuss the missing check and likely impact. Pause after that walkthrough. Only after the learner explicitly asks, apply the secure approach to the app and verify the control and normal workflow.

**In the Support Desk:** Use fictional data and isolated examples. Progress from protecting ticket content and API boundaries to adding login and ensuring users can only access their own tickets. Record security acceptance checks in `REQUIREMENTS.md`.

**Checkpoint:** Explain the threat, the affected boundary, the protection, and evidence that the protection works.

### Phase 9: Containerization with Docker

**Goal:** Learn how an application and its runtime are packaged and run consistently.

**Concepts:** Images, containers, Dockerfiles, build context, ports, environment configuration, volumes, and container lifecycle.

**In the Support Desk:** Containerize the Flask API and static frontend with a small setup. Persist SQLite with a volume and check what should and should not be stored in an image.

**Checkpoint:** Create and resolve a ticket, recreate the containers, and confirm the persisted ticket remains. Explain the role of each container and volume.

### Phase 10: Continuous integration

**Goal:** Automatically check changes before they are merged.

**Concepts:** Git branches and commits, workflow triggers, jobs and steps, dependency installation, automated tests, build artifacts, and secret-free CI.

**In the Support Desk:** Add a CI workflow that installs the backend dependencies and runs tests without a Gemini key. Learn to read a failed workflow and correct the underlying issue.

**Checkpoint:** Push a change, find its CI result, and confirm a deliberately failing check makes the workflow fail.

### Phase 11: Agentic AI and model integration

**Goal:** Understand the difference between a model response and an agent that uses tools under controlled rules.

**Concepts:** Model APIs, prompts, structured responses, tool definitions, tool calls, tool results, grounding, token and latency costs, privacy, error handling, and evaluation.

**In the Support Desk:** Keep the model call on the backend. Start with Gemini's available free tier and the existing fictional support articles. Trace how the model requests an article search, how the backend runs that allowed tool, and how the resulting draft is returned for human review. Do not put API keys in browser code or let a draft silently send a reply or alter a ticket.

**Checkpoint:** Explain which steps are performed by the model and which by application code. Try tickets with a matching article, no matching article, and misleading instructions; compare the results with an evaluation set.

### Phase 12: Cloud deployment, NGINX, and operations

**Goal:** Understand how a local application becomes a service reachable over the internet.

**Concepts:** DNS, cloud compute, firewall rules, Linux process management, reverse proxies, TLS and HTTPS, deployment configuration, logs, backups, restore, and service health.

**In the Support Desk:** Deploy to a small cloud host. Use NGINX to serve the static frontend and proxy `/api` to Flask over one public origin. Configure secrets in the host environment. Practice backing up and restoring the database.

**Checkpoint:** Use the deployed HTTPS URL to create and resolve a ticket, explain how NGINX routes the request, and restore a database backup in a practice environment.

### Phase 13: Database comparison and growth

**Goal:** Choose storage based on data and operational needs rather than novelty.

**Concepts:** Relational modeling, document modeling, indexes, migrations, consistency, query patterns, and tradeoffs among SQLite, PostgreSQL, and MongoDB.

**In the Support Desk:** First trace the current SQL implementation. Then compare a relational database and MongoDB in separate exercises behind the same ticket API. Keep storage-specific code behind a clear boundary.

**Checkpoint:** Run the same ticket acceptance checks against each storage exercise and explain what changed in the data model and queries.

### Phase 14: Expanding the product thoughtfully

**Goal:** Add features while preserving understandable boundaries and behavior.

**Concepts:** Client-side routing, direct links, browser history, API versioning, pagination, observability, and evaluating when a framework or library is justified.

**In the Support Desk:** Add a ticket detail URL to the existing single-page interface and make direct navigation, refresh, and Back work. Revisit frontend and backend abstractions only when a concrete need appears.

**Checkpoint:** Open a ticket URL directly, refresh it, navigate between tickets, and explain which pieces of state live in the URL, browser, API, and database.

## Progress

Use Git commits to save the roadmap and app progress. Update this file when the learning order or scope changes. Update `REQUIREMENTS.md` when an app capability or its acceptance check changes.

| Phase | Status | Notes |
| --- | --- | --- |
| 1. Browser and web foundations | In progress | Existing ticket form and static frontend |
| 2. JavaScript, fetch, and single-page interface | In progress | Ticket create, queue, resolve, and reply suggestion |
| 3. HTTP, Flask, and API boundaries | In progress | Flask JSON API and local CORS setup |
| 4. Python structure and backend design | In progress | Separate route, storage, and Gemini modules |
| 5. SQL and SQLite | In progress | Current ticket persistence |
| 6. Debugging and verification | In progress | Full-stack VS Code debugging and backend tests |
| 7. Configuration and local development | In progress | `.env` and `.env.example` |
| 8. Security | Planned | Use the two-stage walkthrough described above |
| 9. Docker | Planned | See SD-08 in `REQUIREMENTS.md` |
| 10. Continuous integration | Planned | See SD-09 in `REQUIREMENTS.md` |
| 11. Agentic AI | In progress | Optional Gemini article-search workflow; add evaluations next |
| 12. Cloud deployment and NGINX | Planned | See SD-11 in `REQUIREMENTS.md` |
| 13. Database comparison | Planned | See SD-12 in `REQUIREMENTS.md` |
| 14. Product expansion | Planned | See SD-13 and SD-14 in `REQUIREMENTS.md` |
