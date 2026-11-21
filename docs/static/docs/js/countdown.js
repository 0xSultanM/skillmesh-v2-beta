/* Docs countdown timer. Loaded as external script for CSP compliance. */
(function () {
  "use strict";
  var el = document.getElementById("docsCountdown");
  if (!el) return;
  var target = new Date(el.getAttribute("data-target")).getTime();
  function update() {
    var now = Date.now();
    var diff = Math.max(0, target - now);
    var d = Math.floor(diff / 86400000);
    var h = Math.floor((diff % 86400000) / 3600000);
    var m = Math.floor((diff % 3600000) / 60000);
    var s = Math.floor((diff % 60000) / 1000);
    var dEl = document.getElementById("cd-days");
    var hEl = document.getElementById("cd-hours");
    var mEl = document.getElementById("cd-mins");
    var sEl = document.getElementById("cd-secs");
    if (dEl) dEl.textContent = String(d).padStart(2, "0");
    if (hEl) hEl.textContent = String(h).padStart(2, "0");
    if (mEl) mEl.textContent = String(m).padStart(2, "0");
    if (sEl) sEl.textContent = String(s).padStart(2, "0");
    if (diff <= 0) { window.location.reload(); }
  }
  update();
  setInterval(update, 1000);
})();
