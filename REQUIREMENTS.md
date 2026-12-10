# Support Desk Requirements

The first release lets one local user record a support issue, find it in a queue, and mark it resolved. The core ticket workflow runs without an AI account. This tracker records what exists, what still needs verification, and the proposed order of future work.

- **Implemented** means the feature exists in the app.
- **Verify** means the code exists, but an acceptance check is still open.
- **Next** means a proposed priority. **Later** means it is outside the current release.

## Implemented

| ID | Requirement | Acceptance check |
| --- | --- | --- |
| SD-01 | Create a ticket | Submit a title of 1–100 characters and a description of 1–2,000 characters. The API returns `201 Created` with a unique ID, a creation timestamp, and status `open`. The ticket appears in the queue without reloading. |
| SD-02 | View the ticket queue | Open the page and see saved tickets newest first. An empty queue explains how to create the first ticket. |
| SD-03 | Resolve a ticket | Choose **Mark resolved**. The ticket stays visible with status **Resolved**. |
| SD-04 | Validate input on the server | Send a blank or all-spaces title directly to the API. It returns `400`, and no ticket is saved. |
| SD-05 | Store tickets in SQLite | Restart Flask and reload the page. The ticket and its status are still there. |
| SD-06 | Run the frontend and API separately | Serve the HTML, CSS, and vanilla JavaScript on port 8000 and Flask on port 5001. The ticket flow works from the configured frontend origin. |
| SD-07 | Offer optional Gemini reply drafting | With Gemini configured, a simulated model call can request one article search and return a draft and the article titles consulted. The draft is for review. The app neither sends the reply nor changes ticket status. With Gemini disabled, the core ticket flow still works. |

## Verification still open

- [ ] **SD-07 · Live Gemini API.** With a valid API key on the backend, try a fictional ticket about an expired password reset link. Confirm a draft appears with the relevant article. Try an issue outside the sample articles and check that the draft asks for more information. Automated tests currently simulate Gemini.

## Next

These are proposed in order. Each item has a check you can run before moving on.

- [ ] **SD-08 · Docker.** Run the app in containers and persist SQLite on a volume. Create and resolve a ticket, recreate the containers, and confirm the ticket is still resolved.
- [ ] **SD-09 · Continuous integration.** Run the backend tests on pushes and pull requests without a Gemini key. Confirm a failing test causes the check to fail.
- [ ] **SD-10 · Login and ticket access.** Start with two test users. Confirm each can see and resolve their own tickets and cannot read or resolve the other user's ticket via the API.
- [ ] **SD-11 · Cloud deployment with NGINX.** Serve the frontend over HTTPS and proxy API requests to Flask on a cloud host. Confirm the create and resolve workflow works at the deployed URL, then practice restoring SQLite from a backup.

## Later

- [ ] **SD-12 · Compare database approaches.** Try an ORM after tracing the existing SQL. Compare SQLite with PostgreSQL and MongoDB in separate exercises using the same ticket API. Verify the same create, list, and resolve behavior with each storage implementation.
- [ ] **SD-13 · Shareable ticket URLs.** Extend the existing single-page interface with a ticket detail view. Verify that opening a ticket URL directly, refreshing it, and using Back all work.
- [ ] **SD-14 · Evaluate AI replies.** Create a repeatable set of fictional tickets covering relevant articles, missing answers, and misleading instructions. Check that drafts stay grounded in articles and that the agent only uses its allowed search tool.

Ticket assignment, email, and attachments are outside the current plan. Keep the frontend, API, and storage responsibilities separate as features grow. When a requirement is implemented, move it to the implemented table and record any remaining checks under **Verification still open**.