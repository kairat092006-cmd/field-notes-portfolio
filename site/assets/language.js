"use strict";
(() => {
  // Native links do all routing. This script only supplies a fallback animation
  // where the cross-document View Transition CSS at-rule is unavailable.
  if (!("CSSViewTransitionRule" in window)) {
    document.documentElement.classList.add("slide-fallback");
  }
})();
