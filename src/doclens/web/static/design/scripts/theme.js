(() => {
  const media = matchMedia("(prefers-color-scheme:dark)");
  let preference = null;
  try {
    const stored = localStorage.getItem("doclens-theme");
    if (["light", "dark"].includes(stored)) preference = stored;
  } catch {}
  function apply() {
    const theme = preference || (media.matches ? "dark" : "light");
    document.documentElement.dataset.theme = theme;
    document.querySelectorAll("[data-theme-toggle]").forEach((b) => {
      b.textContent = theme === "dark" ? "Light theme" : "Dark theme";
      b.setAttribute("aria-label", "Switch to " + b.textContent.toLowerCase());
    });
  }
  apply();
  media.addEventListener("change", () => {
    if (!preference) apply();
  });
  document.addEventListener("DOMContentLoaded", () => {
    apply();
    document.querySelectorAll("[data-theme-toggle]").forEach((b) =>
      b.addEventListener("click", () => {
        preference = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
        try {
          localStorage.setItem("doclens-theme", preference);
        } catch {}
        apply();
      }),
    );
  });
})();
