const $ = (s) => document.querySelector(s);
const esc = (x) =>
  String(x ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const paths = {
  home: "M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-8H9v8H4a1 1 0 0 1-1-1Z",
  requests: "M4 5h16v15H4z M8 2v6m8-6v6M8 12h8m-8 4h5",
  reviews:
    "M9 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-8M8 11l4 4L21 4",
  inbox: "M3 14 6 4h12l3 10v6H3z M3 14h5l2 3h4l2-3h5",
  knowledge: "M12 6Q6 3 2 5v14q4-2 10 1 6-3 10-1V5q-4-2-10 1v14",
  activity: "M2 12h5l3-9 4 18 3-9h5",
  lab: "M9 3h6m-5 0v6L4 19q-1 2 2 2h12q3 0 2-2L14 9V3M7 14h10",
  bell: "M6 9a6 6 0 0 1 12 0q0 6 3 8H3q3-2 3-8m4 11q2 2 4 0",
  down: "m7 10 5 5 5-5",
  next: "m10 7 5 5-5 5",
  arrow: "M4 12h16m-6-6 6 6-6 6",
  up: "M12 20V4m-6 6 6-6 6 6",
  plus: "M12 5v14M5 12h14",
  close: "m6 6 12 12M6 18 18 6",
  menu: "M3 6h18M3 12h18M3 18h18",
  Bug: "M8 8a4 4 0 1 1 8 0M7 9h10v6a5 5 0 0 1-10 0zM12 14v6M4 6l3 4m10 0 3-4M3 13h4m10 0h4M4 20l4-3m8 0 4 3",
  Feature: "M9 18v-2a7 7 0 1 1 6 0v2H9m1 3h4",
  Enhancement:
    "M12 3q1 8 9 9-8 1-9 9-1-8-9-9 8-1 9-9ZM19 2v5m-2.5-2.5h5M5 18v4m-2-2h4",
  Operations:
    "M3 7h5m4 0h9M3 17h10m4 0h4M12 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0m5 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
  Duplicate: "M8 8h12v12H8zM4 16V4h12",
  Unclear: "M8 8a4 4 0 1 1 6 3q-2 1-2 4m0 4v1",
  scenario: "M3 5h18v14H3z M9 5v14 M13 9h4m-4 5h2",
  check: "m4 12 5 5L20 6",
  switch: "m8 9 4-4 4 4M8 15l4 4 4-4",
};
const icon = (k, size = 18) =>
  `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[k]}"/></svg>`;
const logo = `<svg width="31" height="31" viewBox="0 0 32 32" fill="none"><path d="M2 16 13 3h13L15 16H2Z" fill="#ff7946"/><path d="m2 29 11-13h13L15 29Z" fill="#ef5225"/><path d="M17 19h8l6 10H18l-3-5Z" fill="#c53a15"/></svg>`;
function landscape() {
  let lines = "";
  for (let j = 0; j < 3; j++) {
    for (let n = 0; n < 40; n++) {
      let d = "";
      for (let x = 0; x <= 1040; x += 8) {
        const h =
          157 +
          j * 57 +
          (0.97 - x / 1000) * 124 +
          n * 3.1 +
          26 * Math.sin(x / 73 + j * 2 + n * 0.022) +
          12 * Math.sin(x / 43 + j * 3 + n * 0.017);
        d += (x ? "L" : "M") + x + " " + h.toFixed(1);
      }
      lines += `<path d="${d}" fill="none" stroke="${["#ed9659", "#f47a3f", "#ea5820"][j]}" stroke-width="1.25"/>`;
    }
  }
  return `<svg class="landscape" viewBox="0 0 1000 300" preserveAspectRatio="xMaxYMid slice"><defs><linearGradient id="sun" x2="0" y2="1"><stop stop-color="#ff864f"/><stop offset="1" stop-color="#ffb17e"/></linearGradient><linearGradient id="fade"><stop offset=".22" stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="white"/></linearGradient><mask id="m"><rect width="1000" height="300" fill="url(#fade)"/></mask></defs><circle cx="868" cy="111" r="59" fill="url(#sun)"/><g mask="url(#m)">${lines}</g><g fill="none" stroke="#aa532d" stroke-linecap="round" stroke-width="1.6"><path d="M728 99q7-2 12 4 3-8 12-9m-48 25q5-1 8 3 3-6 9-6m48-44q4-1 7 2 2-5 8-5"/></g></svg>`;
}
const art = landscape();
let state,
  current,
  tab = "Overview",
  busy = false,
  toastTimer;
const names = {
  home: "Home",
  requests: "Requests",
  reviews: "Reviews",
  inbox: "Inbox",
  knowledge: "Knowledge",
  activity: "Activity",
  lab: "Demo lab",
};
const labels = {
  amend: "Propose new scope",
  separate: "Separate request",
  keep: "Keep original",
  accept: "Accept revision",
  approve: "Approve PRD",
  revise: "Request changes",
  merge: "Merge in sandbox",
  reject: "Reject PR",
  block: "Mark blocked",
  unblock: "Clear blocker",
  done: "Record delivery",
  retry: "Retry investigation",
  confirm: "Confirm resolved",
  reopen: "Reopen",
  correct: "Correct classification",
};
const route = () => location.hash.slice(1) || "home";
const time = (t) =>
  new Date(t * 1000).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
function age(t) {
  const d = Date.now() / 1000 - t;
  return d < 60
    ? "Just now"
    : d < 3600
      ? Math.floor(d / 60) + "m ago"
      : d < 86400
        ? Math.floor(d / 3600) + "h ago"
        : Math.floor(d / 86400) + "d ago";
}
const who = (u) => state.people[u]?.[0] || "Relay AI";
const avatar = (u) =>
  u === "relay"
    ? `<span class="bot">${icon("Enhancement", 20)}</span>`
    : `<span class="avatar ${u}">${who(u)
        .split(" ")
        .map((w) => w[0])
        .join("")}</span>`;
const type = (k) => `<span class="type ${k}">${icon(k, 19)}</span>`;
const tag = (s) => `<span class="tag ${s}"><i class="dot"></i>${s}</span>`;
const btn = (action, text, cls = "") =>
  `<button type="button" class="btn ${cls}" data-do="${action}">${text}</button>`;
const empty = (t) => `<div class="empty">${t}</div>`;
function layout(body) {
  let page = current ? "requests" : route();
  let unread = state.notices.filter((n) => !n.seen).length;
  let reviews = reviewList().length;
  let nav = (k) =>
    `<a class="nav ${page === k ? "active" : ""}" href="#${k}">${icon(k, 19)}${names[k]}${k === "reviews" && reviews ? `<span class="count">${reviews}</span>` : k === "inbox" && unread ? `<span class="count">${unread}</span>` : ""}</a>`;
  let user = state.user;
  $("#app").innerHTML = `<aside><a class="brand" href="#home">${logo}Relay</a>
 <div class="group">Workspace</div>${["home", "requests", "reviews", "inbox"].map(nav).join("")}
 <div class="group">Explore</div>${["knowledge", "activity", "lab"].map(nav).join("")}
 <div class="grow"></div><div class="online row"><i class="dot"></i>Sandbox connected</div>
 <button class="row profile" data-do="profile" title="Switch account">${avatar(user)}<div class="grow"><b>${who(user)}</b><br><small>${state.people[user][1]}</small></div>${icon("switch", 17)}</button></aside>
 <main><header class="row between"><div class="crumb"><button class="mobile icon" data-do="menu" aria-label="Menu">${icon("menu")}</button>${icon(page)}<a href="#${page}"><b>${names[page]}</b></a>${current ? icon("next", 14) + "R-" + current.id : ""}</div>
 <div class="row"><span class="row online"><i class="dot"></i>${state.model ? "Model enabled" : "Local AI"}</span><a href="#inbox" aria-label="Inbox" class="icon">${icon("bell", 20)}${unread ? '<i class="alert"></i>' : ""}</a>
 <button data-do="profile" aria-label="Switch account">${avatar(user)}</button></div></header>
 <div class="content">${body}</div></main>`;
}
function composer(reply = false) {
  return `<form class="composer" id="compose"><textarea aria-label="${reply ? "Reply" : "New request"}" name="text" required maxlength="4000" placeholder="${reply ? "Share more context or answer Relay…" : "Describe a problem or suggest a feature…"}"></textarea><div class="row between">
 ${reply ? "<small>⌘ / Ctrl + Enter</small>" : `<a class="link" href="#lab">${icon("lab", 16)}Try a scenario</a>`}
 <button class="btn primary">${reply ? "Send" : "Create request"} ${icon(reply ? "up" : "arrow", 16)}</button></div></form>`;
}
function table(cases) {
  return cases.length
    ? `<div class="table"><div class="item head"><span>Request</span><span>Status</span><span>Requester</span><span>Updated</span></div>${cases
        .map(
          (
            c,
          ) => `<a href="#case/${c.id}" class="item"><div class="row subject grow">${type(c.kind)}<div class="grow"><div class="truncate">${esc(c.title)}</div><small>R-${c.id} &nbsp;·&nbsp; ${c.kind}</small></div></div>
 ${tag(c.status)}<div class="muted row small">${avatar(c.owner)}${who(c.owner).split(" ")[0]}</div><span class="muted small">${age(c.updated)}</span></a>`,
        )
        .join("")}</div>`
    : empty("No requests here yet.");
}
function home() {
  const hour = new Date().getHours(),
    greeting = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
  return `<section class="hero">${art}<h1>Good ${greeting}, ${who(state.user).split(" ")[0]}</h1><p>What can I help you resolve today?</p>${composer()}</section>
 <div class="recent row between"><h2>Recent requests</h2><a class="link" href="#requests">View all ${icon("arrow", 16)}</a></div>${table(state.cases.slice(0, 6))}`;
}
function reviewList() {
  return state.cases.filter((c) =>
    ["Approval", "Conflict", "Review PR", "Verify"].includes(c.status),
  );
}
function list(page) {
  let cases = page === "reviews" ? reviewList() : state.cases;
  let title = `<div class="row between"><h1>${names[page]}</h1><a href="#home" class="btn primary">${icon("plus", 16)}New request</a></div>`;
  let select = (id, title, options) =>
    `<select aria-label="${title}" id="${id}"><option value="">${title}</option>${[...new Set(options)].map((k) => `<option>${k}</option>`).join("")}</select>`;
  return (
    title +
    `<div class="toolbar row"><input type="search" class="grow" id="query" placeholder="Search requests…" aria-label="Search">${select(
      "status",
      "All statuses",
      cases.map((c) => c.status),
    )}${select("owner", "Everyone", ["My requests", "Waiting on me"])}</div><div id="results">${table(cases)}</div>`
  );
}
function filter() {
  let cases = route() === "reviews" ? reviewList() : state.cases;
  let q = $("#query").value.toLowerCase(),
    s = $("#status").value,
    u = $("#owner").value;
  $("#results").innerHTML = table(
    cases.filter(
      (c) =>
        (!s || s === c.status) &&
        (!u ||
          (u === "My requests"
            ? c.owner === state.user
            : c.waiting.includes(state.user))) &&
        ("r-" + c.id + " " + c.title + " " + c.kind).toLowerCase().includes(q),
    ),
  );
}
const hints = [
  "Reply with “Mumbai, July 12. Settled shows 13,000, ledger says 10,000.” Review the patch as Sam.",
  "Explain the bottleneck, agree on an outcome and choose a pilot. Switch to Alex for PRD approval.",
  "Compare Retail, Pilot and Support at 7 PM IST. Each follows a different path.",
  "Start as Alex. Switch to Nina and propose “Send weekly reports only to supervisors.” Review both versions.",
  "Run the net-report regression. Inspect the failed test and the engineering handoff.",
];
function explore(page) {
  if (page === "lab")
    return `<h1>Demo lab</h1><p class="muted">Start a fresh request in the sandbox. Each run saves a real case and skips duplicate matching.</p><div class="grid">${state.scenarios.map(([n, q], i) => `<section class="card"><small>SCENARIO 0${i + 1}</small><h3>${n}</h3><p>${q}</p><small>${hints[i]}</small>${btn("scenario-" + i, "Start scenario " + icon("arrow", 16))}</section>`).join("")}</div>`;
  if (page === "knowledge")
    return `<h1>Knowledge</h1><p class="muted">Workspace references and decisions from previous requests.</p><div class="grid">${state.docs.map(([n, k, b, active]) => `<div class="card"><small>${active ? "ACTIVE" : "SUPERSEDED · EXCLUDED"}</small><h3>${n}</h3><p>${b}</p></div>`).join("")}</div><h2 class="recent">Past decisions</h2>${table(state.cases.filter((c) => c.versions.length || c.resolution || c.correction))}`;
  let inbox = page === "inbox",
    events = inbox
      ? state.notices
      : state.cases
          .flatMap((c) => c.events.map((e) => ({ ...e, request: c.id })))
          .sort((a, b) => b.at - a.at);
  return `<div class="row between"><h1>${names[page]}</h1>${inbox ? btn("read", "Mark all read") : ""}</div>${events.map((e) => `<a class="feed" href="#case/${e.request}">${avatar(e.actor || "relay")}<div class="grow"><small>R-${e.request} · ${inbox ? (e.seen ? "Read" : "New") : who(e.actor) + " · " + e.type} · ${time(e.at)}</small><p>${esc(e.text)}</p></div></a>`).join("") || empty("All caught up.")}`;
}
const block = (title, text) =>
  `<div><h4>${esc(title)}</h4><p>${esc(text)}</p></div>`;
const code = (title, raw) =>
  `<div><h4>${title}</h4><pre>${esc(typeof raw === "string" ? raw : JSON.stringify(raw, null, 2))}</pre></div>`;
const facts = (obj) =>
  Object.entries(obj)
    .map(([k, v]) => block(k, v))
    .join("");
function details(c) {
  if (tab === "Timeline")
    return c.events
      .slice()
      .reverse()
      .map(
        (e) =>
          `<div><small>${who(e.actor)} · ${e.type} · ${time(e.at)}</small>${e.type === "tool" ? `<pre>${esc(e.text)}</pre>` : `<p>${esc(e.text)}${e.type === "model" ? " · " + e.ms + " ms · " + e.tokens + " tokens" : ""}</p>`}${e.attempt ? code("Archived attempt", e.attempt) : ""}${e.evidence ? code("Previous evidence", e.evidence) : ""}</div>`,
      )
      .join("");
  if (tab === "Evidence") {
    let e = c.evidence;
    return (
      (e?.route
        ? `<h3>Sample API · ${e.route}</h3>${block("Observed vs expected", "₹" + e.actual.toLocaleString("en-US") + " vs ₹" + e.expected.toLocaleString("en-US"))}${code("Application logs", e.logs.join("\n"))}${code("Ledger records", e.records.map((r) => r.id + "    " + r.state.padEnd(10) + r.amount).join("\n"))}${code("Source · service.py", e.source.join("\n"))}`
        : e
          ? code("Sample calling API", e)
          : "") +
        c.knowledge.map((d) => block(d.title, d.body)).join("") +
        facts(c.facts) || empty("No evidence yet.")
    );
  }
  if (tab === "Pull request") {
    let p = c.patch;
    return `<div class="row between"><h3>Sandbox PR · R-${c.id}</h3>${tag(p.state)}</div>${block("Count only settled payments", p.branch + " → " + p.base + " · " + p.head.slice(0, 8))}${code("Proposed changes", p.diff)}${code(p.passed ? "Checks passed" : "Checks failed", p.tests)}<small>Local Git repository · ${p.repository}</small>`;
  }
  if (tab === "Tickets")
    return c.tickets
      .map(
        (t, i) =>
          `<div><div class="row between"><h3>R-${c.id}.${i + 1} · ${t.title}</h3>${tag(t.state)}</div><p>${esc(t.body)}</p><small>Sam Taylor${t.depends ? " · Depends on ticket 1" : ""}</small>${t.evidence ? block("Delivery", t.evidence) : ""}</div>`,
      )
      .join("");
  if (tab === "PRD") {
    return c.versions
      .map(
        (
          v,
          i,
        ) => `<details ${i === c.versions.length - 1 ? "open" : ""}><summary>PRD v${i + 1} · ${v.approved ? "Approved by " + who(v.approved) : who(v.by)}</summary><small>${time(v.at)}</small>
  <div class="stack">${Object.entries(v.sections)
    .map(([k, t]) =>
      Array.isArray(t)
        ? `<div><h4>${k}</h4><ul>${t.map((a) => `<li>${esc(a)}</li>`).join("")}</ul></div>`
        : block(k, t),
    )
    .join(
      "",
    )}</div>${v.superseded_tickets ? code("Superseded tickets", v.superseded_tickets) : ""}</details>`,
      )
      .reverse()
      .join("");
  }
  let linked = state.cases.find((o) => o.id === c.linked);
  return (
    (c.conflict
      ? `<h3>Conflicting decisions</h3>${c.conflict.fields.map((k) => block("Original · " + k, c.conflict.before[k]) + block(who(c.conflict.by) + " · " + k, c.conflict.proposed[k])).join("")}<hr>`
      : "") +
    `<div class="row">${type(c.kind)}<h3>${c.kind}</h3></div>${block("Classification", c.reason)}
 ${c.waiting.length ? block("Waiting on", c.waiting.map(who).join(" or ")) : ""}
 ${linked ? `<a class="link" href="#case/${linked.id}">Original R-${linked.id} · ${linked.status} →</a>` : ""}
 ${c.blocker ? block("Blocker", c.blocker) : ""}
 ${c.patch ? btn("tab-Pull request", c.patch.passed ? "View local pull request" : "Inspect failed patch") : ""}
 ${c.versions.length ? btn("tab-PRD", "Read PRD v" + c.versions.length) : ""}
 ${c.evidence ? btn("tab-Evidence", "Inspect evidence") : ""}
 <hr>${facts(c.facts)}
 ${c.related.map((o) => `<a href="#case/${o.id}" class="wait">Related · R-${o.id} · ${esc(o.title)}<br>${esc(o.lesson)}${o.prior_scope ? block("Previous scope", o.prior_scope) : ""}</a>`).join("")}
 <small>Last action ${c.last_ms} ms · Revision ${c.rev}</small>`
  );
}
function casePage(c) {
  let tabs = [
    "Overview",
    ...(c.patch ? ["Pull request"] : []),
    ...(c.versions.length ? ["PRD"] : []),
    ...(c.tickets.length ? ["Tickets"] : []),
    "Evidence",
    "Timeline",
  ];
  if (!tabs.includes(tab)) tab = "Overview";
  let actions = c.actions.filter((a) => a !== "reply");
  let waiting = c.waiting.length && !c.waiting.includes(state.user);
  let events = c.events.filter((e) =>
    ["message", "reply", "action", "reminder"].includes(e.type),
  );
  return `<div class="row">${tag(c.status)}<span class="muted small">Opened by ${who(c.owner)} · ${time(c.created)}</span></div>
 <h1 class="case-title">${esc(c.title)}</h1>
 <div class="split"><section class="panel"><h3 class="bar">Conversation</h3>
 <div class="chat">${events.map((e) => `<article class="message">${avatar(e.actor)}<div class="grow"><div class="row"><b>${who(e.actor)}</b><small>${age(e.at)}</small></div><p>${esc(e.text)}</p></div></article>`).join("")}</div>
 <div class="controls">
 ${waiting ? `<div class="wait row between"><span>Waiting on ${c.waiting.map(who).join(" or ")}</span>${btn("profile", state.demo ? "Switch role" : "Switch user")}</div>` : ""}
 ${actions.length ? `<div class="row wrap">${actions.map((a) => btn(a, a === "done" && c.tickets.length ? "Complete next ticket" : labels[a], ["approve", "merge", "confirm", "done", "accept", "unblock"].includes(a) ? "primary" : "")).join("")}</div>` : ""}
 ${c.actions.includes("reply") ? composer(true) : ""}</div></section>
 <section class="panel"><div class="tabs">${tabs.map((t) => `<button class="${t === tab ? "chosen" : ""}" data-do="tab-${t}">${t}</button>`).join("")}</div>
 <div class="details"><div class="stack">${details(c)}</div></div></section></div>`;
}
function render() {
  const page = route();
  current = state.cases.find((c) => page === "case/" + c.id);
  if (!current && !names[page]) {
    location.hash = "home";
    return;
  }
  layout(
    current
      ? casePage(current)
      : page === "home"
        ? home()
        : ["requests", "reviews"].includes(page)
          ? list(page)
          : explore(page),
  );
  if (current) $(".chat").scrollTop = $(".chat").scrollHeight;
}
function modal(title, content) {
  let d = $("#modal");
  d.innerHTML = `<div class="stack"><div class="row between"><h2>${title}</h2>${state.user ? `<button class="icon" data-do="close" aria-label="Close">${icon("close")}</button>` : ""}</div>${content}</div>`;
  d.showModal();
}
function profile() {
  modal(
    state.demo ? "Switch demo role" : "Sign in to Relay",
    `<div>${Object.entries(state.people)
      .map(
        ([u, [name, role]]) =>
          `<button class="row profile" data-do="user-${u}">${avatar(u)}<div class="grow">${name}<br><small>${role}</small></div>${state.user === u ? icon("check") : ""}</button>`,
      )
      .join(
        "",
      )}</div>${state.demo ? "<small>Demo mode lets you try every role without credentials.</small>" : '<input type="password" id="key" placeholder="Enter your key, then choose your account">'}<p id="loginError"></p>`,
  );
}
function notify(msg) {
  clearTimeout(toastTimer);
  $("#toast").textContent = msg;
  toastTimer = setTimeout(() => ($("#toast").textContent = ""), 4500);
}
async function load() {
  state = await (await fetch("/api/state")).json();
  if (!state.user) {
    if (state.demo) return send({ action: "login", user: "maya" });
    return profile();
  }
  render();
}
async function send(body) {
  if (busy) return;
  busy = true;
  document.body.classList.add("busy");
  let timer = setTimeout(() => notify("Working on your request…"), 950);
  try {
    let res = await fetch("/api", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    let data = await res.json();
    if (!res.ok) {
      if (res.status === 409) {
        $("#modal").close();
        await load();
      }
      throw Error(data.error);
    }
    $("#modal").close();
    if (body.action === "create")
      history.pushState(null, "", "#case/" + data.id);
    if (body.action !== "login") tab = "Overview";
    await load();
    if (body.action === "create") window.scrollTo(0, 0);
    notify("");
  } catch (e) {
    if ($("#modal").open) {
      let alert = $("#modal .error") || document.createElement("p");
      alert.className = "error";
      alert.textContent = e.message;
      $("#modal").append(alert);
    } else notify(e.message);
  } finally {
    clearTimeout(timer);
    busy = false;
    document.body.classList.remove("busy");
  }
}
const act = (action, extra = {}) =>
  send({ action, id: current?.id, rev: current?.rev, ...extra });
document.addEventListener("click", (e) => {
  const a = e.target.closest("[data-do]")?.dataset.do;
  if (a === "menu") return $("aside").classList.toggle("open");
  $("aside")?.classList.remove("open");
  if (!a || busy) return;
  if (a === "profile") return profile();
  if (a === "close") return $("#modal").close();
  if (a.startsWith("user-"))
    return send({ action: "login", user: a.slice(5), key: $("#key")?.value });
  if (a.startsWith("scenario-"))
    return send({
      action: "create",
      text: state.scenarios[+a.slice(9)][1],
      scenario: true,
    });
  if (a.startsWith("tab-")) {
    tab = a.slice(4);
    $(".details .stack").innerHTML = details(current);
    document
      .querySelectorAll(".tabs button")
      .forEach((b) => b.classList.toggle("chosen", b.dataset.do === a));
    return;
  }
  if (["read", "separate", "retry", "confirm"].includes(a)) return act(a);
  const reason = !["approve", "merge"].includes(a);
  modal(
    labels[a],
    `<form id="action" data-action="${a}" class="stack">
 ${a === "correct" ? '<select name="kind"><option>Bug</option><option>Feature</option><option>Enhancement</option><option>Operations</option></select>' : ""}
 ${reason ? `<textarea name="text" required maxlength="4000" placeholder="${a === "amend" ? "Describe the replacement scope…" : a === "done" ? "Describe delivery and validation evidence…" : "Record the reason for this decision…"}"></textarea>` : a === "approve" ? "Approve the current PRD and create two dependent engineering tickets?" : "Merge this reviewed branch into the isolated sample and replay the report?"}
 <button class="btn primary">${labels[a]}</button></form>`,
  );
});
document.addEventListener("submit", (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  act(e.target.dataset.action || (current ? "reply" : "create"), data);
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && e.target.form)
    e.target.form.requestSubmit();
  if (e.key === "Escape" && !state.user) e.preventDefault();
});
document.addEventListener("input", (e) => {
  if (["query", "status", "owner"].includes(e.target.id)) filter();
});
window.addEventListener("hashchange", () => {
  tab = "Overview";
  render();
  window.scrollTo(0, 0);
});
setInterval(async () => {
  if (
    busy ||
    document.hidden ||
    $("#modal").open ||
    $("textarea")?.value ||
    $("#query")
  )
    return;
  try {
    const next = await (await fetch("/api/state")).json();
    if (
      !busy &&
      next.user &&
      next.user === state.user &&
      JSON.stringify(next) !== JSON.stringify(state) &&
      !$("textarea")?.value &&
      !$("#modal").open
    ) {
      state = next;
      render();
    }
  } catch {}
}, 15000);
load().catch(() => notify("Could not load the workspace. Refresh to retry."));
