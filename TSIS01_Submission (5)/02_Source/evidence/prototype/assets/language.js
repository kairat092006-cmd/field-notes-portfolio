"use strict";
(() => {
  const knownSections = new Set(["#home", "#education", "#learning", "#interests", "#projects", "#future", "#contact"]);
  const switches = document.querySelectorAll("[data-locale]");

  function syncLocaleLinks() {
    const section = knownSections.has(window.location.hash) ? window.location.hash : "";
    for (const link of switches) {
      const basePath = link.getAttribute("href").split("#", 1)[0];
      link.setAttribute("href", basePath + section);
    }
  }

  syncLocaleLinks();
  window.addEventListener("hashchange", syncLocaleLinks);
})();
