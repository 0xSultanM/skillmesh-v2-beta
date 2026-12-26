/* TutMesh: browser-only roadmap tracker. Depends on common.js (window.SM).
 * Storage: localStorage "sm:tutmesh" = { roadmaps: {id: doc}, order: [id, ...] }
 * doc.progress = { steps: {slug: true}, resources: {url: true}, notes: {slug: text}, time: {url: seconds} }
 * Daily streaks come from automatic tracking (media.js): 10 min of video OR 5 min of reading in-app.
 */
(() => {
  "use strict";
  const { $, h, store, toast, download, slugify, safeUrl, sanitizeRoadmapDoc, difficultyPill, resourceTabs, findRoadmap, dedupeTutmesh } = window.SM;
  const { activity, dayKey, GOALS, DEFAULT_GOALS } = window.SM.media;
  const MAX_IMPORT_BYTES = 2 * 1024 * 1024;

  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  let tm = store.get("tutmesh", { roadmaps: {}, order: [] });
  let currentId = null;
  const diffSel = new Set(); // difficulty filter for the open roadmap; empty = show all

  const save = () => { if (!store.set("tutmesh", tm)) toast("Couldn't save. Browser storage is full or disabled.", true); };
  const current = () => tm.roadmaps[currentId];
  // Attribute tracked study time to the roadmap that owns the resource (per-resource "min studied").
  function onActivity(e) {
    const { url, secs } = e.detail || {};
    if (!url || !secs) { renderStats(); return; }
    let touched = false;
    for (const id of tm.order) {
      const doc = tm.roadmaps[id];
      const has = doc.roadmap.phases.some(ph => ph.steps.some(st =>
        [...st.resources.video, ...st.resources.content].some(r => r.url === url)));
      if (has) { doc.progress.time ||= {}; doc.progress.time[url] = (doc.progress.time[url] || 0) + secs; touched = true; }
    }
    if (touched) save();
    renderStats();
    if (current()) renderWeek(current());
  }

  // ---------- import ----------
  async function importFile(file) {
    if (!file) return;
    if (file.size > MAX_IMPORT_BYTES) { toast("That file is too large to be a roadmap.", true); return; }
    let doc;
    try {
      doc = sanitizeRoadmapDoc(JSON.parse(await file.text()));
    } catch (e) {
      toast(e instanceof SyntaxError ? "That file isn't valid JSON." : e.message, true);
      return;
    }
    const existing = findRoadmap(tm, doc); // same id, or the same job + skills under another id
    if (existing && !confirm("This roadmap is already in TutMesh. Replace it with the imported copy (including its progress)?")) return;
    if (existing) doc.id = existing; else tm.order.unshift(doc.id);
    tm.roadmaps[doc.id] = doc;
    save();
    
    // Auto-save to history when importing
    if (doc.summary) {
      const hist = store.get("history", []);
      const entry = {
        id: doc.id,
        job: doc.job,
        report: { score: doc.summary.score, verdict: { label: doc.summary.verdict } },
        roadmap: doc.roadmap,
        saved_at: new Date().toISOString(),
      };
      const idx = hist.findIndex(h => h.id === entry.id);
      if (idx >= 0) hist[idx] = entry; else hist.unshift(entry);
      store.set("history", hist.slice(0, 20));
    }
    
    select(doc.id);
    toast("Roadmap imported. Happy learning!");
  }

  function setupImport() {
    const zone = $("#importDrop"), input = $("#importFile");
    input.addEventListener("change", () => { importFile(input.files[0]); input.value = ""; });
    zone.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
    ["dragenter", "dragover"].forEach(ev => zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.add("drag"); }));
    ["dragleave", "drop"].forEach(ev => zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.remove("drag"); }));
    zone.addEventListener("drop", e => importFile(e.dataTransfer.files[0]));
  }

  // ---------- list ----------
  function pctDone(doc) {
    const steps = doc.roadmap.phases.flatMap(p => p.steps);
    const done = steps.filter(s => doc.progress.steps[s.slug]).length;
    return steps.length ? Math.round((done * 100) / steps.length) : 0;
  }

  function renderList() {
    tm.order = tm.order.filter(id => tm.roadmaps[id]);
    $("#tmEmpty").hidden = tm.order.length > 0;
  }

  function select(id) {
    if (!tm.roadmaps[id]) return;
    if (id !== currentId) diffSel.clear();
    currentId = id;
    history.replaceState(null, "", `#${encodeURIComponent(id)}`);
    
    // Auto-save to history when opening a roadmap
    const doc = tm.roadmaps[id];
    if (doc && doc.summary) {
      const hist = store.get("history", []);
      const entry = {
        id: doc.id,
        job: doc.job,
        report: { score: doc.summary.score, verdict: { label: doc.summary.verdict } },
        roadmap: doc.roadmap,
        saved_at: new Date().toISOString(),
      };
      const idx = hist.findIndex(h => h.id === entry.id);
      if (idx >= 0) hist[idx] = entry; else hist.unshift(entry);
      store.set("history", hist.slice(0, 20));
    }
    
    renderList();
    renderMain();
  }

  // ---------- week plan ----------
  const DAY_MS = 86400000;
  function startOfDay(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function startOfWeek(d) {
    const x = startOfDay(d);
    const offset = (x.getDay() + 6) % 7; // Monday = 0
    x.setDate(x.getDate() - offset);
    return x;
  }
  function parseStart(doc) {
    const raw = doc.progress.started_at;
    let d = raw ? new Date(raw) : new Date();
    if (Number.isNaN(d.getTime())) d = new Date();
    if (!raw) {
      doc.progress.started_at = startOfDay(d).toISOString().slice(0, 10);
      save();
    }
    return startOfDay(d);
  }
  function weekTrackedSeconds() {
    const days = (activity.data() || {}).days || {};
    const today = startOfDay(new Date());
    let secs = 0;
    for (let d = startOfWeek(today); d <= today; d.setDate(d.getDate() + 1)) {
      const day = days[dayKey(d)] || {};
      secs += (day.video || 0) + (day.read || 0);
    }
    return secs;
  }

  // ---------- main ----------
  function renderMain() {
    const doc = current();
    $("#tmMain").hidden = !doc;
    if (!doc) { renderPageHeader(null); return; }
    const pct = pctDone(doc);
    const steps = doc.roadmap.phases.flatMap(p => p.steps);
    const done = steps.filter(s => doc.progress.steps[s.slug]).length;

    renderPageHeader(doc);
    $("#tmTitle").textContent = [doc.job.title, doc.job.company].filter(Boolean).join(" – ") || "Untitled roadmap";
    $("#tmSubtitle").textContent = doc.summary?.score != null
      ? `Fit score at export: ${doc.summary.score}/100${doc.summary.verdict ? `, ${doc.summary.verdict}` : ""}`
      : "Learning roadmap";
    $("#tmProgress").style.width = `${pct}%`;
    $("#tmProgressText").textContent = `${pct}% complete, ${done} of ${steps.length} steps`;

    renderStats();
    renderWeek(doc);
    renderSteps(doc);
  }

  function renderPageHeader(doc) {
    const title = $("#tmPageTitle"), sub = $("#tmPageSubtitle");
    if (!title || !sub) return;
    if (!doc) {
      title.textContent = "Small steps. Real progress.";
      sub.textContent = "Build the skills you need, one focused session at a time.";
      return;
    }
    const steps = doc.roadmap.phases.flatMap(p => p.steps);
    const hours = steps.reduce((n, s) => n + (Number(s.hours) || 0), 0);
    const job = [doc.job.title, doc.job.company].filter(Boolean).join(" – ") || "Learning roadmap";
    title.textContent = "Your path to the next role";
    sub.textContent = `${job}, ${steps.length} steps${hours ? `, ${hours} hours` : ""}`;
  }

  function fmtTime(mins) {
    const m = Math.round(mins);
    return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, "0")}`;
  }

  function renderStats() {
    const s = activity.streaks();
    const today = activity.data().days[dayKey(new Date())] || {};
    const videoMin = Math.round((today.video || 0) / 60);
    const readMin = Math.round((today.read || 0) / 60);
    const videoGoalMin = Math.round(GOALS.video / 60);
    const readGoalMin = Math.round(GOALS.read / 60);

    // Streak headline + subtitle
    const streakTitleEl = $("#streakTitle");
    const streakSubEl = $("#streakSubtitle");
    if (streakTitleEl) streakTitleEl.textContent = s.current > 0 ? `You're on a ${s.current}-day streak.` : "Your next streak starts today.";
    if (streakSubEl) streakSubEl.textContent = `${s.current} day streak, best ${s.best} ${s.best === 1 ? "day" : "days"}`;

    // Goal display bars
    const watchTimeEl = $("#watchTime");
    const readTimeEl = $("#readTime");
    const watchGoalEl = $("#watchGoal");
    const readGoalEl = $("#readGoal");
    const watchBarEl = $("#watchBar");
    const readBarEl = $("#readBar");
    if (watchTimeEl) watchTimeEl.textContent = fmtTime(videoMin);
    if (readTimeEl) readTimeEl.textContent = fmtTime(readMin);
    if (watchGoalEl) watchGoalEl.textContent = fmtTime(videoGoalMin);
    if (readGoalEl) readGoalEl.textContent = fmtTime(readGoalMin);
    if (watchBarEl) watchBarEl.style.width = `${Math.min(100, videoGoalMin ? Math.round((videoMin / videoGoalMin) * 100) : 0)}%`;
    if (readBarEl) readBarEl.style.width = `${Math.min(100, readGoalMin ? Math.round((readMin / readGoalMin) * 100) : 0)}%`;

    // Metrics
    $("#dayStreak").textContent = s.current;
    $("#dayStreakSub").textContent = `Best: ${s.best} day${s.best !== 1 ? "s" : ""}`;

    renderHeatmap(activity.data().days);
  }

  function renderWeek(doc) {
    const card = $("#tmWeekCard");
    if (!card) return;
    const steps = doc.roadmap.phases.flatMap(p => p.steps);
    const start = parseStart(doc);
    const totalWeeks = Math.max(1, Number(doc.roadmap.total_weeks) || Math.max(...steps.map(s => s.end_week || 1), 1));
    const rawWeek = Math.floor((startOfDay(new Date()) - start) / (DAY_MS * 7)) + 1;
    const week = Math.min(totalWeeks, Math.max(1, rawWeek));
    const weekSteps = steps.filter(s => (s.start_week || 1) <= week && (s.end_week || s.start_week || 1) >= week);
    const target = Math.max(1, Number(doc.roadmap.hours_per_week) || 10);
    const tracked = weekTrackedSeconds();
    const trackedH = tracked / 3600;

    $("#tmWeekTitle").textContent = `Week ${week} of ${totalWeeks}`;
    const weekHours = weekSteps.reduce((n, s) => {
      const span = Math.max(1, (s.end_week || s.start_week || 1) - (s.start_week || 1) + 1);
      return n + (Number(s.hours) || 0) / span;
    }, 0);
    $("#tmWeekSub").textContent = weekSteps.length
      ? `${weekSteps.length} step${weekSteps.length === 1 ? "" : "s"} scheduled, about ${Math.round(weekHours)} hours of material this week`
      : "No steps scheduled this week. The list below keeps everything available.";
    $("#tmWeekHours").textContent = `${trackedH.toFixed(1)} / ${target} h`;
    $("#tmWeekBar").style.width = `${Math.min(100, Math.round((trackedH / target) * 100))}%`;

    const rows = weekSteps.map(st => {
      const id = `tm-week-${slugify(st.slug)}`;
      const cb = h("input", { type: "checkbox", id, class: "tm-week-check" });
      cb.checked = !!doc.progress.steps[st.slug];
      cb.addEventListener("change", () => {
        if (cb.checked) doc.progress.steps[st.slug] = true; else delete doc.progress.steps[st.slug];
        save(); renderList(); renderMain();
      });
      return h("label", { class: `tm-week-step${doc.progress.steps[st.slug] ? " is-done" : ""}`, for: id },
        cb,
        h("span", { class: "tm-week-step-name", text: st.name }),
        h("span", { class: "tm-week-step-meta", text: `${st.hours} h, week ${st.start_week}${st.end_week > st.start_week ? `\u2013${st.end_week}` : ""}` }),
      );
    });
    if (!rows.length) {
      const next = steps.find(s => !doc.progress.steps[s.slug]);
      rows.push(h("p", { class: "tm-week-empty", text: next
        ? `Next up: ${next.name}, scheduled for week ${next.start_week}.`
        : "Everything is complete. Nice work." }));
    }
    $("#tmWeekSteps").replaceChildren(...rows);
  }

  // One column per week (Sunday first) for the past 12 months, with month names on top.
  function renderHeatmap(days) {
    const now = new Date();
    const end = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const start = new Date(end.getFullYear() - 1, end.getMonth(), end.getDate() + 1);
    start.setDate(start.getDate() - start.getDay());
    const cells = [], months = [];
    let col = 0, video = 0, read = 0;
    for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
      const dow = d.getDay();
      if (dow === 0) {
        col++;
        if (!months.length || months[months.length - 1].month !== d.getMonth()) months.push({ col, month: d.getMonth() });
      }
      const day = days[dayKey(d)] || {};
      const v = day.video || 0, r = day.read || 0;
      video += v; read += r;
      const m = Math.round((v + r) / 60);
      const earned = activity.qualifies(day);
      const lvl = m <= 0 ? 0 : !earned ? 1 : m < 20 ? 2 : m < 45 ? 3 : 4;
      const label = d.toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric", year: "numeric" });
      cells.push(h("div", { class: `heatmap-cell l${lvl}${earned ? " earned" : ""}`, style: `grid-column:${col + 1};grid-row:${dow + 2}`,
        title: `${label}: ${m ? `${Math.round(v / 60)} min video, ${Math.round(r / 60)} min reading` : "no tracked study"}${earned ? ", streak day ✓" : ""}` }));
    }
    if (months.length > 1 && months[1].col - months[0].col < 3) months.shift(); // a clipped first month would overlap the next label
    const last = months[months.length - 1];
    last.end = col - last.col < 2; // too few columns left for the name: anchor it to the right edge instead of overflowing
    const map = $("#heatmap");
    map.style.setProperty("--weeks", String(col));
    map.replaceChildren(
      ...months.map(mo => h("span", { class: `heat-month${mo.end ? " end" : ""}`, style: `grid-column:${mo.col + 1}${mo.end ? " / -1" : ""}`, text: MONTHS[mo.month] })),
      ...[["Mon", 3], ["Wed", 5], ["Fri", 7]].map(([text, row]) => h("span", { class: "heat-day", style: `grid-row:${row}`, text })),
      ...cells);
    map.scrollLeft = map.scrollWidth; // narrow screens: start at the most recent weeks

    const total = Math.floor((video + read) / 60);
    const w = activity.weeks();
    $("#totalTracked").textContent = `${total.toLocaleString()} min`;
    $("#totalTrackedSub").textContent = `${Math.floor(video / 60).toLocaleString()} watched, ${Math.floor(read / 60).toLocaleString()} read`;
    $("#weeklyStreak").textContent = w.current;
    $("#weeklyStreakSub").textContent = `${w.current === 1 ? "1 week" : `${w.current} weeks`}, ${w.thisWeek} of 7 days this week`;
    map.setAttribute("aria-label", `Study activity for the past 12 months: ${total} minutes tracked, ${w.current}-week streak`);
  }

  function renderSteps(doc) {
    const p = doc.progress;
    const hideDone = $("#hideCompleted").checked;
    const all = doc.roadmap.phases.flatMap(ph => ph.steps);
    const count = d => all.filter(s => s.difficulty === d).length;
    const doneAll = all.filter(s => p.steps[s.slug]).length;
    [...diffSel].forEach(d => { if (!count(d)) diffSel.delete(d); });

    // Update difficulty filter button counts and pressed state
    const diffButtons = [
      { diff: "easy", btn: document.querySelector(".diff-easy"), countEl: $("#easyCount") },
      { diff: "medium", btn: document.querySelector(".diff-medium"), countEl: $("#mediumCount") },
      { diff: "hard", btn: document.querySelector(".diff-hard"), countEl: $("#hardCount") },
    ];
    diffButtons.forEach(({ diff, btn, countEl }) => {
      if (countEl) countEl.textContent = count(diff);
      if (btn) btn.setAttribute("aria-pressed", String(!diffSel.size || diffSel.has(diff)));
    });

    const shown = st => !(hideDone && p.steps[st.slug]) && (!diffSel.size || diffSel.has(st.difficulty));
    let n = 0;
    let phaseIndex = 0;
    const phases = doc.roadmap.phases.map(ph => {
      const done = ph.steps.filter(s => p.steps[s.slug]).length;
      if (!ph.steps.some(shown)) { n += ph.steps.length; return null; }
      // Dynamic phase numbering based on actual order
      phaseIndex++;
      const phaseNum = String(phaseIndex).padStart(2, "0");
      const phaseTitle = ph.title.includes(":") ? ph.title.split(":").slice(1).join(":").trim() : ph.title;
      
      // Sort steps: incomplete first, completed last
      const sortedSteps = [...ph.steps].sort((a, b) => {
        const aDone = !!p.steps[a.slug];
        const bDone = !!p.steps[b.slug];
        if (aDone === bDone) return 0;
        return aDone ? 1 : -1; // incomplete first, completed last
      });
      
      const phaseDone = ph.steps.filter(s => !!p.steps[s.slug]).length;
      const verified = store.get("verified", {}) || {};
      const toVerify = ph.steps.filter(s => p.steps[s.slug] && !verified[s.slug]);
      return h("section", { class: `phase phase-${ph.key}` },
        h("div", { class: "phase-head" },
          h("span", { class: "phase-label", text: `Phase ${Number(phaseNum)}: ${phaseTitle}` })),
        h("div", { class: "timeline" }, ...sortedSteps.map(st => {
          n++;
          return shown(st) ? stepCard(doc, st, n) : null;
        })),
        h("div", { class: `phase-checkpoint${phaseDone === ph.steps.length ? " is-complete" : ""}` },
          h("span", { class: "phase-checkpoint-label", text: phaseDone === ph.steps.length
            ? "Phase complete. Turn finished work into proof."
            : `${phaseDone} of ${ph.steps.length} steps complete` }),
          ...toVerify.map(st => h("a", { class: "phase-verify", href: `/quiz/${st.slug}/`, text: `Verify ${st.name}` })),
        ));
    }).filter(Boolean);
    $("#tmSteps").replaceChildren(...(phases.length ? phases
      : [h("p", { class: "hint steps-empty", text: all.length === doneAll && hideDone && !diffSel.size
          ? "Everything is completed. Turn off \u201cHide completed\u201d to see the steps again."
          : "No steps match these filters." })]));
  }

  function tierLabel(st) {
    const p = String(st.priority || "").toLowerCase();
    if (p === "foundation") return "Foundation";
    if (p === "nice" || p === "preferred") return "Nice-to-have";
    if (!p) return "Required";
    return p[0].toUpperCase() + p.slice(1);
  }

  function stepCard(doc, st, n) {
    const p = doc.progress;
    const id = `tm-step-${slugify(st.slug)}`;
    const card = h("article", { class: `step-card ${p.steps[st.slug] ? "done" : ""}` });
    const cb = h("input", { type: "checkbox", id, class: "step-check", "aria-label": `Mark ${st.name} as done` });
    cb.checked = !!p.steps[st.slug];
    cb.addEventListener("change", () => {
      if (cb.checked) p.steps[st.slug] = true; else delete p.steps[st.slug];
      save();
      renderList();
      renderMain();
      if (cb.checked) toast(`Nice! ${st.name} completed.`);
    });

    const resDone = [...st.resources.video, ...st.resources.content].filter(r => p.resources[r.url]).length;
    const resTotal = st.resources.video.length + st.resources.content.length;
    const studied = Math.round([...st.resources.video, ...st.resources.content].reduce((n, r) => n + ((p.time || {})[r.url] || 0), 0) / 60);
    const projectId = `tm-project-${slugify(st.slug)}`;
    const projectCb = h("input", { type: "checkbox", id: projectId, class: "project-check" });
    projectCb.checked = !!(p.projects || {})[st.slug];
    projectCb.addEventListener("change", () => {
      p.projects ||= {};
      if (projectCb.checked) p.projects[st.slug] = true; else delete p.projects[st.slug];
      save(); renderMain();
      toast(projectCb.checked ? `${st.name} project shipped. That is strong evidence.` : "Project unmarked.");
    });
    const projectToggle = h("label", { class: "project-toggle", for: projectId }, projectCb, "Project shipped");

    card.append(
      h("div", { class: "step-main" },
        h("header", { class: "step-header" },
          h("div", { class: "step-heading" }, cb, h("label", { for: id, class: "step-title", text: st.name })),
          difficultyPill(st.difficulty)),
        h("div", { class: "step-meta", title: st.reason || "" },
          ...[
            tierLabel(st),
            `${st.hours} h`,
            `Week ${st.start_week}${st.end_week > st.start_week ? `\u2013${st.end_week}` : ""}`,
            resTotal ? `${resDone}/${resTotal} resources` : null,
            studied ? `${studied} min studied` : null,
          ].filter(Boolean).map(part => h("span", { text: part }))),
        st.project ? h("div", { class: "step-project" },
          h("span", { class: "proj-label", text: "Proof project" }),
          h("p", { text: st.project }),
          projectToggle) : null,
        resourceTabs(st.resources, {
          collapsed: false,
          checked: url => !!p.resources[url],
          onCheck: (url, on) => { if (on) p.resources[url] = true; else delete p.resources[url]; save(); renderMain(); },
          timeFor: url => (p.time || {})[url] || 0,
          topicChecked: key => !!(p.topics || {})[`${st.slug}|${key}`],
          onTopicCheck: (key, on) => { p.topics ||= {}; if (on) p.topics[`${st.slug}|${key}`] = true; else delete p.topics[`${st.slug}|${key}`]; save(); },
        }),
      ),
    );
    return card;
  }

  // ---------- edit daily goal ----------
  // Only the goal is editable. Tracked time is never typed in: it is counted by the player and the reader (media.js).
  function setupGoalEdit() {
    const form = $("#goalEdit"), btn = $("#editGoalBtn");
    const display = $("#goalDisplay");
    const video = $("#watchGoalInput"), read = $("#readGoalInput");
    const toggle = open => {
      form.hidden = !open;
      if (display) display.hidden = !!open;
      btn.setAttribute("aria-expanded", String(open));
    };
    btn.addEventListener("click", () => {
      if (!form.hidden) { toggle(false); return; }
      video.value = Math.round(GOALS.video / 60);
      read.value = Math.round(GOALS.read / 60);
      toggle(true);
      video.focus();
    });
    $("#cancelGoalBtn").addEventListener("click", () => toggle(false));
    $("#resetGoalBtn").addEventListener("click", () => { video.value = DEFAULT_GOALS.video / 60; read.value = DEFAULT_GOALS.read / 60; });
    $("#saveGoalBtn").addEventListener("click", () => {
      activity.setGoals({ video: Number(video.value) * 60, read: Number(read.value) * 60 });
      toggle(false);
      renderStats();
      toast(`Daily goal saved: watch ${video.value} min or read ${read.value} min.`);
    });
  }

  // ---------- actions ----------
  // ---------- calendar + progress portability ----------
  function icsEscape(value) {
    return String(value || "").replace(/\\/g, "\\\\").replace(/\n/g, "\\n").replace(/,/g, "\\,").replace(/;/g, "\\;");
  }
  function foldLine(line) {
    const out = [];
    let rest = String(line);
    while (rest.length > 73) {
      out.push(rest.slice(0, 73));
      rest = " " + rest.slice(73);
    }
    out.push(rest);
    return out.join("\r\n");
  }
  function downloadCalendar(doc) {
    const start = startOfWeek(parseStart(doc));
    const stamp = new Date().toISOString().replace(/[-:]/g, "").split(".")[0] + "Z";
    const steps = doc.roadmap.phases.flatMap(p => p.steps);
    const lines = [
      "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//SkillMesh//Learning plan//EN",
      "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
      `X-WR-CALNAME:${icsEscape(`SkillMesh plan: ${doc.job.title || "roadmap"}`)}`,
    ];
    steps.forEach((st, i) => {
      const day = new Date(start);
      day.setDate(day.getDate() + ((st.start_week || 1) - 1) * 7);
      const end = new Date(day); end.setDate(end.getDate() + 1);
      const ymd = d => `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
      const resource = st.resources?.video?.[0] || st.resources?.content?.[0];
      const desc = [
        st.project || "",
        `Week ${st.start_week}${st.end_week > st.start_week ? `-${st.end_week}` : ""}, ${st.hours} hours`,
        resource ? `Resource: ${resource.title} ${resource.url}` : "",
      ].filter(Boolean).join("\n");
      lines.push(
        "BEGIN:VEVENT",
        `UID:${slugify(st.slug)}-${i}@skillmesh`,
        `DTSTAMP:${stamp}`,
        `DTSTART;VALUE=DATE:${ymd(day)}`,
        `DTEND;VALUE=DATE:${ymd(end)}`,
        `SUMMARY:${icsEscape(`Study: ${st.name}`)}`,
        `DESCRIPTION:${icsEscape(desc)}`,
        "END:VEVENT",
      );
    });
    lines.push("END:VCALENDAR");
    download(`skillmesh-plan-${slugify(doc.job.title || "roadmap")}.ics`,
      new Blob([lines.map(foldLine).join("\r\n")], { type: "text/calendar" }));
  }

  async function importProgress(file) {
    const doc = current();
    if (!doc) return;
    let raw;
    try { raw = JSON.parse(await file.text()); } catch { toast("That file isn't valid JSON.", true); return; }
    const incoming = raw && typeof raw === "object" && raw.progress && typeof raw.progress === "object" ? raw.progress : raw;
    if (!incoming || typeof incoming !== "object") { toast("No progress found in that file.", true); return; }

    const steps = doc.roadmap.phases.flatMap(p => p.steps);
    const slugs = new Set(steps.map(s => s.slug));
    const urls = new Set(steps.flatMap(s => [...(s.resources.video || []), ...(s.resources.content || [])].map(r => r.url)));
    const p = doc.progress;
    const next = {
      steps: { ...(p.steps || {}) },
      resources: { ...(p.resources || {}) },
      topics: { ...(p.topics || {}) },
      notes: { ...(p.notes || {}) },
      noteUrls: { ...(p.noteUrls || {}) },
      time: { ...(p.time || {}) },
      projects: { ...(p.projects || {}) },
      started_at: p.started_at || "",
    };
    let found = 0;

    if (incoming.steps && typeof incoming.steps === "object") {
      Object.entries(incoming.steps).forEach(([slug, on]) => {
        if (on && slugs.has(slug)) { next.steps[slug] = true; found++; }
      });
    }
    if (incoming.resources && typeof incoming.resources === "object") {
      Object.entries(incoming.resources).forEach(([url, on]) => {
        if (on && urls.has(url)) { next.resources[url] = true; found++; }
      });
    }
    if (incoming.time && typeof incoming.time === "object") {
      Object.entries(incoming.time).forEach(([url, secs]) => {
        if (urls.has(url) && Number.isFinite(Number(secs)) && Number(secs) > 0) { next.time[url] = Number(secs); found++; }
      });
    }
    if (incoming.notes && typeof incoming.notes === "object") {
      Object.entries(incoming.notes).forEach(([slug, text]) => {
        if (slugs.has(slug) && typeof text === "string") { next.notes[slug] = text.slice(0, 4000); found++; }
      });
    }
    if (incoming.noteUrls && typeof incoming.noteUrls === "object") {
      Object.entries(incoming.noteUrls).forEach(([slug, urls]) => {
        if (slugs.has(slug) && Array.isArray(urls)) {
          const merged = [...new Set([...(next.noteUrls[slug] || []), ...urls.map(safeUrl).filter(Boolean)])].slice(0, 10);
          if (merged.length) { next.noteUrls[slug] = merged; found++; }
        }
      });
    }
    if (incoming.projects && typeof incoming.projects === "object") {
      Object.entries(incoming.projects).forEach(([slug, on]) => {
        if (on && slugs.has(slug)) { next.projects[slug] = true; found++; }
      });
    }
    if (incoming.topics && typeof incoming.topics === "object") {
      Object.entries(incoming.topics).forEach(([key, on]) => {
        const slug = String(key).split("|")[0];
        if (on && slugs.has(slug)) { next.topics[key] = true; found++; }
      });
    }
    if (!next.started_at && typeof incoming.started_at === "string" && /^\d{4}-\d{2}-\d{2}/.test(incoming.started_at)) {
      next.started_at = incoming.started_at.slice(0, 10);
    }
    if (!found) { toast("No matching progress found in that file.", true); return; }
    if (!confirm(`Import progress into "${doc.job.title || "this roadmap"}"? Existing progress is kept and merged.`)) return;
    doc.progress = next;
    save();
    renderMain();
    toast(`Progress imported (${found} item${found === 1 ? "" : "s"}).`);
  }

  // ---------- topic notes popup ----------
  function allSteps(doc) {
    return doc.roadmap.phases.flatMap(ph => ph.steps);
  }

  function setupNotes() {
    const modal = $("#notesModal");
    if (!modal) return;
    const topicSel = $("#noteTopic");
    const text = $("#noteText");
    const urlInput = $("#noteUrl");
    const addBtn = $("#addNoteUrl");
    const urlList = $("#noteUrlList");
    const saveBtn = $("#saveNoteBtn");
    let pendingUrls = [];

    const setEnabled = on => {
      text.disabled = !on;
      urlInput.disabled = !on;
      addBtn.disabled = !on;
      saveBtn.disabled = !on;
    };

    const renderUrls = () => {
      urlList.replaceChildren(...(pendingUrls.length ? pendingUrls.map((url, i) =>
        h("li", null,
          h("a", { href: url, target: "_blank", rel: "noopener noreferrer", text: url }),
          h("button", {
            type: "button", class: "note-url-remove", "aria-label": `Remove ${url}`, text: "\u00d7",
            onclick: () => { pendingUrls.splice(i, 1); renderUrls(); },
          }),
        )
      ) : [h("li", { class: "note-empty", text: "No links added yet." })]));
    };

    const reset = () => {
      topicSel.value = "";
      text.value = "";
      pendingUrls = [];
      renderUrls();
      setEnabled(false);
    };

    const close = () => { modal.hidden = true; };
    const open = () => {
      const doc = current();
      if (!doc) return;
      topicSel.replaceChildren(
        h("option", { value: "", text: "Select a topic\u2026" }),
        ...allSteps(doc).map(st => {
          const has = !!((doc.progress.notes || {})[st.slug] || "").trim()
            || (((doc.progress.noteUrls || {})[st.slug]) || []).length > 0;
          return h("option", { value: st.slug, text: st.name + (has ? " \u2022" : "") });
        }),
      );
      reset();
      modal.hidden = false;
      topicSel.focus();
    };

    topicSel.addEventListener("change", () => {
      const doc = current();
      const slug = topicSel.value;
      if (!doc || !slug) { reset(); return; }
      text.value = (doc.progress.notes || {})[slug] || "";
      pendingUrls = [ ...(((doc.progress.noteUrls || {})[slug]) || []) ];
      renderUrls();
      setEnabled(true);
      text.focus();
    });

    const addUrl = () => {
      const value = urlInput.value.trim();
      if (!value) return;
      const safe = safeUrl(value);
      if (!safe) { toast("Enter a full http(s) URL.", true); return; }
      if (pendingUrls.includes(safe)) { toast("That URL is already added."); return; }
      if (pendingUrls.length >= 10) { toast("Up to 10 URLs per note.", true); return; }
      pendingUrls.push(safe);
      urlInput.value = "";
      renderUrls();
      urlInput.focus();
    };
    addBtn.addEventListener("click", addUrl);
    urlInput.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); addUrl(); } });

    saveBtn.addEventListener("click", () => {
      const doc = current();
      const slug = topicSel.value;
      if (!doc || !slug) return;
      doc.progress.notes ||= {};
      doc.progress.noteUrls ||= {};
      const note = text.value.trim();
      if (note) doc.progress.notes[slug] = note; else delete doc.progress.notes[slug];
      if (pendingUrls.length) doc.progress.noteUrls[slug] = pendingUrls.slice(0, 10);
      else delete doc.progress.noteUrls[slug];
      save();
      close();
      toast("Note saved.");
    });

    $("#notesBtn")?.addEventListener("click", open);
    $("#closeNotesModal")?.addEventListener("click", close);
    $("#cancelNoteBtn")?.addEventListener("click", close);
    modal.addEventListener("click", e => { if (e.target === modal) close(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !modal.hidden) close(); });
  }

  function setupActions() {
    window.addEventListener("sm:activity", onActivity);
    window.addEventListener("sm:media-closed", () => {
      // Keep the open resource tabs in place after a video/reader closes.
      if (current()) { renderStats(); renderWeek(current()); }
    });
    window.addEventListener("storage", e => { if (e.key === "sm:activity") { renderStats(); if (current()) renderWeek(current()); } });
    $("#hideCompleted").addEventListener("change", () => current() && renderSteps(current()));

    // Difficulty filter toggle buttons - exclusive selection
    document.querySelectorAll(".diff-toggle").forEach(btn => {
      btn.addEventListener("click", () => {
        const diff = btn.classList.contains("diff-easy") ? "easy"
          : btn.classList.contains("diff-medium") ? "medium"
          : "hard";
        
        // If already selected, clear all filters (show all)
        if (diffSel.has(diff)) {
          diffSel.clear();
        } else {
          // Exclusive selection - clear others and select this one
          diffSel.clear();
          diffSel.add(diff);
        }
        
        if (current()) renderSteps(current());
      });
    });

    $("#calendarBtn")?.addEventListener("click", () => {
      const doc = current();
      if (doc) downloadCalendar(doc);
    });
    $("#importProgressBtn")?.addEventListener("click", () => $("#importProgressFile").click());
    $("#importProgressFile")?.addEventListener("change", async e => {
      const file = e.target.files[0];
      e.target.value = "";
      if (file) await importProgress(file);
    });

    $("#exportJsonProgressBtn").addEventListener("click", () => {
      const doc = current();
      if (!doc) return;
      // Export with progress included
      const out = { ...doc, exported_at: new Date().toISOString() };
      download(`tutmesh-${slugify(doc.job.title)}-with-progress.json`, new Blob([JSON.stringify(out, null, 2)], { type: "application/json" }));
    });
    $("#exportPdfBtn").addEventListener("click", async e => {
      const doc = current();
      if (!doc) return;
      const btn = e.currentTarget;
      btn.classList.add("loading"); btn.disabled = true;
      try {
        await window.SM.downloadRoadmapPdf(doc);
      } catch (err) { toast(err.message, true); }
      finally { btn.classList.remove("loading"); btn.disabled = false; }
    });
    $("#removeRoadmapBtn").addEventListener("click", () => {
      $("#removeModal").hidden = false;
    });
    $("#closeRemoveModal").addEventListener("click", () => {
      $("#removeModal").hidden = true;
    });
    $("#cancelRemoveBtn").addEventListener("click", () => {
      $("#removeModal").hidden = true;
    });
    $("#exportBeforeRemoveBtn").addEventListener("click", () => {
      const doc = current();
      if (!doc) return;
      const out = { ...doc, exported_at: new Date().toISOString() };
      download(`tutmesh-${slugify(doc.job.title)}-with-progress.json`, new Blob([JSON.stringify(out, null, 2)], { type: "application/json" }));
    });
    $("#confirmRemoveBtn").addEventListener("click", () => {
      const doc = current();
      if (!doc) return;
      delete tm.roadmaps[currentId];
      tm.order = tm.order.filter(id => id !== currentId);
      save();
      currentId = tm.order[0] || null;
      $("#removeModal").hidden = true;
      renderList();
      if (currentId) select(currentId); else { $("#tmMain").hidden = true; history.replaceState(null, "", location.pathname); }
      toast("Roadmap removed.");
    });
    $("#switchRoadmapBtn").addEventListener("click", () => {
      const dropdown = $("#roadmapDropdown");
      dropdown.hidden = !dropdown.hidden;
      if (!dropdown.hidden) {
        renderRoadmapDropdown();
      }
    });
    // Close dropdown when clicking outside
    document.addEventListener("click", e => {
      const dropdown = $("#roadmapDropdown");
      const btn = $("#switchRoadmapBtn");
      if (dropdown && !dropdown.hidden && !dropdown.contains(e.target) && e.target !== btn) {
        dropdown.hidden = true;
      }
    });
    window.addEventListener("storage", e => { // another tab changed TutMesh
      if (e.key !== "sm:tutmesh") return;
      tm = store.get("tutmesh", { roadmaps: {}, order: [] });
      if (!tm.roadmaps[currentId]) currentId = tm.order[0] || null;
      renderList(); renderMain();
    });
  }

  function renderRoadmapDropdown() {
    const dropdown = $("#roadmapDropdown");
    dropdown.replaceChildren();
    tm.order.forEach(id => {
      const doc = tm.roadmaps[id];
      if (!doc) return;
      const item = document.createElement("div");
      item.className = `roadmap-dropdown-item ${id === currentId ? "active" : ""}`;
      item.innerHTML = `
        <div class="roadmap-dropdown-item-title">${doc.job.title || "Untitled roadmap"}</div>
        <div class="roadmap-dropdown-item-meta">${doc.job.company || ""}, ${doc.roadmap.step_count} steps</div>
      `;
      item.addEventListener("click", () => {
        select(id);
        dropdown.hidden = true;
      });
      dropdown.appendChild(item);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    setupImport();
    setupActions();
    setupGoalEdit();
    setupNotes();
    if (dedupeTutmesh(tm)) save(); // older versions could store the same roadmap more than once
    renderList();
    const wanted = decodeURIComponent(location.hash.slice(1));
    if (wanted && tm.roadmaps[wanted]) select(wanted);
    else if (tm.order[0]) select(tm.order[0]);
  });
})();
