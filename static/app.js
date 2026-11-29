"use strict";

const STATUSES = ["new", "contacted", "won", "lost"];

const filterLabel = document.getElementById("filter-label");
const filterStatus = document.getElementById("filter-status");
const filterPlatform = document.getElementById("filter-platform");
const filterQ = document.getElementById("filter-q");
const leadList = document.getElementById("lead-list");
const listMessage = document.getElementById("list-message");
const form = document.getElementById("lead-form");
const submitButton = document.getElementById("submit-button");
const formStatus = document.getElementById("form-status");
const formErrors = document.getElementById("form-errors");

let latestLeadsRequest = 0; // so an old, slow answer can never replace a newer one

// Talk to the API. Returns {ok, status, data}. fetch itself throws on a network failure.
async function api(path, options) {
  const response = await fetch(path, options);
  let data = null;
  if (response.status !== 204) {
    try { data = await response.json(); } catch (e) { data = null; }
  }
  return { ok: response.ok, status: response.status, data: data };
}

// Make an element. Text goes in with textContent, so it is ALWAYS shown as plain text.
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function errorText(result, fallback) {
  if (result.data && Array.isArray(result.data.errors)) return result.data.errors.join(" ");
  return fallback;
}

async function loadStats() {
  try {
    const result = await api("/api/stats");
    if (!result.ok) return;
    const s = result.data;
    document.getElementById("stat-total").textContent = s.total;
    document.getElementById("stat-hot").textContent = s.by_label.hot;
    document.getElementById("stat-warm").textContent = s.by_label.warm;
    document.getElementById("stat-cold").textContent = s.by_label.cold;
    document.getElementById("stat-average").textContent = s.average_score;
  } catch (e) {
    listMessage.textContent = "Could not load the stats. Is the server running?";
  }
}

function renderLead(lead) {
  const card = el("li", "lead-card");

  const head = el("div", "lead-head");
  head.appendChild(el("h3", "", lead.name));
  head.appendChild(el("span", "badge badge-" + lead.label, lead.label + " " + lead.score));
  card.appendChild(head);

  const meta = [lead.business, lead.platform, lead.city].filter(function (x) { return x; });
  card.appendChild(el("p", "meta", meta.join(" · ")));
  card.appendChild(el("p", "post", lead.post_text));
  if (lead.contact) card.appendChild(el("p", "contact", "Contact: " + lead.contact));

  const actions = el("div", "actions");

  const statusLabel = el("label", "", "Status ");
  const select = document.createElement("select");
  select.setAttribute("aria-label", "Status for " + lead.name);
  STATUSES.forEach(function (status) {
    const option = el("option", "", status);
    option.value = status;
    option.selected = status === lead.status;
    select.appendChild(option);
  });
  select.addEventListener("change", function () { updateStatus(lead.id, select.value); });
  statusLabel.appendChild(select);
  actions.appendChild(statusLabel);

  const deleteButton = el("button", "danger", "Delete");
  deleteButton.type = "button";
  deleteButton.addEventListener("click", function () { deleteLead(lead.id); });
  actions.appendChild(deleteButton);

  card.appendChild(actions);
  return card;
}

async function loadLeads() {
  const thisRequest = ++latestLeadsRequest;
  const params = new URLSearchParams();
  if (filterLabel.value) params.set("label", filterLabel.value);
  if (filterStatus.value) params.set("status", filterStatus.value);
  if (filterPlatform.value) params.set("platform", filterPlatform.value);
  if (filterQ.value.trim()) params.set("q", filterQ.value.trim());

  try {
    const result = await api("/api/leads?" + params.toString());
    if (thisRequest !== latestLeadsRequest) return; // a newer request was made
    if (!result.ok) {
      listMessage.textContent = "Could not load the leads.";
      return;
    }
    leadList.replaceChildren();
    result.data.forEach(function (lead) { leadList.appendChild(renderLead(lead)); });
    listMessage.textContent = result.data.length === 0
      ? "No leads match these filters."
      : result.data.length + " lead(s)";
  } catch (e) {
    if (thisRequest !== latestLeadsRequest) return;
    listMessage.textContent = "Could not reach the server.";
  }
}

function refresh() {
  return Promise.all([loadStats(), loadLeads()]);
}

async function updateStatus(id, status) {
  try {
    const result = await api("/api/leads/" + id, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: status }),
    });
    if (!result.ok) listMessage.textContent = errorText(result, "Could not change the status.");
  } catch (e) {
    listMessage.textContent = "Could not reach the server.";
  }
  await refresh(); // also puts the dropdown back if the save failed
}

async function deleteLead(id) {
  if (!confirm("Are you sure?")) return;
  try {
    const result = await api("/api/leads/" + id, { method: "DELETE" });
    if (!result.ok && result.status !== 404) {
      listMessage.textContent = errorText(result, "Could not delete the lead.");
    }
  } catch (e) {
    listMessage.textContent = "Could not reach the server.";
  }
  await refresh();
}

form.addEventListener("submit", async function (event) {
  event.preventDefault();
  formErrors.replaceChildren();
  formStatus.textContent = "";

  const body = {};
  new FormData(form).forEach(function (value, key) { body[key] = value; });

  submitButton.disabled = true;
  submitButton.textContent = "Saving...";
  try {
    const result = await api("/api/leads", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (result.ok) {
      form.reset();
      formStatus.textContent = "Lead saved.";
      await refresh();
    } else {
      const errors = (result.data && result.data.errors) || ["Something went wrong."];
      errors.forEach(function (message) { formErrors.appendChild(el("li", "", message)); });
    }
  } catch (e) {
    formErrors.appendChild(el("li", "", "Could not reach the server."));
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Add lead";
  }
});

[filterLabel, filterStatus, filterPlatform].forEach(function (select) {
  select.addEventListener("change", loadLeads);
});

let searchTimer = null;
filterQ.addEventListener("input", function () {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadLeads, 300); // wait until the person stops typing
});

refresh();
