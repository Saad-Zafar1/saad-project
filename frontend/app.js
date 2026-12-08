const main = document.querySelector("main");
const nav = document.querySelector("nav");
const signOut = document.querySelector("#logout");
const titles = {
  resources: ["Find a campus resource", "Search and request bookings for campus labs and equipment."],
  bookings: ["My bookings", "View and manage your campus reservations."],
  notices: ["Noticeboard", "Campus resource updates and student notices."],
  admin: ["Admin requests", "Review bookings that require approval."],
};
let user = null;
let day = "";
let hour = null;
let selected = new Set();
let calendar = null;
let view = "";
let renderId = 0;

class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function api(path, data) {
  const response = await fetch(`/api/${path}`, data === undefined ? {} : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data),
  });
  let payload;
  try { payload = await response.json(); }
  catch { throw new ApiError(response.status, "CampusBook could not complete this request."); }
  if (!response.ok) throw new ApiError(response.status, payload.detail);
  return payload;
}

const html = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);

function dateLabel(value) {
  return new Intl.DateTimeFormat("en-GB", {weekday: "short", day: "numeric", month: "short", year: "numeric", timeZone: "UTC"})
    .format(new Date(`${value.slice(0, 10)}T00:00:00Z`));
}

function slot(value) {
  const clock = number => `${String(number).padStart(2, "0")}:00`;
  return `${clock(value)}–${clock(value + 1)}`;
}

function status(value) {
  return `<span class="status ${html(value)}">${html(value[0].toUpperCase() + value.slice(1))}</span>`;
}

function table(headers, rows, label) {
  return `<div class="scroll-table" tabindex="0" role="region" aria-label="${html(label)}"><table>
    <thead><tr>${headers.map(text => `<th scope="col">${html(text)}</th>`).join("")}</tr></thead>
    <tbody>${rows.join("")}</tbody></table></div>`;
}

function message(text, error = false) {
  const target = document.querySelector("#feedback");
  if (!target) return;
  target.hidden = !text;
  target.classList.toggle("error", error);
  target.textContent = text;
}

async function act(button, handler, feedbackId = "feedback") {
  button.disabled = true;
  try { await handler(); }
  catch (error) {
    if (error.status === 401 && user) {
      user = null;
      drawLogin(error.message);
      return;
    }
    if (feedbackId === "feedback") message(error.message, true);
    else {
      const target = document.getElementById(feedbackId);
      target.textContent = error.message;
      target.hidden = false;
    }
  } finally {
    button.disabled = false;
  }
}

function drawLogin(initial = "") {
  ++renderId;
  nav.hidden = true;
  signOut.hidden = true;
  main.innerHTML = `<section class="panel signin stack">
    <div><h1>Sign in</h1><p class="subhead">Access campus labs and equipment bookings.</p></div>
    <form id="signin" class="stack">
      <label class="field">Username<input name="username" autocomplete="username" maxlength="64" required></label>
      <label class="field">Password<input name="password" type="password" autocomplete="current-password" maxlength="128" required></label>
      <p id="signin-error" class="feedback error" role="alert" hidden></p>
      <button class="primary full">Sign in</button>
    </form>
  </section>`;
  if (initial) {
    const error = document.getElementById("signin-error");
    error.hidden = false;
    error.textContent = initial;
  }
  document.querySelector("#signin").addEventListener("submit", event => {
    event.preventDefault();
    const form = event.currentTarget;
    const data = Object.fromEntries(new FormData(form));
    act(form.querySelector("button"), async () => {
      await api("login", data);
      await refreshUser();
      await show();
      main.focus();
    }, "signin-error");
  });
}

async function refreshUser() {
  user = await api("me");
  day = user.today;
  hour = null;
  selected = new Set();
}

