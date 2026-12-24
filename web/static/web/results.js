/* Results page functionality. Depends on common.js and app.js (window.SM). */
(() => {
  "use strict";

  function init() {
    const isMulti = new URLSearchParams(window.location.search).get("multi") === "1";
    const key = isMulti ? "sm:multiResults" : "sm:analysisResults";
    const resultsData = sessionStorage.getItem(key);
    if (!resultsData) {
      window.location.href = "/app/";
      return;
    }

    try {
      const data = JSON.parse(resultsData);
      if (isMulti && window.SM && typeof window.SM.renderMultiResults === "function") {
        window.SM.renderMultiResults(data);
      } else if (window.SM && typeof window.SM.renderResultsPage === "function") {
        window.SM.renderResultsPage(data);
        if (window.SM.enrichResults) window.SM.enrichResults(data);
      } else {
        console.error("Results renderer not available");
      }
    } catch (e) {
      console.error("Failed to parse results data:", e);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
