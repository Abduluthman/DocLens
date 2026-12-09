import { safeSourceUrl, validateResponse } from "./answer-contract.mjs";

const $ = (selector) => document.querySelector(selector);
const form = $("#question-form"),
  question = $("#question"),
  ask = $("#ask"),
  stop = $("#stop");
const tabs = [...document.querySelectorAll('[role="tab"]')];
let activeRequest = null,
  answer = null,
  records = [],
  cited = new Set();
const recovery = {
  insufficient_memory: [
    "Memory below the readiness target",
    "Close unused applications to free memory, then try again. Your question stays here.",
  ],
  runtime_unavailable: [
    "Local answer service unavailable",
    "Start the configured local runtime and check the project setup, then try again.",
  ],
  service_busy: [
    "Another question is being processed",
    "Wait for that request to finish, then try again.",
  ],
  generation_timeout: [
    "The answer took too long",
    "Try a shorter question. The server may still be finishing its work.",
  ],
  invalid_model_output: [
    "The response could not be used",
    "The model output did not meet the answer contract. Try again; no partial answer is shown.",
  ],
  context_budget_exceeded: [
    "The selected context is too large",
    "Try a more specific question. If this continues, the application maintainer can reduce the selected context.",
  ],
  invalid_question: [
    "Check your question",
    "Enter nonblank text of no more than 1,000 characters.",
  ],
  request_entity_too_large: ["The request is too large", "Shorten the question and try again."],
};
function announce(title, message, kind = "") {
  const box = $("#request-status");
  box.className = "notice " + kind;
  box.replaceChildren();
  const heading = document.createElement("strong");
  heading.textContent = title;
  const paragraph = document.createElement("p");
  paragraph.textContent = message;
  box.append(heading, paragraph);
  box.hidden = false;
  $("#announcement").textContent = title + ". " + message;
}
function clearResponse() {
  answer = null;
  records = [];
  cited = new Set();
  $("#response").hidden = true;
  $("#source").hidden = true;
  $("#empty-state").hidden = true;
  $("#answer-text").textContent = "";
  $("#citations").replaceChildren();
  $("#evidence-list").replaceChildren();
  $("#feedback").textContent = "";
}
function setPending(pending) {
  ask.disabled = pending;
  question.readOnly = pending;
  stop.hidden = !pending;
  $("#stop-help").hidden = !pending;
  ask.textContent = pending ? "Waiting for answer…" : "Ask DocLens";
  form.setAttribute("aria-busy", String(pending));
}
function selectTab(tab, focus = false) {
  for (const item of tabs) {
    const selected = item === tab;
    item.setAttribute("aria-selected", String(selected));
    item.tabIndex = selected ? 0 : -1;
    $("#" + item.getAttribute("aria-controls")).hidden = !selected;
  }
  if (focus) tab.focus();
}
tabs.forEach((tab, i) => {
  tab.addEventListener("click", () => selectTab(tab));
  tab.addEventListener("keydown", (event) => {
    let next;
    const key = event.key;
    if (key === "ArrowRight") next = (i + 1) % tabs.length;
    if (key === "ArrowLeft") next = (i + tabs.length - 1) % tabs.length;
    if (key === "Home") next = 0;
    if (key === "End") next = tabs.length - 1;
    if (next !== undefined) {
      event.preventDefault();
      selectTab(tabs[next], true);
    }
  });
});
function showSource(id, focus = false) {
  const entry = records.find((item) => item.id === id);
  if (!entry) return;
  $("#source").hidden = false;
  $("#source-id").textContent = "Source " + entry.id;
  $("#source-kind").textContent = cited.has(id) ? "Cited" : "Retrieved";
  $("#source-title").textContent = entry.headings.filter(Boolean).join(" / ") || "Source passage";
  $("#source-release").textContent = entry.release ? "Release " + entry.release : "";
  $("#source-text").textContent = entry.text;
  $("#source-passage").textContent = entry.passage_id;
  const url = safeSourceUrl(entry.source_url),
    link = $("#source-link");
  link.hidden = !url;
  $("#source-link-unavailable").hidden = Boolean(url);
  link.removeAttribute("href");
  if (url) {
    link.href = url;
    const source = new URL(url);
    $("#source-location").textContent = source.hostname + source.hash;
    $("#source-url").textContent = url;
  } else {
    $("#source-location").textContent = "";
    $("#source-url").textContent = "Original URL withheld: unsupported or invalid address.";
  }
  for (const button of document.querySelectorAll("[data-source-id]"))
    button.setAttribute("aria-current", String(button.dataset.sourceId === id));
  if (focus) {
    $("#source").focus({ preventScroll: true });
    $("#source").scrollIntoView({
      behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "instant" : "smooth",
      block: "start",
    });
  }
}
function sourceButton(entry, full = false) {
  const button = document.createElement("button");
  button.type = "button";
  button.dataset.sourceId = entry.id;
  button.setAttribute("aria-current", "false");
  const name = entry.headings.filter(Boolean).join(" / ") || "Source passage";
  if (full) {
    button.className = "evidence-choice";
    const title = document.createElement("span");
    title.className = "source-name";
    title.textContent = entry.id + " · " + name;
    const tag = document.createElement("span");
    tag.className = "badge" + (cited.has(entry.id) ? " source" : "");
    tag.textContent = cited.has(entry.id) ? "Cited" : "Retrieved";
    button.append(title, tag);
  } else {
    button.className = "badge source";
    button.textContent = entry.id + " · " + name;
  }
  button.addEventListener("click", () => showSource(entry.id, true));
  return button;
}
function display(payload, submitted) {
  records = payload.evidence;
  cited = new Set(payload.citations.map((item) => item.id));
  answer = payload.answer;
  if (payload.status === "insufficient_evidence")
    announce(
      "Not enough evidence",
      "I couldn’t find enough evidence in this collection to answer that question. Try a narrower question or review the collection.",
      "warning",
    );
  else if (payload.answer_kind === "source_excerpt")
    announce("Source excerpt received", "This is exact source text. Check whether it answers your question.");
  else announce("Answer received", "Read the answer and inspect its cited sources.");
  $("#response-question").textContent = "Question: " + submitted;
  $("#response").hidden = false;
  selectTab(tabs[0]);
  $("#copy").hidden = answer === null;
  $("#answer-label").textContent =
    answer === null ? "Insufficient evidence" :
      payload.answer_kind === "source_excerpt" ? "Exact source excerpt" : "Source-linked answer";
  $("#copy").textContent = payload.answer_kind === "source_excerpt" ? "Copy excerpt" : "Copy answer";
  $("#answer-text").textContent = answer ?? "No supported answer was returned.";
  for (const citation of payload.citations)
    $("#citations").append(sourceButton(records.find((entry) => entry.id === citation.id)));
  for (const entry of records) $("#evidence-list").append(sourceButton(entry, true));
  $("#tab-evidence").textContent = "Evidence (" + records.length + ")";
  if (!records.length) {
    const p = document.createElement("p");
    p.textContent = "No source passages were returned.";
    $("#evidence-list").append(p);
  }
  if (records.length) showSource(payload.citations[0]?.id ?? records[0].id);
}
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (activeRequest) return;
  const submitted = question.value.trim();
  if (!submitted || question.value.length > 1000) {
    question.setAttribute("aria-invalid", "true");
    $("#validation").textContent = "Enter a question containing text, up to 1,000 characters.";
    question.focus();
    return;
  }
  question.removeAttribute("aria-invalid");
  $("#validation").textContent = "";
  clearResponse();
  const request = { controller: new AbortController(), reason: null };
  activeRequest = request;
  setPending(true);
  stop.focus();
  announce(
    "Waiting for the local answer service",
    "The request is running. You can stop waiting here; server processing may continue.",
  );
  // This is longer than the configured 180-second runtime timeout, allowing setup overhead.
  const timer = setTimeout(() => {
    request.reason = "timeout";
    announce(
      "No response received in time",
      "The browser stopped waiting. The server may still be processing the request.",
      "error",
    );
    request.controller.abort();
  }, 240000);
  try {
    const response = await fetch(form.dataset.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: submitted }),
      signal: request.controller.signal,
      cache: "no-store",
      credentials: "same-origin",
    });
    if (activeRequest !== request || request.reason) return;
    let payload;
    try {
      payload = validateResponse(await response.json(), response.ok);
    } catch {
      throw new Error("invalid_response");
    }
    if (activeRequest !== request || request.reason) return;
    if (payload.status === "error") {
      const [title, message] = recovery[payload.error.code] ?? [
        "The question could not be completed",
        "Check the local application and try again. Your question stays here.",
      ];
      announce(
        title,
        message,
        payload.error.code === "insufficient_memory" || payload.error.code === "service_busy"
          ? "warning"
          : "error",
      );
      if (payload.error.code === "invalid_question") {
        question.setAttribute("aria-invalid", "true");
        $("#validation").textContent = message;
        question.focus();
      }
    } else display(payload, submitted);
  } catch (error) {
    if (activeRequest !== request || request.reason) return;
    if (error.message === "invalid_response")
      announce(
        "The response could not be read",
        "The service returned an unexpected response. No partial answer or sources are shown.",
        "error",
      );
    else
      announce(
        "Could not reach the application",
        "Check that the local web application is running, then try again. Your question stays here.",
        "error",
      );
  } finally {
    clearTimeout(timer);
    if (activeRequest === request) {
      const restoreFocus = document.activeElement === stop;
      activeRequest = null;
      setPending(false);
      if (restoreFocus) ask.focus();
    }
  }
});
stop.addEventListener("click", () => {
  if (activeRequest) {
    activeRequest.reason = "cancel";
    announce(
      "Stopped waiting",
      "The server may still be processing that question. Wait before sending another request.",
      "warning",
    );
    activeRequest.controller.abort();
  }
});
$("#copy").addEventListener("click", async () => {
  if (!answer) return;
  try {
    await navigator.clipboard.writeText(answer);
    $("#feedback").textContent = "Answer copied.";
  } catch {
    $("#feedback").textContent = "Clipboard unavailable. Select the answer text to copy it.";
  }
});
question.addEventListener("input", () => {
  if (question.hasAttribute("aria-invalid")) {
    question.removeAttribute("aria-invalid");
    $("#validation").textContent = "";
  }
});
question.disabled = false;
ask.disabled = false;
