import { API_BASE_URL } from "./config.js";

const form = document.querySelector("#ticket-form");
const submit = form.querySelector("[type=submit]");
const list = document.querySelector("#ticket-list");
const template = document.querySelector("#ticket-template");
const queueState = document.querySelector("#queue-state");
const queueTitle = document.querySelector("#queue-title");
const count = document.querySelector("#ticket-count");
const feedback = document.querySelector("#feedback");
const retry = document.querySelector("#retry");

const state = { tickets: [], loaded: false, geminiEnabled: false };

async function requestJson(path, options)
{
    const response = await fetch(API_BASE_URL + path, options);
    const data = await response.json();

    if (!response.ok)
        throw new Error(data.error || "The request failed.");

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

    item.querySelector(".ticket-id").textContent = `#${ticket.id}`;
    item.querySelector("h3").textContent = ticket.title;
    item.querySelector(".description").textContent = ticket.description;
    status.textContent = resolved ? "Resolved" : "Open";
    status.classList.toggle("resolved", resolved);
    resolve.hidden = resolved;
    resolve.addEventListener("click", () => resolveTicket(ticket.id, resolve));
    const draft = item.querySelector(".draft");
    draft.hidden = !state.geminiEnabled;
    if (state.geminiEnabled)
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
        const [tickets, config] = await Promise.all([
            requestJson("/api/tickets"),
            requestJson("/api/config").catch(() => ({ gemini_enabled: false })),
        ]);
        state.tickets = tickets;
        state.geminiEnabled = config.gemini_enabled;
        state.loaded = true;
        submit.disabled = false;
        renderQueue();
    }
    catch
    {
        queueState.textContent = "Could not load the ticket queue.";
        retry.hidden = false;
    }
}

async function createTicket(event)
{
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
    button.disabled = true;
    showFeedback(`Resolving ticket #${id}…`);
    try
    {
        const updated = await requestJson(`/api/tickets/${id}/resolve`, { method: "PATCH" });
        const index = state.tickets.findIndex((ticket) => ticket.id === id);
        state.tickets[index] = updated;
        const hadFocus = document.activeElement === button;
        const item = button.closest(".ticket");
        if (item)
        {
            const status = item.querySelector(".status");
            status.textContent = "Resolved";
            status.classList.add("resolved");
            button.hidden = true;
            if (hadFocus)
                queueTitle.focus();
        }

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