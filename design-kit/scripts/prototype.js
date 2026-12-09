// Fixtures only: no fetch, model loading, or backend configuration changes.
const $ = (s) => document.querySelector(s);
let timer = null;
const states = {
  insufficient: [
    "warning",
    "Not enough evidence",
    "I couldn’t find enough evidence in this collection to answer that question. Try a narrower question or review the available documents.",
  ],
  memory: [
    "warning",
    "Memory below the target",
    "Example: 2.35 GiB available; target 4 GiB. Close unused applications, then check readiness again. Your question stays here.",
  ],
  offline: [
    "error",
    "Local runtime unavailable",
    "Start the configured local runtime, then retry the question.",
  ],
  busy: [
    "warning",
    "Another question is running",
    "Wait for the current request to finish, then retry.",
  ],
  timeout: [
    "error",
    "Generation took too long",
    "Retry with a shorter question. The server may still be finishing its work.",
  ],
  invalid: [
    "error",
    "The response could not be used",
    "The model output failed the response contract. Retry; no partial answer is shown.",
  ],
  context: [
    "warning",
    "The selected context is too large",
    "Try a more specific question. If this continues, the application maintainer can reduce the selected context.",
  ],
};
function clearTimer() {
  if (timer) clearTimeout(timer);
  timer = null;
  $("#ask").disabled = false;
  $("#cancel").hidden = true;
  $("#question-form").removeAttribute("aria-busy");
}
function state(name) {
  clearTimer();
  if (name === "answered") selectTab(tabs[0]);
  $("#scenario").value = name;
  $("#answer-card").hidden = name !== "answered";
  $("#source").hidden = name !== "answered";
  $("#empty-state").hidden = name !== "empty";
  const n = $("#state-notice");
  n.hidden = !states[name];
  n.replaceChildren();
  if (states[name]) {
    const [kind, title, description] = states[name];
    n.className = "notice " + kind;
    const h = document.createElement("strong");
    h.textContent = title;
    const p = document.createElement("p");
    p.textContent = description;
    n.append(h, p);
  }
}
$("#scenario").addEventListener("change", (e) => state(e.target.value));
$("#question-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const q = $("#question");
  if (!q.value.trim()) {
    q.setAttribute("aria-invalid", "true");
    $("#validation").textContent = "Enter a question containing text.";
    q.focus();
    return;
  }
  q.removeAttribute("aria-invalid");
  $("#validation").textContent = "";
  state("empty");
  $("#empty-state").hidden = true;
  $("#ask").disabled = true;
  $("#cancel").hidden = false;
  $("#question-form").setAttribute("aria-busy", "true");
  const n = $("#state-notice");
  n.hidden = false;
  n.className = "notice";
  n.textContent =
    "Displaying the authored application-factories example… Your input is not sent or used to generate an answer.";
  $("#cancel").focus();
  timer = setTimeout(() => {
    const returnFocus = document.activeElement === $("#cancel");
    state("answered");
    if (returnFocus) $("#ask").focus();
    $("#feedback").textContent = "Authored example displayed. No model call was made.";
  }, 650);
});
$("#cancel").addEventListener("click", () => {
  state("empty");
  $("#ask").focus();
  $("#feedback").textContent = "Example display cancelled.";
});
document.querySelectorAll("[data-cite]").forEach((b) =>
  b.addEventListener("click", () => {
    $("#source").scrollIntoView({
      behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "instant" : "smooth",
      block: "start",
    });
    $("#source").focus({ preventScroll: true });
  }),
);
$("#copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("#answer-text").textContent);
    $("#feedback").textContent = "Example answer copied.";
  } catch {
    $("#feedback").textContent = "Clipboard unavailable. Select the answer text to copy it.";
  }
});
const tabs = [...document.querySelectorAll("[role=tab]")];
function selectTab(b, focus = false) {
  tabs.forEach((t) => {
    const active = t === b;
    t.setAttribute("aria-selected", String(active));
    t.tabIndex = active ? 0 : -1;
    $("#" + t.getAttribute("aria-controls")).hidden = !active;
  });
  if (focus) b.focus();
}
tabs.forEach((b, i) => {
  b.addEventListener("click", () => selectTab(b));
  b.addEventListener("keydown", (e) => {
    let next;
    if (e.key === "ArrowRight") next = (i + 1) % tabs.length;
    if (e.key === "ArrowLeft") next = (i + tabs.length - 1) % tabs.length;
    if (e.key === "Home") next = 0;
    if (e.key === "End") next = tabs.length - 1;
    if (next !== undefined) {
      e.preventDefault();
      selectTab(tabs[next], true);
    }
  });
});
function view(name, userInitiated = false) {
  $("#feedback").textContent = "";
  if (!["workspace", "documents", "evaluation", "settings"].includes(name)) name = "workspace";
  document.querySelectorAll("[data-view]").forEach((b) => {
    if (b.dataset.view === name) b.setAttribute("aria-current", "page");
    else b.removeAttribute("aria-current");
  });
  for (const id of ["workspace", "documents", "evaluation", "settings"])
    $("#view-" + id).hidden = id !== name;
  $("#view-title").textContent = name[0].toUpperCase() + name.slice(1);
  document.title = $("#view-title").textContent + " prototype · DocLens";
  if (userInitiated) {
    const pending = timer !== null;
    clearTimer();
    if (pending) state("empty");
    $("#view-title").focus();
  }
}
document
  .querySelectorAll("[data-view]")
  .forEach((b) => b.addEventListener("click", () => view(b.dataset.view, true)));
const docs = [
  ["Application factories", "docs/patterns/appfactories.rst"],
  ["Testing Flask applications", "docs/testing.rst"],
  ["Configuration handling", "docs/config.rst"],
  ["Modular applications with blueprints", "docs/blueprints.rst"],
  ["Templates and layout", "docs/tutorial/layout.rst"],
];
for (const [title, path] of docs) {
  const a = document.createElement("article");
  a.className = "doc-card";
  const h = document.createElement("h3");
  h.textContent = title;
  const p = document.createElement("p");
  const c = document.createElement("code");
  c.textContent = path;
  p.append(c);
  const m = document.createElement("p");
  m.className = "meta";
  m.textContent = "Pinned Flask 3.1.2 · Read-only";
  a.append(h, p, m);
  $("#document-list").append(a);
}
const params = new URLSearchParams(location.search);
view(params.get("view"));
const initial = params.get("state");
state(
  initial && ["empty", "answered", ...Object.keys(states)].includes(initial) ? initial : "answered",
);
