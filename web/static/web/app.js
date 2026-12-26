/* SkillMesh AI dashboard. Depends on common.js (window.SM). */
(() => {
  "use strict";
  const { $, $$, h, store, post, toast, download, downloadRoadmapPdf, slugify, buildExport, difficultyPill, difficultyFilter, resourceTabs, roadmapKey, findRoadmap, statusStamp, dedupeTutmesh, dedupeHistory } = window.SM;
  const TESSERACT_URL = "https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js";

  const state = {
    profile: null, job: null, github: null, result: null, analysisId: null,
    jobMode: "url", resumeFile: null, jobsList: [],
  };

  function verifiedList() {
    const map = store.get("verified", {}) || {};
    return Object.keys(map).map(slug => ({ slug, level: (map[slug] && map[slug].level) || 70 }));
  }

  function verifyControl(slug) {
    const verified = (store.get("verified", {}) || {})[slug];
    return verified
      ? h("span", { class: "verify-badge", text: "VERIFIED" })
      : h("a", { class: "verify-link", href: `/quiz/${slug}/`, text: "Verify skill" });
  }

  async function busy(btn, fn) {
    btn.classList.add("loading"); btn.disabled = true;
    try { return await fn(); }
    catch (e) { toast(e.message || "Something went wrong.", true); }
    finally { btn.classList.remove("loading"); btn.disabled = false; updateButtons(); }
  }

  /* Print the result sheet only. The print stylesheet keys off body.print-mode. */
  function printReport() {
    const body = document.body;
    body.classList.add("print-mode");
    let cleaned = false;
    const cleanup = () => {
      if (cleaned) return;
      cleaned = true;
      body.classList.remove("print-mode");
      window.removeEventListener("afterprint", cleanup);
    };
    window.addEventListener("afterprint", cleanup);
    setTimeout(() => {
      window.print();
      setTimeout(cleanup, 1500);
    }, 50);
  }

  function setStep(n) {
    $$(".step-item").forEach(el => {
      const s = Number(el.dataset.step);
      el.classList.toggle("active", s === n);
      el.classList.toggle("done", s < n);
    });
    $$(".step-line").forEach((line, i) => {
      line.classList.toggle("done", i + 1 < n);
    });
  }

  function updateButtons() {
    $('[data-profile-mode="resume"]').classList.toggle("has-data", !!state.profile);
    $('[data-profile-mode="github"]').classList.toggle("has-data", !!state.github);
    $("#analyzeBtn").disabled = !((state.profile || state.github) && state.job);
    if ($("#jobList")) renderJobCompare();
  }

  function tabs(attr, onChange) {
    $$(`[data-${attr}-mode]`).forEach(btn => btn.addEventListener("click", () => {
      const mode = btn.dataset[`${attr}Mode`];
      $$(`[data-${attr}-mode]`).forEach(b => b.setAttribute("aria-selected", String(b === btn)));
      onChange(mode);
    }));
  }

  function dropzone(zone, input, onFile, accept = () => true) {
    input.addEventListener("change", () => input.files[0] && onFile(input.files[0]));
    zone.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
    ["dragenter", "dragover"].forEach(ev => zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.add("drag"); }));
    ["dragleave", "drop"].forEach(ev => zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.remove("drag"); }));
    zone.addEventListener("drop", e => { const f = e.dataTransfer.files[0]; if (f && accept(f)) onFile(f); });
  }

  function activeJobInput() {
    if (state.jobMode === "paste") return $("#jobTextPaste");
    if (state.jobMode === "screenshot") return $("#jobTextScreenshot");
    return $("#jobText");
  }

  // ---------- capabilities ----------
  async function loadHealth() {
    try {
      const d = await (await fetch("/api/health/")).json();
      $("#capabilities").replaceChildren(
        h("span", { class: "capability-line", text: d.llm ? "AI extraction on" : "Rule-based extraction, no AI key needed" }),
      );
    } catch { /* non-critical */ }
  }

  function autoStatus(el, text, kind = "") {
    if (!el) return;
    el.hidden = !text;
    el.className = `auto-status ${kind}`.trim();
    el.textContent = text || "";
  }

  // ---------- profile source (Resume / GitHub) ----------
  function setProfileMode(mode) {
    $$("[data-profile-mode]").forEach(b => b.setAttribute("aria-selected", String(b.dataset.profileMode === mode)));
    $$("[data-profile-panel]").forEach(p => { p.hidden = p.dataset.profilePanel !== mode; });
  }

  // ---------- resume ----------
  let resumeSeq = 0;
  async function parseResume(file) {
    const seq = ++resumeSeq, status = $("#resumeStatus"), zone = $("#resumeDrop");
    autoStatus(status, "Reading your resume…", "busy");
    zone.classList.add("working");
    try {
      const form = new FormData();
      form.append("file", file);
      const data = await post("/api/resume/parse/", { form });
      if (seq !== resumeSeq) return;
      state.profile = data.profile;
      renderProfile();
      setStep(2);
      autoStatus(status, `Found ${data.profile.skills.length} skills. Review them below.`, "ok");
      toast(`Found ${data.profile.skills.length} skills in your resume.`);
    } catch (e) {
      if (seq !== resumeSeq) return;
      autoStatus(status, e.message || "We couldn't read that file.", "error");
      toast(e.message || "We couldn't read that file.", true);
    } finally {
      if (seq === resumeSeq) { zone.classList.remove("working"); updateButtons(); }
    }
  }

  function setupResume() {
    tabs("profile", setProfileMode);
    const fileInput = $("#resumeFile");
    const dropZone = $("#resumeDrop");
    const browseBtn = $("#browseResumeBtn");
    
    // Browse button click handler
    if (browseBtn) {
      browseBtn.addEventListener("click", () => fileInput.click());
    }
    
    dropzone(dropZone, fileInput, file => {
      fileInput.value = "";
      if (file.size > 5 * 1024 * 1024) { toast("Please choose a file under 5 MB.", true); return; }
      state.resumeFile = file;
      $("#resumeFileName").textContent = file.name;
      parseResume(file);
    });
  }

  function toggleStrength(s) { s.strength = s.strength === "applied" ? "listed" : "applied"; renderProfile(); }

  function renderProfile() {
    const p = state.profile;
    $("#profileBox").hidden = false;
    $("#profileSource").textContent = p.source === "llm" ? "AI extracted" : "Rule-based";
    $("#pYears").value = p.years_experience ?? 0;
    $("#pSeniority").value = p.seniority || "unknown";
    $("#pEducation").value = p.education || "";
    const box = $("#profileChips");
    box.replaceChildren(...p.skills.map((s, i) => h("span", {
      class: `chip ${s.strength === "applied" ? "applied" : "listed"} ${s.known ? "" : "custom"}`,
      title: s.evidence ? `Evidence: ${s.evidence}` : "Click to toggle used / listed",
      role: "button", tabindex: "0",
      onclick: e => { if (!e.target.closest(".x")) toggleStrength(s); },
      onkeydown: e => { if (e.key === "Enter") toggleStrength(s); },
    }, s.name, h("button", { class: "x", type: "button", "aria-label": `Remove ${s.name}`, text: "×", onclick: () => { p.skills.splice(i, 1); renderProfile(); } }))));
    if (!p.skills.length) box.append(h("p", { class: "hint", text: "No skills detected. Add them below." }));
    updateButtons();
  }

  // ---------- GitHub ----------
  let ghAuth = { signed_in: false, oauth_configured: false, free_total: 1, free_remaining: 1, login: "" };

  async function loadGithubStatus() {
    try { ghAuth = await (await fetch("/api/github/status/", { credentials: "same-origin" })).json(); } catch { /* ignore */ }
    renderGithubAuth();
  }

  function stashDraft() {
    try {
      sessionStorage.setItem("sm:draft", JSON.stringify({
        profile: state.profile, job: state.job, github: state.github,
        jobText: $("#jobText").value, githubUser: $("#githubUser").value,
      }));
    } catch { /* ignore */ }
  }

  function restoreDraft() {
    let d = null;
    try { d = JSON.parse(sessionStorage.getItem("sm:draft") || "null"); sessionStorage.removeItem("sm:draft"); } catch { /* ignore */ }
    if (!d) return null;
    if (d.profile) { state.profile = d.profile; renderProfile(); }
    if (d.jobText) $("#jobText").value = d.jobText;
    if (d.job) { state.job = d.job; renderJob(); }
    if (d.github) { state.github = d.github; renderGithub(); }
    if (d.githubUser) $("#githubUser").value = d.githubUser;
    updateButtons();
    return d;
  }

  function signIn() {
    if (!ghAuth.oauth_configured) {
      toast("GitHub sign-in needs a one-time setup on this server: add GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET to .env, then restart it.", true);
      return;
    }
    stashDraft();
    window.location.href = "/auth/github/login/?next=/";
  }

  function renderGithubAuth(loginRequired = false) {
    const box = $("#ghAuth");
    if (ghAuth.signed_in) {
      box.className = "gh-auth-card ok";
      box.replaceChildren(
        h("strong", { style: "color: var(--good); font-size: 0.95rem;", text: "✓ Signed in as " }),
        h("strong", { text: `@${ghAuth.login}`, style: "color: var(--good);" }),
        h("span", { style: "color: var(--muted); font-size: 0.85rem; margin-left: 8px;", text: "unlimited analyses" }),
        h("button", { type: "button", class: "linklike", style: "margin-left: auto; color: var(--bad);", text: "Sign out", onclick: async () => {
          try { await post("/auth/github/logout/", { json: {} }); } catch { /* ignore */ }
          loadGithubStatus();
          toast("Signed out of GitHub. The token was revoked.");
        } }));
      return;
    }
    const left = ghAuth.free_remaining;
    const used = loginRequired || !left;
    box.className = `gh-auth-card ${used ? "warn" : ""}`;
    box.replaceChildren(
      h("div", { style: "flex: 1;" },
        h("strong", { style: `color: ${used ? "var(--warn)" : "var(--primary)"}; font-size: 0.95rem;`, text: used ? "Today's free GitHub analysis is used" : `${left} free GitHub ${left === 1 ? "analysis" : "analyses"} available today` }),
        h("p", { style: "margin: 4px 0 0; font-size: 0.85rem; color: var(--text-secondary);", text: used
          ? "Sign in with GitHub to keep analyzing right now, or come back tomorrow for another free one."
          : "Public data only. No permissions requested" }),
      ),
    );
  }

  function setupGithub() {
    $("#githubForm").addEventListener("submit", e => {
      e.preventDefault();
      const raw = $("#githubUser").value.trim();
      if (!raw) { toast("Enter a GitHub username or profile URL.", true); return; }
      busy($("#githubBtn"), async () => {
        const data = await post("/api/github/analyze/", { json: { username: raw } });
        state.github = data.github;
        ghAuth = { ...ghAuth, ...data.github_auth };
        renderGithub();
        renderGithubAuth();
        updateButtons();
      });
    });
    $("#githubClear").addEventListener("click", () => {
      state.github = null;
      $("#githubBox").hidden = true;
      $("#githubUser").value = "";
      updateButtons();
    });
  }

  function renderGithub() {
    const g = state.github;
    $("#githubBox").hidden = false;
    $("#ghSummary").replaceChildren(
      h("a", { class: "gh-user", href: g.profile_url, target: "_blank", rel: "noopener", text: `@${g.username}` }),
      h("span", { text: `${g.public_repos} public repos, ${g.repos_analyzed} analyzed, ${g.total_stars} stars` }),
    );
    const bar = $("#ghLangBar");
    bar.replaceChildren(...g.top_languages.map(l => h("span", {
      style: `width:${l.percent}%;background:var(--primary)`,
      title: `${l.name}: ${l.percent}%`,
    })));
    $("#ghLangLegend").replaceChildren(...g.top_languages.map(l => h("span", null,
      h("i", { style: `background:var(--primary)` }), l.name)));
    const box = $("#githubChips");
    box.replaceChildren(...g.skills.map(s => h("span", {
      class: "chip gh",
      title: s.evidence,
    }, s.name, h("span", { class: "lvl", text: String(s.level) }))));
    updateButtons();
  }

  // ---------- job input ----------
  function setJobMode(mode) {
    state.jobMode = mode;
    $$("[data-job-mode]").forEach(b => b.setAttribute("aria-selected", String(b.dataset.jobMode === mode)));
    $$("[data-job-panel]").forEach(p => { p.hidden = p.dataset.jobPanel !== mode; });
  }

  function isJobUrl(value) {
    if (!/^https?:\/\//i.test(value)) return false;
    try { return new URL(value).hostname.includes("."); } catch { return false; }
  }

  let jobFetchSeq = 0;
  let lastJobFetchUrl = "";
  async function fetchJobUrl(force = false) {
    const input = $("#jobUrl");
    const url = input.value.trim();
    if (!isJobUrl(url)) return;
    if (!force && url === lastJobFetchUrl) return;
    lastJobFetchUrl = url;
    const seq = ++jobFetchSeq;
    const status = $("#jobUrlStatus");
    if (status) { status.hidden = false; status.classList.add("busy"); status.textContent = "Fetching the job posting…"; }
    try {
      const data = await post("/api/job/scrape/", { json: { url } });
      if (seq !== jobFetchSeq) return;
      $("#jobText").value = data.text || "";
      state.job = null;
      if (data.text && data.text.length >= 80) {
        if (status) status.textContent = "Fetching complete. Reading the skills…";
        await parseJobText(data.text);
        if (seq === jobFetchSeq && status) { status.hidden = true; status.classList.remove("busy"); }
      } else {
        if (status) { status.hidden = true; status.classList.remove("busy"); }
        toast("Could not extract job description. Try pasting the text instead.", true);
      }
    } catch (e) {
      if (seq !== jobFetchSeq) return;
      if (status) { status.hidden = true; status.classList.remove("busy"); }
      lastJobFetchUrl = ""; // let a retry of the same URL through
      toast(e.message || "Could not fetch that job URL.", true);
    }
  }

  function setupJob() {
    tabs("job", setJobMode);
    const input = $("#jobUrl");
    const autoFetch = debounce(() => { if (isJobUrl(input.value.trim())) fetchJobUrl(); }, 900);
    $("#jobUrlForm").addEventListener("submit", e => {
      e.preventDefault();
      if (!$("#jobUrl").value.trim()) { toast("Enter a job URL.", true); return; }
      if (!isJobUrl($("#jobUrl").value.trim())) { toast("Enter a full http(s) job URL.", true); return; }
      fetchJobUrl(true);
    });
    // Paste should feel instant; typing waits for a pause so we do not scrape every keystroke.
    input.addEventListener("paste", () => {
      setTimeout(() => { if (isJobUrl(input.value.trim())) fetchJobUrl(true); }, 0);
    });
    input.addEventListener("input", autoFetch);
    $("#jobText").addEventListener("input", debounce(() => {
      const text = $("#jobText").value.trim();
      if (text.length >= 80) parseJobText(text);
    }, 1500));
    $("#jobTextPaste").addEventListener("input", debounce(() => {
      const text = $("#jobTextPaste").value.trim();
      if (text.length >= 80) parseJobText(text);
    }, 1500));
    setupScreenshot();
  }

  function setupScreenshot() {
    const fileInput = $("#screenshotFile");
    const dropZone = $("#screenshotDrop");
    dropzone(dropZone, fileInput, async file => {
      if (!file.type.startsWith("image/")) { toast("Please choose an image file.", true); return; }
      fileInput.value = "";
      await runOCR(file);
    });
    document.addEventListener("paste", e => {
      if (state.jobMode !== "screenshot") return;
      const items = e.clipboardData?.items;
      if (!items) return;
      for (const item of items) {
        if (item.type.startsWith("image/")) {
          e.preventDefault();
          runOCR(item.getAsFile());
          break;
        }
      }
    });
  }

  async function runOCR(file) {
    const status = $("#jobStatus");
    autoStatus(status, "Reading image with on-device OCR…", "busy");
    try {
      if (!window.Tesseract) {
        await new Promise((resolve, reject) => {
          const s = document.createElement("script");
          s.src = TESSERACT_URL; s.onload = resolve; s.onerror = reject;
          document.head.appendChild(s);
        });
      }
      const { data: { text } } = await Tesseract.recognize(file, "eng");
      $("#jobTextScreenshot").hidden = false;
      $("#jobTextScreenshot").value = text;
      $("#screenshotHint").textContent = "✓ OCR complete. Review and edit if needed.";
      if (text.trim().length >= 80) await parseJobText(text);
      autoStatus(status, "Screenshot read successfully.", "ok");
    } catch (e) {
      autoStatus(status, "OCR failed. Try a clearer image.", "error");
      toast("OCR failed: " + e.message, true);
    }
  }

  let jobSeq = 0;
  async function parseJobText(text) {
    const seq = ++jobSeq;
    try {
      const data = await post("/api/job/parse/", { json: { text } });
      if (seq !== jobSeq) return;
      state.job = data.job;
      renderJob();
      setStep(2);
      updateButtons();
    } catch (e) {
      if (seq !== jobSeq) return;
      if (e.code === "no_skills") {
        toast(e.message, true);
      } else {
        toast(e.message || "Couldn't extract job details.", true);
      }
    }
  }

  function renderJob() {
    const j = state.job;
    if (!j) return;
    
    // Determine which panel to show skills in based on job mode
    const suffix = state.jobMode === "paste" ? "Paste" : state.jobMode === "screenshot" ? "Screenshot" : "";
    
    // Show the skills box
    const skillsBox = $(`#jobSkillsBox${suffix}`);
    if (skillsBox) skillsBox.hidden = false;
    
    // Render required skills
    const requiredBox = $(`#requiredSkills${suffix}`);
    if (requiredBox) {
      requiredBox.replaceChildren(...(j.required || []).map((s, i) => h("span", {
        class: "chip applied",
        title: s.name,
      }, s.name, h("button", { class: "x", type: "button", "aria-label": `Remove ${s.name}`, text: "×", onclick: () => { j.required.splice(i, 1); renderJob(); } }))));
    }
    
    // Render preferred/nice-to-have skills
    const preferredBox = $(`#preferredSkills${suffix}`);
    if (preferredBox) {
      preferredBox.replaceChildren(...(j.preferred || []).map((s, i) => h("span", {
        class: "chip preferred",
        title: s.name,
      }, s.name, h("button", { class: "x", type: "button", "aria-label": `Remove ${s.name}`, text: "×", onclick: () => { j.preferred.splice(i, 1); renderJob(); } }))));
    }
    
    renderJobCompare();
    updateButtons();
  }

  // ---------- analysis ----------
  function setupAnalysis() {
    const slider = $("#hoursSlider");
    const value = $("#hoursValue");
    const pace = $("#studyPace");
    slider.addEventListener("input", () => {
      const h = Number(slider.value);
      value.textContent = h;
      const perDay = (h / 7).toFixed(1);
      pace.textContent = h <= 10 ? `Steady, about ${perDay} h a day` : h <= 20 ? `Focused, about ${perDay} h a day` : `Intensive, about ${perDay} h a day`;
    });
    $("#analyzeBtn").addEventListener("click", () => {
      if (!(state.profile || state.github) || !state.job) return;
      busy($("#analyzeBtn"), async () => {
        const profile = state.profile || { skills: [], years_experience: 0, seniority: "unknown", education: "", domains: [] };
        profile.years_experience = Number($("#pYears").value) || 0;
        profile.seniority = $("#pSeniority").value;
        profile.education = $("#pEducation").value;
        const data = await post("/api/analyze/", { json: {
          job: state.job, profile, github: state.github, verified: verifiedList(),
          hours_per_week: Number(slider.value),
          include_preferred: $("#includePreferred").checked,
        }});
        state.result = data;
        state.analysisId = `rm_${roadmapKey(data.job, data.roadmap)}`;
        renderResults(data);
        setStep(3);
      });
    });
  }

  function renderResults(data) {
    const { report, roadmap, job } = data;
    
    // Save results to session storage and redirect to results page
    sessionStorage.setItem('sm:analysisResults', JSON.stringify(data));
    window.location.href = '/result/';
  }

  // Expose renderResultsPage for the results sub-page
  function renderResultsPage(data) {
    const { report, roadmap, job } = data;
    const container = $("#resultsContainer");
    if (container) {
      container.replaceChildren(buildResultsSkeleton(report, roadmap, job));
      setupResultsActions(data);
    }
  }

  // Add to window.SM
  window.SM.renderResultsPage = renderResultsPage;

  function buildResultsSkeleton(report, roadmap, job) {
    const verified = store.get("verified", {}) || {};
    const score = Math.max(0, Math.min(100, Number(report.score) || 0));
    const circumference = 2 * Math.PI * 52;
    const targetOffset = circumference * (1 - score / 100);
    const jobLine = `${job.title || "Untitled role"}${job.company ? ` at ${job.company}` : ""}`;
    const allRows = [
      ...(report.required || []).map(r => ({ ...r, tag: "required" })),
      ...(report.preferred || []).map(r => ({ ...r, tag: "nice" })),
    ];
    const quickWins = report.quick_wins || [];
    const gaps = allRows.filter(r => r.status === "missing").length;

    const reduced = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    let firstView = false;
    try {
      firstView = !reduced && !sessionStorage.getItem("sm:fitSeen");
      if (firstView) sessionStorage.setItem("sm:fitSeen", "1");
    } catch { firstView = false; }

    const ticks = Array.from({ length: 12 }, (_, i) => {
      const angle = (i * 30 * Math.PI) / 180;
      return h("line", {
        x1: 60 + Math.cos(angle) * 55, y1: 60 + Math.sin(angle) * 55,
        x2: 60 + Math.cos(angle) * 58, y2: 60 + Math.sin(angle) * 58,
      });
    });

    const statusKind = r => verified[r.slug] ? "verified"
      : r.status === "matched" ? "claimed"
      : r.status === "partial" ? "partial" : "gap";
    const statusLabel = { verified: "VERIFIED", claimed: "CLAIMED", partial: "PARTIAL", gap: "GAP" };

    const evidenceText = r => {
      if (verified[r.slug]) return "Passed a timed, server-graded assessment.";
      if (r.status === "matched") return r.strength === "applied" ? "Used in work." : "Listed in your resume.";
      if (r.status === "partial") return r.via ? `${r.via} experience may transfer.` : "Related evidence only.";
      return "No supporting evidence yet.";
    };

    const skillRows = allRows.map((r, i) => {
      const kind = statusKind(r);
      const level = Math.max(0, Math.min(100, Number(r.your_level) || 0));
      const target = Math.max(0, Math.min(100, Number(r.required_level) || 0));
      return h("div", { class: `skill-line is-${kind}`, style: `--i:${i}` },
        h("div", { class: "skill-id" },
          h("div", { class: "skill-name-row" },
            h("b", { class: "skill-name", text: r.name }),
            h("span", { class: `skill-tag ${r.tag}`, text: r.tag === "nice" ? "nice" : "must" }),
          ),
          h("span", { class: "skill-evidence", text: evidenceText(r) }),
        ),
        h("div", { class: "skill-meter", role: "img", "aria-label": `${r.name}: ${level} of 100 evidenced${target ? `, target ${target}` : ""}` },
          h("div", { class: "skill-track" },
            h("i", { style: `width:${level}%` }),
            target > 0 ? h("b", { class: "skill-target", style: `left:${target}%`, title: `Target ${target}` }) : null,
          ),
          h("span", { class: "skill-level", text: String(level), "aria-hidden": "true" },
            h("small", { text: "/100" })),
        ),
        h("div", { class: "skill-stamp" }, statusStamp(kind, statusLabel[kind])),
      );
    });

    const shortLabel = { required: "Required", preferred: "Nice", experience: "Experience", domain: "Domain", education: "Education" };
    const subScores = (report.breakdown || []).map(b => {
      const pct = Math.round(Math.max(0, Math.min(1, Number(b.value) || 0)) * 100);
      return h("div", { class: "fit-sub" },
        h("span", { class: "fit-sub-label", text: shortLabel[b.key] || b.label }),
        h("div", { class: "fit-sub-track" }, h("i", { style: `width:${pct}%` })),
        h("b", { class: "fit-sub-value", text: `${pct}%` }),
      );
    });

    let crossCheck = null;
    const cc = report.cross_check;
    if (cc && ((cc.github_only || []).length || (cc.resume_only || []).length || (cc.confirmed || []).length)) {
      const names = list => {
        const clean = list.slice(0, 3);
        return clean.length > 1 ? `${clean.slice(0, -1).join(", ")} and ${clean[clean.length - 1]}` : clean[0];
      };
      let text, tone;
      if ((cc.github_only || []).length) {
        text = `Your public code adds evidence for ${names(cc.github_only)}. The parser under-credited you.`;
        tone = "verified";
      } else if ((cc.resume_only || []).length) {
        text = `Listed in your resume, but no public code backs up ${names(cc.resume_only)} yet.`;
        tone = "partial";
      } else {
        text = `Resume and public code agree on ${names(cc.confirmed)}.`;
        tone = "verified";
      }
      crossCheck = h("div", { class: `cross-check is-${tone}` },
        h("span", { class: "cross-check-label", text: "Evidence cross-check" }),
        h("p", { text }),
      );
    }

    const quickCards = quickWins.map((w, i) => {
      const cut = w.indexOf(".");
      const title = cut >= 0 ? w.slice(0, cut + 1) : w;
      const desc = cut >= 0 ? w.slice(cut + 1).trim() : "";
      return h("article", { class: "quick-card", style: `--i:${i}` },
        h("span", { class: "quick-num", text: String(i + 1).padStart(2, "0") }),
        h("div", { class: "quick-copy" },
          h("h4", { text: title }),
          desc ? h("p", { text: desc }) : null,
        ),
      );
    });

    const phaseHours = ph => Number(ph.hours) || (ph.steps || []).reduce((n, s) => n + (Number(s.hours) || 0), 0);
    const phaseWeeks = ph => {
      if (Array.isArray(ph.weeks) && ph.weeks.length >= 2) {
        return ph.weeks[0] === ph.weeks[1] ? `Week ${ph.weeks[0]}` : `Weeks ${ph.weeks[0]}\u2013${ph.weeks[1]}`;
      }
      const starts = (ph.steps || []).map(s => s.start_week || 1);
      const ends = (ph.steps || []).map(s => s.end_week || s.start_week || 1);
      const a = Math.min(...starts), b = Math.max(...ends);
      return a === b ? `Week ${a}` : `Weeks ${a}\u2013${b}`;
    };
    const phaseTitle = ph => ph.title.includes(":") ? ph.title.split(":").slice(1).join(":").trim() : ph.title;
    const stepMeta = st => {
      const weeks = st.start_week === st.end_week ? `Week ${st.start_week}` : `Weeks ${st.start_week}\u2013${st.end_week}`;
      const resources = (st.resources?.video || []).length + (st.resources?.content || []).length;
      return `${st.hours} h, ${weeks}${resources ? `, ${resources} resources` : ""}`;
    };

    const phaseItems = roadmap.phases.map((ph, pi) => {
      const steps = ph.steps || [];
      return h("details", { class: "phase-item", id: `phase-${pi + 1}`, open: pi === 0, style: `--i:${pi}` },
        h("summary", { class: "phase-summary" },
          h("span", { class: "phase-num", text: String(pi + 1) }),
          h("span", { class: "phase-info" },
            h("b", { text: phaseTitle(ph) }),
            h("small", { text: `${phaseWeeks(ph)}, ${phaseHours(ph)} hours, ${steps.length} step${steps.length === 1 ? "" : "s"}` }),
          ),
          h("span", { class: "phase-chev", "aria-hidden": "true" }),
        ),
        h("div", { class: "phase-body" },
          ...steps.map(st => h("div", { class: "plan-step" },
            h("span", { class: `plan-dot${st.priority === "preferred" ? " is-nice" : ""}`, "aria-hidden": "true" }),
            h("div", { class: "plan-main" },
              h("div", { class: "plan-title" }, h("b", { text: st.name }), st.priority === "preferred" ? h("span", { class: "skill-tag nice", text: "nice" }) : null),
              h("span", { class: "plan-meta", text: stepMeta(st) }),
            ),
            h("div", { class: "plan-side" },
              difficultyPill(st.difficulty),
              verifyControl(st.slug),
            ),
          )),
        ),
      );
    });

    const totalHours = Number(roadmap.total_hours) || roadmap.phases.reduce((n, ph) => n + phaseHours(ph), 0) || 1;
    const glanceRows = roadmap.phases.map((ph, pi) => {
      const share = Math.max(4, Math.round((phaseHours(ph) / totalHours) * 100));
      return h("a", { class: "glance-row", href: `#phase-${pi + 1}` },
        h("span", { class: "glance-name", text: phaseTitle(ph) }),
        h("span", { class: "glance-track" }, h("i", { style: `width:${share}%` })),
        h("span", { class: "glance-meta", text: `${(ph.steps || []).length} steps` }),
      );
    });

    const sheet = h("div", { class: `fit-page${firstView ? " motion-intro" : ""}` },
      h("header", { class: "fit-page-head" },
        h("div", null,
          h("div", { class: "page-eyebrow", text: "Analyzer" }),
          h("h1", { class: "results-title", text: "Your next move, made clearer." }),
          h("p", { class: "results-subtitle", text: jobLine }),
        ),
        h("span", { class: "fit-explain" }, h("span", { class: "fit-explain-dot", "aria-hidden": "true" }), "Explainable scoring"),
      ),
      h("div", { class: "fit-layout" },
        h("div", { class: "fit-main" },
          h("section", { class: "fit-hero", "aria-labelledby": "fitTitle" },
            h("div", { class: "fit-hero-grid" },
              h("div", { class: "fit-gauge", role: "img", "aria-label": `Fit score ${score} out of 100` },
                h("svg", { viewBox: "0 0 120 120", "aria-hidden": "true" },
                  h("circle", { class: "gauge-track", cx: "60", cy: "60", r: "52" }),
                  h("g", { class: "gauge-ticks" }, ...ticks),
                  h("circle", { class: "gauge-value", id: "fitRing", cx: "60", cy: "60", r: "52",
                    style: `stroke-dasharray:${circumference};stroke-dashoffset:${firstView ? circumference : targetOffset}` }),
                ),
                h("div", { class: "gauge-label" }, h("b", { text: String(score) }), h("span", { text: "fit score" })),
              ),
              h("div", { class: "fit-verdict" },
                h("div", null, statusStamp(score >= 70 ? "ready" : score >= 50 ? "partial" : "gap", report.verdict.label)),
                h("h2", { id: "fitTitle", text: jobLine }),
                h("p", { class: "fit-message", text: report.verdict.message }),
                h("div", { class: "fit-subs" }, ...subScores),
              ),
            ),
            (report.caps || []).length ? h("p", { class: "fit-cap", text: `Score capped: ${report.caps.join(" ")}` }) : null,
          ),
          h("section", { class: "fit-card" },
            h("div", { class: "fit-card-head" },
              h("h3", { text: "Skill by skill" }),
              h("span", { class: "fit-count", text: `${gaps} gap${gaps === 1 ? "" : "s"}, ${quickWins.length} quick win${quickWins.length === 1 ? "" : "s"}` }),
            ),
            h("p", { class: "fit-card-sub", text: "Your evidenced level against this role. The marker shows the level asked for." }),
            h("div", { class: "skill-list" }, ...skillRows),
            crossCheck,
          ),
          h("section", { class: "fit-card" },
            h("div", { class: "fit-card-head" },
              h("h3", { text: "Small changes, stronger evidence" }),
              h("span", { class: "fit-count", text: "Ordered by impact" }),
            ),
            quickCards.length ? h("div", { class: "quick-grid" }, ...quickCards)
              : h("p", { class: "fit-card-sub", text: "No quick wins identified." }),
            h("p", { class: "fit-note", text: "An estimate based on your resume, not a hiring decision." }),
          ),
          h("section", { class: "fit-card", id: "roadmap" },
            h("div", { class: "fit-card-head" },
              h("h3", { text: "Your learning roadmap" }),
              h("span", { class: "fit-count", text: `${roadmap.step_count} steps, ${roadmap.total_hours} hours, ${roadmap.total_weeks} weeks` }),
            ),
            h("div", { class: "phase-list" }, ...phaseItems),
            h("p", { class: "fit-note", text: "Prerequisites are respected. The full plan, resources, and progress live in TutMesh." }),
          ),
        ),
        h("aside", { class: "fit-rail" },
          h("div", { class: "rail-card" },
            h("h3", { text: "Make it official" }),
            h("p", { class: "rail-sub", text: "Save the report, print it, or open the full plan." }),
            h("button", { class: "btn primary", id: "openRoadmapBtn", text: "Open learning roadmap" }),
            h("button", { class: "btn", id: "saveHistoryBtn", text: "Save to history" }),
            h("button", { class: "btn", id: "exportPdfBtn", text: "Export PDF" }),
            h("button", { class: "btn", id: "printReportBtn", text: "Print report" }),
          ),
          h("div", { class: "rail-card" },
            h("div", { class: "rail-head" },
              h("h3", { text: "Roadmap at a glance" }),
              h("span", { class: "fit-count", text: `${roadmap.phases.length} phases` }),
            ),
            h("div", { class: "glance-list" }, ...glanceRows),
            h("p", { class: "rail-note", text: `${roadmap.total_weeks} weeks at ${roadmap.hours_per_week} h/week. Bars show share of learning hours.` }),
          ),
          h("div", { class: "rail-card rail-next" },
            h("h3", { text: "Not sure this is the right role?" }),
            h("p", { text: "Compare two or three adjacent roles using the same evidence." }),
            h("a", { class: "btn", href: "/app/", text: "Compare roles" }),
          ),
        ),
      ),
      h("p", { class: "fit-privacy", text: "Your resume and job data are processed in memory and never stored on our servers." }),
    );

    if (firstView) {
      requestAnimationFrame(() => requestAnimationFrame(() => {
        const ring = document.getElementById("fitRing");
        if (ring) ring.style.strokeDashoffset = String(targetOffset);
      }));
    }
    return sheet;
  }

  function setupResultsActions(data) {
    $("#openRoadmapBtn")?.addEventListener("click", () => {
      // Full-detail preview first (design 09); TutMesh hand-off lives there.
      window.location.href = "/roadmap/";
    });
    $$(".glance-row").forEach(row => row.addEventListener("click", () => {
      const target = document.querySelector(row.getAttribute("href"));
      if (target) target.open = true;
    }));
    window.addEventListener("beforeprint", () => {
      $$(".phase-item").forEach(item => { item.dataset.wasOpen = item.open ? "1" : "0"; item.open = true; });
    });
    window.addEventListener("afterprint", () => {
      $$(".phase-item").forEach(item => { item.open = item.dataset.wasOpen === "1"; });
    });
    $("#saveHistoryBtn")?.addEventListener("click", () => {
      const history = store.get("history", []);
      const entry = {
        id: state.analysisId,
        job: data.job,
        report: data.report,
        roadmap: data.roadmap,
        saved_at: new Date().toISOString(),
      };
      const idx = history.findIndex(h => h.id === entry.id);
      if (idx >= 0) history[idx] = entry; else history.unshift(entry);
      store.set("history", history.slice(0, 20));
      toast("Saved to history.");
    });
    $("#printReportBtn")?.addEventListener("click", printReport);
    $("#exportJsonBtn")?.addEventListener("click", () => {
      const doc = buildExport(data, state.analysisId);
      download(`skillmesh-roadmap-${slugify(data.job.title)}.json`, new Blob([JSON.stringify(doc, null, 2)], { type: "application/json" }));
    });
    $("#exportPdfBtn")?.addEventListener("click", () => {
      const doc = buildExport(data, state.analysisId);
      downloadRoadmapPdf(doc, `skillmesh-roadmap-${slugify(data.job.title)}.pdf`);
    });
  }

  function debounce(fn, ms) {
    let t;
    return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
  }

  // ---------- multi-job comparison ----------
  const MAX_COMPARE = 10;

  function jobSignature(j) {
    return `${(j.title || "").toLowerCase()}|${(j.company || "").toLowerCase()}|` +
      (j.required || []).map(s => s.slug).sort().join(",");
  }

  function renderJobCompare() {
    const list = state.jobsList;
    const count = $("#jobCompareCount");
    if (count) count.textContent = `${list.length} of ${MAX_COMPARE}`;
    const box = $("#jobList");
    if (box) {
      box.replaceChildren(...list.map((j, i) => h("div", { class: "job-list-row" },
        h("span", { class: "job-list-name", text: j.title || "Untitled job" }),
        j.company ? h("span", { class: "job-list-company", text: j.company }) : null,
        h("button", {
          class: "x", type: "button", "aria-label": `Remove ${j.title || "job"}`, text: "×",
          onclick: () => { list.splice(i, 1); renderJobCompare(); },
        }),
      )));
      if (!list.length) {
        box.append(h("p", { class: "hint", style: "margin:0", text: "No jobs added yet. Parse a posting, then add it here." }));
      }
    }
    const add = $("#addJobBtn");
    if (add) add.disabled = !state.job || list.length >= MAX_COMPARE;
    const multi = $("#multiAnalyzeBtn");
    if (multi) {
      const hasProfile = !!(state.profile || state.github);
      multi.disabled = list.length < 2 || !hasProfile;
      multi.textContent = list.length >= 2 ? `Compare ${list.length} jobs` : "Compare jobs";
      multi.title = !hasProfile
        ? "Upload a resume or analyze GitHub first."
        : list.length < 2 ? "Add at least two jobs to compare." : "";
    }
  }

  function setupMultiJob() {
    renderJobCompare();
    $("#addJobBtn")?.addEventListener("click", () => {
      if (!state.job || state.jobsList.length >= MAX_COMPARE) return;
      const sig = jobSignature(state.job);
      if (state.jobsList.some(j => jobSignature(j) === sig)) {
        toast("That job is already in the list.");
        return;
      }
      state.jobsList.push(JSON.parse(JSON.stringify(state.job)));
      renderJobCompare();
    });
    $("#multiAnalyzeBtn")?.addEventListener("click", () => {
      if (!(state.profile || state.github)) {
        toast("Upload a resume or analyze GitHub first.", true);
        return;
      }
      if (state.jobsList.length < 2) {
        toast("Add at least two jobs to compare.", true);
        return;
      }
      busy($("#multiAnalyzeBtn"), async () => {
        const profile = state.profile || { skills: [], years_experience: 0, seniority: "unknown", education: "", domains: [] };
        profile.years_experience = Number($("#pYears").value) || 0;
        profile.seniority = $("#pSeniority").value;
        profile.education = $("#pEducation").value;
        const data = await post("/api/analyze/multi/", { json: {
          jobs: state.jobsList,
          profile,
          verified: verifiedList(),
          hours_per_week: Number($("#hoursSlider").value),
          include_preferred: $("#includePreferred").checked,
        }});
        sessionStorage.setItem("sm:multiResults", JSON.stringify(data));
        window.location.href = "/result/?multi=1";
      });
    });
  }

  function renderMultiResultsPage(data) {
    const container = $("#resultsContainer");
    if (!container) return;
    const { job_count, average_score, demand, roadmap } = data;
    const circumference = 2 * Math.PI * 52;
    const offset = circumference * (1 - average_score / 100);
    const steps = roadmap.phases.flatMap(p => p.steps).slice(0, 6);

    container.replaceChildren(
      h("div", { class: "results-container" },
        h("div", { class: "results-header" },
          h("div", null,
            h("div", { class: "page-eyebrow", text: "Market view" }),
            h("h1", { class: "results-title", text: "Where the market points" }),
            h("p", { class: "results-subtitle", text: `${job_count} postings, average fit ${average_score}/100` }),
          ),
        ),
        h("div", { class: "result-hero" },
          h("div", { class: "score-circle" },
            h("svg", { viewBox: "0 0 120 120" },
              h("circle", { class: "score-circle-bg", cx: "60", cy: "60", r: "52" }),
              h("circle", { class: "score-circle-fg", cx: "60", cy: "60", r: "52", style: `stroke-dasharray: ${circumference}; stroke-dashoffset: ${offset}` }),
            ),
            h("div", { class: "score-label" },
              h("b", { text: String(Math.round(average_score)) }),
              h("small", { text: "average fit" }),
            ),
          ),
          h("div", { class: "verdict-info" },
            h("span", { class: "verdict-pill v-competitive", text: `${job_count} postings compared` }),
            h("h2", { class: "verdict-title", text: "Demand first, points per hour second" }),
            h("p", { class: "verdict-message", text: "Skills are ordered by how many postings ask for them, then by the fit points each closes per learning hour." }),
          ),
        ),
        h("section", { class: "card", style: "margin-top:24px" },
          h("h3", { style: "margin:0 0 14px;font-size:1.1rem", text: "Skill demand" }),
          ...demand.slice(0, 12).map(d => h("div", { class: "demand-row" },
            h("div", { class: "demand-name", text: d.name }),
            h("div", { class: "demand-track" },
              h("div", { class: "demand-fill" + (d.has ? " has" : ""), style: `width:${Math.max(4, Math.round(d.demand * 100))}%` })),
            h("div", { class: "demand-meta", text: `${d.asked_in} of ${d.jobs_total} jobs` }),
            statusStamp(d.has ? "claimed" : "gap", d.has ? "CLAIMED" : "GAP"),
          )),
        ),
        h("section", { class: "card", style: "margin-top:20px" },
          h("h3", { style: "margin:0 0 14px;font-size:1.1rem", text: "Fastest points to close" }),
          h("div", { class: "roadmap-stats" },
            ...steps.map((st, i) => h("div", { class: "roadmap-stat-card" },
              h("div", { class: "roadmap-stat-number", text: String(i + 1).padStart(2, "0") }),
              h("div", { class: "roadmap-stat-content" },
                h("div", { class: "roadmap-stat-head" },
                  h("div", { class: "roadmap-stat-title", text: st.name }),
                  difficultyPill(st.difficulty),
                ),
                h("div", { class: "roadmap-stat-meta" },
                  h("span", { text: `${st.hours} h` }),
                  h("span", { text: `${st.asked_in || 0}/${st.jobs_total || job_count} jobs` })),
                st.score_gain ? h("div", { class: "roadmap-stat-gain", text: `+${st.score_gain} pts, ${st.gain_per_hour}/h` }) : null,
                  verifyControl(st.slug),
              ),
            )),
          ),
        ),
        h("div", { class: "roadmap-actions", style: "margin-top:20px" },
          h("button", { class: "btn", id: "printReportBtn", text: "Print report" }),
          h("button", { class: "btn primary", text: "Back to analyzer", onclick: () => { window.location.href = "/app/"; } }),
        ),
        h("p", { class: "hint", style: "text-align:center;margin-top:20px;font-size:.85rem", text: "Your documents stay in memory; only public data is stored on the server." }),
      ),
    );
    $("#printReportBtn")?.addEventListener("click", printReport);
  }

  /* Live resource discovery, after the score is already on screen. */
  async function enrichResults(data) {
    const steps = (data.roadmap && data.roadmap.phases || []).flatMap(p => p.steps || []);
    if (!steps.length) return;
    try {
      const res = await post("/api/analyze/enrich/", {
        json: { steps: steps.map(s => ({ slug: s.slug, name: s.name })) },
      });
      const map = (res && res.resources) || {};
      steps.forEach(s => { if (map[s.slug]) s.resources = map[s.slug]; });
    } catch (e) {
      /* keep the cache/search-link fallback already rendered */
    }
  }

  window.SM.enrichResults = enrichResults;

  window.SM.renderMultiResults = renderMultiResultsPage;

  // ---------- init ----------
  document.addEventListener("DOMContentLoaded", () => {
    // Only run analyzer setup if we're on the analyzer page
    if ($("#resumeDrop") || $("#jobUrlForm")) {
      setupResume();
      setupGithub();
      setupJob();
      setupAnalysis();
      setupMultiJob();
      loadHealth();
      loadGithubStatus();
      restoreDraft();
      updateButtons();
    }
  });
})();
