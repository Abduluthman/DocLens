let toastTrigger = null;
const dialog = document.querySelector("dialog");
document.querySelector("[data-dialog]").addEventListener("click", () => dialog.showModal());
document.querySelectorAll("[data-toast]").forEach((b) =>
  b.addEventListener("click", () => {
    toastTrigger = b;
    const t = document.querySelector("#toast");
    t.className = "notice toast " + (b.dataset.tone || "");
    t.hidden = false;
    document.querySelector("#toast-text").textContent = b.dataset.toast;
  }),
);
document.querySelector("#sample-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const q = document.querySelector("#sample-question");
  const r = document.querySelector("#sample-result");
  if (!q.value.trim()) {
    q.setAttribute("aria-invalid", "true");
    r.textContent = "Enter a question containing text.";
    q.focus();
  } else {
    q.removeAttribute("aria-invalid");
    r.textContent = "Example validated. No request was sent.";
  }
});
// Keep keyboard focus within the informational modal, including its single-control case.
dialog.addEventListener("keydown", (e) => {
  if (e.key !== "Tab") return;
  const controls = [
    ...dialog.querySelectorAll(
      'button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex="0"]',
    ),
  ];
  if (!controls.length) {
    e.preventDefault();
    return;
  }
  const first = controls[0],
    last = controls[controls.length - 1];
  if (e.shiftKey && document.activeElement === first) {
    e.preventDefault();
    last.focus();
  } else if (!e.shiftKey && document.activeElement === last) {
    e.preventDefault();
    first.focus();
  }
});

function dismissNotice() {
  const t = document.querySelector("#toast");
  const inside = t.contains(document.activeElement);
  t.hidden = true;
  if (inside && toastTrigger) toastTrigger.focus();
}
document.querySelector(".toast-close").addEventListener("click", dismissNotice);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !dialog.open && !document.querySelector("#toast").hidden)
    dismissNotice();
});

// Do not let a persistent desktop notice cover a newly focused control.
document.addEventListener("focusin", () => {
  const toast = document.querySelector("#toast"),
    active = document.activeElement;
  if (toast.hidden || toast.contains(active) || getComputedStyle(toast).position !== "fixed")
    return;
  const a = active.getBoundingClientRect(),
    b = toast.getBoundingClientRect();
  if (a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top)
    toast.hidden = true;
});
