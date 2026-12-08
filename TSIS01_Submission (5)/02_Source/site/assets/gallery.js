"use strict";
(() => {
  for (const gallery of document.querySelectorAll("[data-gallery]")) {
    const track = gallery.querySelector(".gallery-track");
    const slides = Array.from(track.querySelectorAll("[data-gallery-slide]"));
    const controls = gallery.querySelector("[data-gallery-controls]");
    const status = gallery.querySelector("[data-gallery-status]");
    const prev = gallery.querySelector("[data-gallery-prev]");
    const next = gallery.querySelector("[data-gallery-next]");
    let index = 0;

    function show(value) {
      index = Math.min(slides.length - 1, Math.max(0, value));
      track.style.setProperty("--gallery-offset", `${-100 * index}%`);
      status.textContent = `${index + 1} / ${slides.length}`;
      prev.setAttribute("aria-disabled", String(index === 0));
      next.setAttribute("aria-disabled", String(index === slides.length - 1));
      slides.forEach((slide, i) => {
        if (i === index) slide.removeAttribute("aria-hidden");
        else slide.setAttribute("aria-hidden", "true");
      });
    }

    prev.addEventListener("click", () => show(index - 1));
    next.addEventListener("click", () => show(index + 1));
    gallery.addEventListener("keydown", event => {
      if (!controls.contains(event.target)) return;
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        show(index + (event.key === "ArrowRight" ? 1 : -1));
      }
    });
    show(0);
    gallery.classList.add("is-enhanced");
    controls.hidden = false;
  }
})();