async function show(info = "") {
  if (!user) return;
  const sequence = ++renderId;
  const next = location.hash.slice(1);
  view = Object.hasOwn(titles, next) && (next !== "admin" || user.role === "admin") ? next : "resources";
  const current = view;
  nav.hidden = false;
  signOut.hidden = false;
  for (const link of nav.querySelectorAll("a")) {
    link.hidden = link.dataset.view === "admin" && user.role !== "admin";
    if (link.dataset.view === view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  const [title, description] = titles[view];
  document.title = `${title} | CampusBook`;
  main.innerHTML = `<h1>${title}</h1><p class="subhead">${description}</p>
    <p id="feedback" class="feedback" role="status" hidden></p>
    <div id="screen"><p role="status">Loading…</p></div>`;
  const screen = document.querySelector("#screen");
  try {
    const endpoints = {resources: `calendar?day=${encodeURIComponent(day)}`, bookings: "bookings",
                       notices: "notices", admin: "admin/requests"};
    const data = await api(endpoints[current]);
    if (sequence !== renderId) return;
    if (current === "resources") drawResources(screen, data);
    else if (current === "notices") drawNotices(screen, data);
    else drawBookings(screen, data, current === "admin");
    if (info) message(info);
  } catch (error) {
    if (sequence !== renderId) return;
    if (error.status === 401) { user = null; drawLogin(error.message); return; }
    screen.innerHTML = '<button type="button" class="secondary">Retry</button>';
    screen.querySelector("button").onclick = () => show();
    message(error.message, true);
  }
}

function drawResources(screen, data) {
  calendar = data;
  const options = data.available_hours;
  hour = options.includes(hour) ? hour : options[0] ?? null;
  const glyph = {Lab: "⌗", Projector: "▣", Equipment: "◇"};
  const resourceCards = data.resources.map(resource => `<label class="resource">
    <span class="icon" aria-hidden="true">${glyph[resource.kind] || "◇"}</span>
    <div><small>${html(resource.kind)} · ${html(resource.location)}</small>
    <strong>${html(resource.name)}</strong><small>${html(resource.description)}${resource.requires_approval ? " · Approval required" : ""}</small></div>
    <input type="checkbox" name="resource" value="${resource.id}" ${selected.has(resource.id) ? "checked" : ""} aria-label="${html(resource.name)}">
  </label>`).join("");
  screen.innerHTML = `<div class="layout">
    <section class="panel stack" aria-label="Resource calendar">
      <label class="field">Date<input id="day" type="date" value="${html(day)}" min="${html(user.today)}"></label>
      <div class="cards">${resourceCards}</div>
      <div id="calendar-table"></div>
    </section>
    <section class="panel stack" aria-labelledby="request-title">
      <h2 id="request-title">Booking request</h2>
      <form class="stack" id="booking-form">
        <div class="field"><p class="label">Selected resources</p><div class="selection" id="selection"></div></div>
        <label class="field">Time<select name="hour" required ${options.length ? "" : "disabled"}>
          ${options.length ? options.map(option => `<option value="${option}" ${option === hour ? "selected" : ""}>${slot(option)}</option>`).join("") : '<option>No future slots today</option>'}
        </select></label>
        <label class="check"><input type="checkbox" name="waitlist" checked> Join waitlist if unavailable</label>
        <details>
          <summary>Maximum resource claims</summary>
          <p class="muted">Optional totals for the Banker’s safety check. Leave blank to use only your selected resources.</p>
          <div class="claims">${["Labs", "Projectors", "Equipment"].map((label, index) =>
            `<label>${label}<input type="number" min="0" max="2" name="claim${index}"></label>`).join("")}</div>
        </details>
        <button class="primary full" ${options.length ? "" : "disabled"}>Request booking</button>
      </form>
    </section>
  </div>`;
  const dateInput = screen.querySelector("#day");
  const maxDate = new Date(`${user.today}T00:00:00Z`);
  maxDate.setUTCDate(maxDate.getUTCDate() + 90);
  dateInput.max = maxDate.toISOString().slice(0, 10);
  dateInput.onchange = () => {
    if (!dateInput.value || !dateInput.reportValidity()) return;
    day = dateInput.value;
    show().then(() => document.querySelector("#day")?.focus());
  };
  for (const box of screen.querySelectorAll('input[name="resource"]')) box.onchange = () => {
    const id = Number(box.value);
    if (box.checked) selected.add(id);
    else selected.delete(id);
    drawSelection();
  };
  const form = screen.querySelector("#booking-form");
  form.elements.hour.onchange = () => {
    hour = Number(form.elements.hour.value);
    drawSelection();
  };
  form.onsubmit = event => {
    event.preventDefault();
    if (!selected.size) { message("Select at least one resource.", true); return; }
    act(form.querySelector("button"), async () => {
      const byType = [0, 0, 0];
      for (const id of selected) byType[Math.floor((id - 1) / 2)]++;
      const maximum = byType.map((count, index) => {
        const value = form.elements[`claim${index}`].value;
        return value === "" ? count : Number(value);
      });
      const result = await api("bookings", {
        day, hour, resources: [...selected], maximum, waitlist: form.elements.waitlist.checked,
      });
      selected.clear();
      location.hash = "bookings";
      await show(`Booking ${result.state}.`);
    });
  };
  drawSelection();
}

function drawSelection() {
  const data = calendar;
  const choices = data.resources.filter(resource => selected.has(resource.id));
  document.querySelector("#selection").innerHTML = choices.length
    ? `<ul>${choices.map(resource => `<li>${html(resource.name)}</li>`).join("")}</ul>`
    : '<p class="muted">Select one or more resources.</p>';
  const names = new Map(data.resources.map(resource => [resource.id, resource.name]));
  const rows = data.hours.map(time => {
    const busy = data.occupied.filter(entry => entry.hour === time);
    const reserved = busy.map(entry => names.get(entry.resource_id));
    return `<tr><td>${slot(time)}</td><td>${reserved.length ? html(reserved.join(", ")) : "—"}</td>
      <td>${data.resources.length - busy.length} of ${data.resources.length}</td></tr>`;
  });
  document.querySelector("#calendar-table").innerHTML =
    `<h2>Availability · ${html(dateLabel(day))}</h2>` +
    table(["Time", "Reserved", "Available"], rows, "Availability by time");
}

function drawBookings(screen, rows, review) {
  const controls = row => {
    if (review && row.state === "pending")
      return `<button class="secondary" data-id="${row.id}" data-action="approve">Approve</button>
              <button class="secondary" data-id="${row.id}" data-action="reject">Reject</button>`;
    if (!review && ["confirmed", "pending", "waitlisted"].includes(row.state))
      return `<button class="secondary" data-id="${row.id}" data-action="cancel">${row.state === "waitlisted" ? "Withdraw" : "Cancel"}</button>`;
    return "—";
  };
  const output = rows.map(row =>
    `<tr><td>${html(dateLabel(row.day))}</td><td>${slot(row.hour)}</td><td>${html(row.resource_names.join(", "))}</td>
      ${review ? `<td>${html(row.username)}</td>` : ""}
      <td>${status(row.state)}</td><td><div class="actions">${controls(row)}</div></td></tr>`);
  const headers = review ? ["Date", "Time", "Resources", "Requester", "Status", "Action"]
                         : ["Date", "Time", "Resources", "Status", "Action"];
  screen.innerHTML = `<section class="panel records">${rows.length ? table(headers, output, review ? "Approval requests" : "My bookings") :
    `<p class="muted">${review ? "No approval requests yet." : "You have no bookings yet."}</p>`}</section>`;
  for (const button of screen.querySelectorAll("button[data-action]")) button.onclick = () => {
    const {id, action} = button.dataset;
    act(button, async () => {
      await (review ? api(`admin/requests/${id}`, {action}) : api(`bookings/${id}/cancel`, {}));
      await show("Booking updated.");
    });
  };
}

function drawNotices(screen, rows) {
  screen.innerHTML = `<div class="layout"><section class="panel notice-grid" aria-label="Recent notices">
    ${rows.length ? rows.map(notice => `<article class="notice">
      <h3>${html(notice.title)}</h3><p>${html(notice.body)}</p>
      <small>${html(notice.author)} · ${html(dateLabel(notice.created_at))}</small></article>`).join("") :
      '<p class="muted">No notices yet.</p>'}</section>
    <form id="notice-form" class="panel stack">
      <h2>Post a notice</h2>
      <label class="field">Title<input name="title" maxlength="100" required></label>
      <label class="field">Message<textarea name="body" rows="4" maxlength="1000" required></textarea></label>
      <button class="primary">Post notice</button>
    </form></div>`;
  screen.querySelector("#notice-form").onsubmit = event => {
    event.preventDefault();
    const form = event.currentTarget;
    act(form.querySelector("button"), async () => {
      await api("notices", Object.fromEntries(new FormData(form)));
      await show("Notice posted.");
    });
  };
}

signOut.onclick = () => act(signOut, async () => {
  await api("logout", {});
  user = null;
  document.title = "CampusBook";
  drawLogin();
});
window.addEventListener("hashchange", () => {
  if (user && location.hash !== "#main" && location.hash.slice(1) !== view) show().then(() => main.focus());
});
try {
  await refreshUser();
  await show();
} catch (error) {
  drawLogin(error.status !== 401 ? error.message : "");
}
