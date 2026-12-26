/* Marketing site: mobile navigation + FAQ disclosure state. CSP-safe external script. */
(function () {
  "use strict";

  var btn = document.getElementById("navToggle");
  var nav = document.getElementById("siteNav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Keep aria-expanded in sync on <details> FAQ items for assistive tech.
  document.querySelectorAll(".faq details").forEach(function (item) {
    var summary = item.querySelector("summary");
    if (!summary) return;
    function sync() {
      summary.setAttribute("aria-expanded", item.open ? "true" : "false");
    }
    sync();
    item.addEventListener("toggle", sync);
  });
})();
