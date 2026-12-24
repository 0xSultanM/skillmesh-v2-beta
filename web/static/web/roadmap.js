/* Expanded learning roadmap: a read-only, full-detail view of the analyzed
 * roadmap (summary strip, phases, PROVE IT projects, learning checklists),
 * with a one-click hand-off into TutMesh. Reads sm:analysisResults from
 * sessionStorage, written by the analyzer when a run finishes. */
(() => {
  "use strict";
  const { h, store, safeUrl, difficultyPill, resourceTabs, statusStamp, buildExport, findRoadmap, roadmapKey } = window.SM;
  const container = document.getElementById("roadmapContainer");

  const raw = sessionStorage.getItem("sm:analysisResults");
  if (!raw) { window.location.href = "/app/"; return; }

  let data;
  try { data = JSON.parse(raw); } catch { window.location.href = "/app/"; return; }
  if (!data || !data.roadmap || !Array.isArray(data.roadmap.phases)) { window.location.href = "/app/"; return; }

  const steps = data.roadmap.phases.flatMap(p => p.steps);
  const weeks = data.roadmap.total_weeks || Math.max(...steps.map(s => s.end_week || 1), 1);
  const hours = data.roadmap.total_hours || steps.reduce((n, s) => n + (Number(s.hours) || 0), 0);
  const jobLine = [data.job?.title, data.job?.company].filter(Boolean).join(" at ");

  function tierLabel(st) {
    const p = String(st.priority || "").toLowerCase();
    if (p === "foundation") return "Foundation";
    if (p === "nice" || p === "preferred") return "Nice-to-have";
    if (!p) return "Required";
    return p[0].toUpperCase() + p.slice(1);
  }

  /* The analyzer sometimes writes the tier into the reason ("Required, build on…"). */
  function metaParts(st) {
    const tier = tierLabel(st);
    const reason = String(st.reason || "").trim();
    const clause = new RegExp(`^${tier.toLowerCase()}\\s*[,;:]\\s*`, "i");
    const startsWithTier = new RegExp(`^${tier.toLowerCase()}\\b`, "i");
    let head = tier;
    let extra = reason;
    if (clause.test(reason)) extra = reason.replace(clause, "");
    else if (startsWithTier.test(reason)) { head = ""; extra = reason; }
    return [head, extra, `~${st.hours} h`, weekLabel(st)].filter(Boolean);
  }

  function weekLabel(st) {
    const a = st.start_week || 1, b = st.end_week || a;
    return a === b ? `Week ${a}` : `Weeks ${a}\u2013${b}`;
  }

  function verifyControl(slug) {
    const verified = (store.get("verified", {}) || {})[slug];
    return verified
      ? statusStamp("verified", "VERIFIED")
      : h("a", { class: "rm-verify", href: `/quiz/${slug}/`, text: "Verify skill" });
  }

  /* Unique providers behind the checklist topics, for the sources line. */
  function sourcesLine(topics) {
    const names = [];
    (topics.courses || []).forEach(c => {
      const name = c.provider || c.title;
      if (name && !names.includes(name)) names.push(name);
    });
    (topics.topics || []).forEach(t => (t.sources || []).forEach(s => {
      const name = s.provider || s.course;
      if (name && !names.includes(name)) names.push(name);
    }));
    return names.slice(0, 4);
  }

  function checklist(topics) {
    if (!topics?.topics?.length) return null;
    const rows = topics.topics.map((t, i) => {
      const src = safeUrl(t.sources?.[0]?.url);
      return h("li", { class: "rm-check-row" },
        h("span", { class: "rm-check-num", text: String(i + 1).padStart(2, "0") }),
        h("span", { class: "rm-check-name", text: t.name }),
        src ? h("a", { class: "rm-check-go", href: src, target: "_blank", rel: "noopener noreferrer",
          "aria-label": `Open a course covering ${t.name}` },
          h("svg", { viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": "1.6",
            "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" },
            h("path", { d: "M14 4h6v6M20 4l-9 9" }),
            h("path", { d: "M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5" }))) : null,
      );
    });
    const sources = sourcesLine(topics);
    return h("div", { class: "rm-checklist" },
      h("div", { class: "rm-checklist-label", text: "Your learning checklist" }),
      h("ol", { class: "rm-check-list" }, ...rows),
      sources.length ? h("p", { class: "rm-sources", text: `Sources: ${sources.join(", ")}` }) : null,
    );
  }

  let stepNumber = 0;
  const phases = data.roadmap.phases.map((ph, pi) => {
    const title = ph.title.includes(":") ? ph.title.split(":").slice(1).join(":").trim() : ph.title;
    const cards = ph.steps.map(st => {
      stepNumber++;
      const resources = { ...st.resources };
      delete resources.topics; // the checklist gets its own, always-visible block
      const nice = ["nice", "preferred"].includes(String(st.priority || "").toLowerCase());
      return h("article", { class: `rm-card${nice ? " rm-card-nice" : ""}` },
        h("header", { class: "rm-card-head" },
          h("span", { class: "rm-num", text: String(stepNumber).padStart(2, "0") }),
          h("div", { class: "rm-heading" },
            h("h3", { class: "rm-title", text: st.name }),
            h("p", { class: "rm-meta" }, ...metaParts(st).map(x => h("span", { text: x }))),
          ),
          h("div", { class: "rm-head-side" },
            difficultyPill(st.difficulty),
            verifyControl(st.slug),
          ),
        ),
        st.project ? h("div", { class: "step-project rm-project" },
          h("span", { class: "proj-label", text: "Proof project" }),
          h("p", { text: st.project }),
        ) : null,
        resourceTabs(resources, { collapsed: true }),
        checklist(st.resources.topics),
      );
    });
    return h("section", { class: `phase rm-phase phase-${ph.key}` },
      h("div", { class: "phase-head" },
        h("span", { class: "phase-label", text: `Phase ${pi + 1}: ${title}` })),
      ph.description ? h("p", { class: "rm-phase-desc", text: ph.description }) : null,
      h("div", { class: "rm-cards" }, ...cards),
    );
  });

  function openTutmesh() {
    const doc = buildExport(data, `rm_${roadmapKey(data.job, data.roadmap)}`);
    const tm = store.get("tutmesh", { roadmaps: {}, order: [] });
    const existing = findRoadmap(tm, doc);
    if (existing) {
      doc.id = existing;
      doc.progress = tm.roadmaps[existing]?.progress || doc.progress;
      tm.roadmaps[existing] = doc;
    } else {
      tm.order.unshift(doc.id);
      tm.roadmaps[doc.id] = doc;
    }
    store.set("tutmesh", tm);

    const history = store.get("history", []);
    const entry = {
      id: doc.id,
      job: data.job,
      report: data.report,
      roadmap: data.roadmap,
      saved_at: new Date().toISOString(),
    };
    const idx = history.findIndex(x => x.id === entry.id);
    if (idx >= 0) history[idx] = entry; else history.unshift(entry);
    store.set("history", history.slice(0, 20));

    window.location.href = "/tutmesh/";
  }

  const summary = h("div", { class: "roadmap-summary" },
    h("div", { class: "rm-summary-main" },
      h("div", { class: "rm-summary-stats" },
        h("div", { class: "rm-stat" }, h("b", { text: String(steps.length) }), " skills"),
        h("div", { class: "rm-stat" }, h("b", { text: String(hours) }), " hours of learning"),
        h("div", { class: "rm-stat" }, h("b", { text: String(weeks) }), " weeks"),
      ),
      h("p", { class: "rm-summary-meta",
        text: `${data.roadmap.hours_per_week || 10} hours per week. 30 minutes of video equals 15 minutes of reading.` }),
    ),
    h("button", { type: "button", class: "btn primary large", id: "openTutmeshBtn", text: "Open in TutMesh" }),
  );

  container.replaceChildren(
    h("div", { class: "page-header" },
      h("div", { class: "page-eyebrow", text: "Analyzer" }),
      h("h1", { class: "page-title", text: "A clear path to job-ready" }),
      h("p", { class: "page-subtitle", text: `${jobLine ? `Your personalized roadmap for ${jobLine}` : "Your personalized roadmap"}` }),
    ),
    summary,
    ...phases,
    h("p", { class: "hint", style: "text-align: center; margin-top: 28px; font-size: 0.85rem;",
      text: "Your resume and job data are processed in memory and never stored on our servers." }),
  );

  document.getElementById("openTutmeshBtn").addEventListener("click", openTutmesh);
})();
