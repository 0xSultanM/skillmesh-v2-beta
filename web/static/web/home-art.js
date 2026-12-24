/* Home art: pointer-driven 3D tilt + one-time thread draw-in.
 * No dependencies; honors prefers-reduced-motion; degrades to the static SVG. */
(function () {
  "use strict";
  var stage = document.getElementById("heroArt");
  if (!stage) return;
  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* one orchestrated moment per session */
  if (!reduced) {
    var seen = false;
    try { seen = sessionStorage.getItem("sm:art-played") === "1"; } catch (e) {}
    if (!seen) {
      stage.classList.add("art-ready");
      try { sessionStorage.setItem("sm:art-played", "1"); } catch (e) {}
    }
  }
  if (reduced) return;

  /* tilt the stage toward the pointer (subtle: max ±2.2deg) */
  var raf = null;
  function setTilt(rx, ry) {
    stage.style.transform = "perspective(1200px) rotateX(" + rx.toFixed(2) + "deg) rotateY(" + ry.toFixed(2) + "deg)";
  }
  function onMove(e) {
    if (raf) return;
    raf = requestAnimationFrame(function () {
      raf = null;
      var r = stage.getBoundingClientRect();
      var nx = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width - 0.5) * 2));
      var ny = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height - 0.5) * 2));
      setTilt(2.5 - ny * 2.2, -2 - nx * 2.2);
    });
  }
  function reset() { setTilt(2.5, -2); }

  stage.addEventListener("pointermove", onMove);
  stage.addEventListener("pointerleave", reset);
  window.addEventListener("blur", reset);
})();
