document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-preview-toggle]");
    if (!button) return;

    const preview = document.getElementById(button.getAttribute("aria-controls"));
    if (!preview) return;

    const opening = button.getAttribute("aria-expanded") !== "true";
    preview.hidden = !opening;
    button.setAttribute("aria-expanded", String(opening));
    button.textContent = opening ? "Hide preview" : "View preview in browser";

    const frame = preview.querySelector("iframe");
    if (opening && frame && !frame.hasAttribute("src")) {
        frame.src = frame.dataset.src;
    }
});
