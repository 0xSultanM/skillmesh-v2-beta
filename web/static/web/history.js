/* History page functionality. Depends on common.js (window.SM). */
(() => {
  "use strict";
  const { $, $$, h, store, toast, statusStamp, roadmapKey } = window.SM;
  
  function renderHistory() {
    const history = store.get("history", []);
    const empty = $("#historyEmpty");
    const list = $("#historyList");
    const tbody = $("#historyTableBody");
    const count = $("#historyCount");
    
    if (!count) return;
    
    count.textContent = `${history.length} ${history.length === 1 ? "analysis" : "analyses"}`;
    
    if (history.length === 0) {
      if (empty) empty.hidden = false;
      if (list) list.hidden = true;
      return;
    }
    
    if (empty) empty.hidden = true;
    if (list) list.hidden = false;
    
    if (tbody) {
      tbody.replaceChildren(...history.map(entry => {
        const date = new Date(entry.saved_at).toLocaleDateString();
        const score = Number(entry.report.score) || 0;
        const stampKind = score >= 70 ? "ready" : score >= 50 ? "partial" : "gap";
        const row = h("tr", null,
          h("td", null,
            h("div", { class: "history-opportunity", text: entry.job.title || "Untitled" }),
            h("div", { class: "history-company", text: `${entry.job.company || "Unknown"}, ${entry.roadmap.step_count} skills in your learning roadmap` }),
          ),
          h("td", null,
            h("span", { class: "history-score" },
              h("b", { text: String(score) }),
              h("small", { text: "/ 100" }),
              statusStamp(stampKind, entry.report.verdict.label)),
          ),
          h("td", { class: "history-date", text: date }),
          h("td", { class: "history-actions" },
            h("button", { class: "btn small", text: "Open", onclick: () => openAnalysis(entry) }),
          ),
        );
        const next = h("tr", { class: "history-next-row" },
          h("td", { colspan: "4" },
            h("div", { class: "history-next" },
              h("div", { class: "history-next-label", text: "Your next step" }),
              h("div", { class: "history-next-title", text: nextStepTitle(entry) }),
              h("p", { class: "history-next-desc", text: nextStepDesc(entry) }),
              h("button", { class: "history-delete", type: "button", text: "Delete analysis",
                            onclick: () => { deleteEntry(entry.id); } }),
            ),
          ),
        );
        const frag = document.createDocumentFragment();
        frag.append(row, next);
        return frag;
      }));
    }
  }
  
  function firstStep(entry) {
    const phases = (entry.roadmap && entry.roadmap.phases) || [];
    for (const ph of phases) {
      for (const st of ph.steps || []) return st;
    }
    return null;
  }

  function nextStepTitle(entry) {
    const st = firstStep(entry);
    return st ? `Build evidence for ${st.name}` : "Re-run the analysis to refresh your plan";
  }

  function nextStepDesc(entry) {
    const st = firstStep(entry);
    if (!st) return "Your roadmap is complete or empty — analyze a new role to keep going.";
    const hours = st.hours ? `Start with a ${st.hours}-hour project` : "Start with a small project";
    const base = st.via ? ` that builds on your ${st.via} experience` : "";
    return `${hours}${base}.`;
  }

  function deleteEntry(id) {
    if (!confirm("Delete this saved analysis? Roadmap progress stays in TutMesh.")) return;
    const history = (store.get("history", []) || []).filter(e => e.id !== id);
    store.set("history", history);
    toast("Analysis deleted.");
    renderHistory();
  }

  function openAnalysis(entry) {
    const tm = store.get("tutmesh", { roadmaps: {}, order: [] });
    const doc = {
      id: entry.id,
      job: entry.job,
      summary: { score: entry.report.score, verdict: entry.report.verdict.label },
      roadmap: entry.roadmap,
      progress: { steps: {}, resources: {}, topics: {}, notes: {}, time: {} },
    };
    const existing = tm.roadmaps[doc.id];
    if (existing) {
      doc.progress = existing.progress;
    } else {
      tm.order.unshift(doc.id);
    }
    tm.roadmaps[doc.id] = doc;
    store.set("tutmesh", tm);
    window.location.href = "/tutmesh/";
  }
  
  function init() {
    const wipeBtn = $("#wipeDataBtn");
    if (wipeBtn) {
      wipeBtn.addEventListener("click", () => {
        if (confirm("Delete all saved analyses and roadmap progress? This cannot be undone.")) {
          store.wipe();
          toast("All local data deleted.");
          renderHistory();
        }
      });
    }
    renderHistory();
  }
  
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
