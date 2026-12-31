const galleryTabs = document.querySelector("[data-gallery-tabs]");

if (galleryTabs) {
    const tabs = Array.from(galleryTabs.querySelectorAll("[data-gallery-tab]"));

    const activateTab = (selectedTab, moveFocus = false) => {
        tabs.forEach((tab) => {
            const selected = tab === selectedTab;
            tab.setAttribute("aria-selected", String(selected));
            tab.tabIndex = selected ? 0 : -1;
            document.getElementById(tab.getAttribute("aria-controls")).hidden = !selected;
        });

        if (moveFocus) selectedTab.focus();
    };

    galleryTabs.addEventListener("click", (event) => {
        const tab = event.target.closest("[data-gallery-tab]");
        if (tab) activateTab(tab);
    });

    galleryTabs.addEventListener("keydown", (event) => {
        const currentIndex = tabs.indexOf(document.activeElement);
        if (currentIndex < 0) return;

        let nextIndex;
        if (event.key === "ArrowRight") nextIndex = (currentIndex + 1) % tabs.length;
        else if (event.key === "ArrowLeft") nextIndex = (currentIndex - 1 + tabs.length) % tabs.length;
        else if (event.key === "Home") nextIndex = 0;
        else if (event.key === "End") nextIndex = tabs.length - 1;
        else return;

        event.preventDefault();
        activateTab(tabs[nextIndex], true);
    });
}

const galleryDialog = document.querySelector(".gallery-lightbox");

if (galleryDialog) {
    const viewerImage = galleryDialog.querySelector(".gallery-lightbox-image");
    const viewerCaption = galleryDialog.querySelector(".gallery-lightbox-caption");

    document.addEventListener("click", (event) => {
        const openButton = event.target.closest("[data-gallery-open]");
        if (openButton) {
            viewerImage.src = openButton.dataset.src;
            viewerImage.alt = openButton.dataset.title;
            viewerCaption.textContent = openButton.dataset.title;
            galleryDialog.showModal();
            return;
        }

        if (event.target.closest("[data-gallery-close]")) {
            galleryDialog.close();
        }
    });

    galleryDialog.addEventListener("click", (event) => {
        if (event.target === galleryDialog) galleryDialog.close();
    });

    galleryDialog.addEventListener("close", () => {
        viewerImage.removeAttribute("src");
        viewerImage.alt = "";
        viewerCaption.textContent = "";
    });
}
