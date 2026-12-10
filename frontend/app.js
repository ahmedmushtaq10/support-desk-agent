import { API_BASE_URL } from "./config.js";

const form = document.querySelector("#ticket-form");
const submit = form.querySelector("[type=submit]");
const list = document.querySelector("#ticket-list");
const template = document.querySelector("#ticket-template");
const queueState = document.querySelector("#queue-state");
const queueTitle = document.querySelector("#queue-title");
const count = document.querySelector("#ticket-count");
const feedback = document.querySelector("#feedback");
const draftingNotice = document.querySelector("#drafting-notice");
const retry = document.querySelector("#retry");

// Keep a browser-side copy for rendering. The API owns the saved tickets.
const state = { tickets: [], loaded: false, geminiEnabled: false };

async function requestJson(path, options)
{
    const response = await fetch(API_BASE_URL + path, options);
    let data;

    try
    {
        data = await response.json();
    }
    catch
    {
        // A proxy or server failure can send an HTML page instead of API JSON.
        throw new Error(`The API returned an invalid response (HTTP ${response.status}).`);
    }

    // fetch resolves for HTTP errors too, so check the status before using the data.
    if (!response.ok)
    {
        if (typeof data?.error !== "string" || !data.error.trim())
            throw new Error(`The API rejected the request (HTTP ${response.status}).`);

        throw new Error(data.error);
    }

    return data;
}

function showFeedback(message, isError = false)
{
    feedback.textContent = message;
    feedback.classList.toggle("error", isError);
}

function renderTicket(ticket)
{
    const item = template.content.firstElementChild.cloneNode(true);
    const status = item.querySelector(".status");
    const resolve = item.querySelector(".resolve");
    const resolved = ticket.status === "resolved";

    if (ticket.status !== "open" && !resolved)
        throw new Error("The API returned a ticket with an unknown status.");

    // Render submitted values as text so the browser never parses them as HTML.
    item.querySelector(".ticket-id").textContent = `#${ticket.id}`;
    item.querySelector("h3").textContent = ticket.title;
    item.querySelector(".description").textContent = ticket.description;
    status.textContent = resolved ? "Resolved" : "Open";
    status.classList.toggle("resolved", resolved);
    resolve.hidden = resolved;
    resolve.addEventListener("click", () => resolveTicket(ticket.id, resolve));

    const draft = item.querySelector(".draft");
    draft.hidden = !state.geminiEnabled;
    draft.addEventListener("click", () => suggestReply(ticket.id, draft));

    return item;
}

function renderQueue()
{
    list.replaceChildren(...state.tickets.map(renderTicket));
    renderQueueSummary();
}

function renderQueueSummary()
{
    count.textContent = `${state.tickets.length} total`;
    queueState.hidden = state.tickets.length > 0;
    queueState.textContent = "No tickets yet. Create one to get started.";
}

async function loadTickets()
{
    retry.hidden = true;
    queueState.textContent = "Loading tickets…";

    try
    {
        state.tickets = await requestJson("/api/tickets");
        renderQueue();
        state.loaded = true;
        submit.disabled = false;
    }
    catch (error)
    {
        queueState.textContent = `Could not load the ticket queue. ${error.message}`;
        retry.hidden = false;
    }
}

async function loadDraftAvailability()
{
    try
    {
        const config = await requestJson("/api/config");
        if (typeof config?.gemini_enabled !== "boolean")
            throw new Error("The API response is missing a valid Gemini setting.");

        state.geminiEnabled = config.gemini_enabled;

        // The queue may already be visible when this independent request finishes.
        for (const button of list.querySelectorAll(".draft"))
            button.hidden = !state.geminiEnabled;
    }
    catch (error)
    {
        // Keep ticket management available while showing that drafting failed to load.
        draftingNotice.textContent = `Could not check whether AI drafting is available. ${error.message}`;
    }
}

async function createTicket(event)
{
    // Submit with fetch so the browser can stay on this page.
    event.preventDefault();
    if (!state.loaded || submit.disabled)
        return;

    const fields = Object.fromEntries(new FormData(form));
    submit.disabled = true;
    showFeedback("Creating ticket…");
    try
    {
        const ticket = await requestJson("/api/tickets", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(fields),
        });
        // Render the saved response, including the server-generated ID and status.
        state.tickets.unshift(ticket);
        list.prepend(renderTicket(ticket));
        renderQueueSummary();
        form.reset();
        form.elements.title.focus();
        showFeedback(`Ticket #${ticket.id} created.`);
    }
    catch (error)
    {
        showFeedback(error.message, true);
    }
    finally
    {
        submit.disabled = false;
    }
}

async function resolveTicket(id, button)
{
    const status = button.closest(".ticket").querySelector(".status");
    button.disabled = true;
    showFeedback(`Resolving ticket #${id}…`);
    try
    {
        const updated = await requestJson(`/api/tickets/${id}/resolve`, { method: "PATCH" });
        const index = state.tickets.findIndex((ticket) => ticket.id === id);
        state.tickets[index] = updated;
        const hadFocus = document.activeElement === button;
        status.textContent = "Resolved";
        status.classList.add("resolved");
        button.hidden = true;

        // Keep keyboard focus in the queue when the focused button is hidden.
        if (hadFocus)
            queueTitle.focus();

        showFeedback(`Ticket #${id} resolved.`);
    }
    catch (error)
    {
        button.disabled = false;
        showFeedback(error.message, true);
    }
}


async function suggestReply(id, button)
{
    const result = button.closest(".ticket").querySelector(".draft-result");
    button.disabled = true;
    result.hidden = true;
    showFeedback("Drafting a reply…");
    try
    {
        const data = await requestJson(`/api/tickets/${id}/draft`, { method: "POST" });
        // The response is a draft for the user to read, and it may contain markup.
        result.querySelector(".draft-text").textContent = data.draft;
        result.querySelector(".draft-sources").textContent = data.sources.length
            ? `Articles consulted: ${data.sources.join(", ")}`
            : "No matching articles.";
        result.hidden = false;
        showFeedback(`Draft ready for ticket #${id}.`);
    }
    catch (error)
    {
        showFeedback(error.message, true);
    }
    finally
    {
        button.disabled = false;
    }
}

form.addEventListener("submit", createTicket);
retry.addEventListener("click", loadTickets);
loadTickets();
loadDraftAvailability();
