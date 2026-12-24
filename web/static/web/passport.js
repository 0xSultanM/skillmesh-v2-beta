/* Proof-link dashboard. Depends on common.js (window.SM). */
(() => {
  "use strict";
  const { $, h, store, post, toast } = window.SM;
  const form = $("#passportForm");
  if (!form) return;
  let current = null;

  function token() {
    let t = store.get("quizToken");
    if (!t || typeof t !== "string" || t.length < 16) {
      t = window.crypto && crypto.randomUUID
        ? crypto.randomUUID()
        : String(Date.now()) + Math.random().toString(36).slice(2);
      store.set("quizToken", t);
    }
    return t;
  }

  function progressFromForm() {
    if (!$("#ppPublishProgress").checked) return {};
    const milestones = $("#ppMilestones").value.split("\n").map(line => line.trim()).filter(Boolean).map(line => {
      const done = /^\[x\]\s*/i.test(line);
      return { label: line.replace(/^\[x\]\s*/i, "").replace(/^\[ \]\s*/, "").trim(), done };
    }).filter(m => m.label).slice(0, 12);
    return {
      target_role: $("#ppTargetRole").value.trim(),
      hours_done: Number($("#ppHoursDone").value) || 0,
      hours_total: Number($("#ppHoursTotal").value) || 0,
      streak_days: Number($("#ppStreak").value) || 0,
      milestones,
    };
  }

  function fillProgress(progress) {
    const p = progress || {};
    const published = !!(p.target_role || p.hours_total || (p.milestones && p.milestones.length));
    $("#ppPublishProgress").checked = published;
    $("#ppTargetRole").value = p.target_role || "";
    $("#ppHoursDone").value = p.hours_done || "";
    $("#ppHoursTotal").value = p.hours_total || "";
    $("#ppStreak").value = p.streak_days || "";
    $("#ppMilestones").value = (p.milestones || []).map(m => `${m.done ? "[x]" : "[ ]"} ${m.label}`).join("\n");
  }

  function showPassport(p) {
    current = p;
    $("#ppDiscoverable").checked = !!p.discoverable;
    fillProgress(p.progress);
    $("#ppUrl").textContent = new URL(p.url, window.location.origin).href;
    $("#ppOpen").href = p.url;
    $("#passportResult").hidden = false;
    $("#ppSubmit").textContent = "Update my proof link";
    $("#passportTitle").textContent = "Your passport is live";
    const count = p.skills.length;
    $("#passportSub").textContent =
      `${count} verified skill${count === 1 ? "" : "s"}, updated ${new Date(p.updated_at).toLocaleDateString()}`;
    if (p.display_name) $("#ppName").value = p.display_name;
    if (p.headline) $("#ppHeadline").value = p.headline;
    $("#ppStatus").textContent = p.display_name
      ? "Your name and headline are public on the proof page."
      : "No name is shown — the page is anonymous.";
    loadRequests();
  }

  function requestRow(r) {
    const stampClass = r.status === "accepted" ? "stamp-verified" : r.status === "declined" ? "stamp-gap" : "stamp-claimed";
    const row = h("div", { class: "rec-request" },
      h("div", { style: "display:flex;justify-content:space-between;gap:12px;align-items:baseline;flex-wrap:wrap" },
        h("strong", { text: r.company }),
        h("span", { class: `stamp ${stampClass}`, text: r.status.toUpperCase() })),
      h("blockquote", { class: "rec-quote", text: r.message }),
    );
    if (r.status === "pending") {
      const input = h("input", { type: "text", maxlength: "200", placeholder: "Email or profile link", "aria-label": "Contact to share with this recruiter" });
      const accept = h("button", { class: "btn btn-primary btn-sm", type: "button", text: "Accept and share contact" });
      const decline = h("button", { class: "btn btn-secondary btn-sm", type: "button", text: "Decline" });
      accept.addEventListener("click", () => respond(r.id, "accept", input));
      decline.addEventListener("click", () => respond(r.id, "decline", input));
      row.append(h("div", { class: "field", style: "margin:8px 0 6px" }, input),
        h("div", { class: "cta-row", style: "margin-top:0" }, accept, decline));
    } else if (r.status === "accepted") {
      row.append(h("p", { class: "form-note", text: "Accepted. The recruiter can see the contact you shared for this request." }));
    } else {
      row.append(h("p", { class: "form-note", text: "Declined. Your name and contact stay hidden." }));
    }
    return row;
  }

  async function respond(id, action, input) {
    const contact = input ? input.value.trim() : "";
    if (action === "accept" && contact.length < 5) {
      toast("Add an email or profile link before accepting.", true);
      return;
    }
    try {
      await post("/api/passport/requests/respond/", { json: { token: token(), id, action, contact } });
      toast(action === "accept" ? "Contact shared with this recruiter." : "Request declined.");
      loadRequests();
    } catch (err) {
      toast(err.message || "Could not update the request.", true);
    }
  }

  async function loadRequests() {
    const box = $("#ppRequests"), list = $("#ppRequestsList");
    if (!box || !list) return;
    if (!current) { box.hidden = true; return; }
    try {
      const data = await post("/api/passport/requests/", { json: { token: token() } });
      const rows = data.requests || [];
      box.hidden = false;
      list.replaceChildren(...(rows.length ? rows.map(requestRow)
        : [h("p", { class: "form-note", text: "No recruiter requests yet." })]));
    } catch (e) { box.hidden = true; }
  }

  async function refresh() {
    try {
      const res = await fetch(`/api/passport/lookup/?token=${encodeURIComponent(token())}`);
      const data = await res.json();
      if (data.passport) showPassport(data.passport);
    } catch (e) { /* offline: creation still works */ }
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = $("#ppSubmit");
    btn.disabled = true;
    btn.classList.add("loading");
    try {
      const res = await post("/api/passport/create/", {
        json: {
          token: token(),
          display_name: $("#ppName").value.trim(),
          headline: $("#ppHeadline").value.trim(),
          progress: progressFromForm(),
        },
      });
      showPassport(res);
      toast("Proof link ready.");
    } catch (err) {
      toast(err.message || "Could not create the proof link.", true);
    } finally {
      btn.disabled = false;
      btn.classList.remove("loading");
    }
  });

  $("#ppCopy")?.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("#ppUrl").textContent);
      toast("Link copied.");
    } catch (e) {
      toast("Copy failed — select the link manually.", true);
    }
  });

  $("#ppRevoke")?.addEventListener("click", async () => {
    if (!window.confirm("Revoke this proof link? The page will stop working immediately.")) return;
    try {
      const id = $("#ppOpen").getAttribute("href").split("/").filter(Boolean).pop();
      await post(`/api/passport/${encodeURIComponent(id)}/revoke/`, { json: { token: token() } });
      $("#passportResult").hidden = true;
      $("#ppRequests").hidden = true;
      current = null;
      $("#passportTitle").textContent = "Create or update your passport";
      $("#passportSub").textContent = "The previous link was revoked.";
      toast("Link revoked.");
    } catch (err) {
      toast(err.message || "Could not revoke the link.", true);
    }
  });

  $("#ppDiscoverable")?.addEventListener("change", async (e) => {
    if (!current) {
      e.target.checked = false;
      toast("Create your proof link first.", true);
      return;
    }
    try {
      const res = await post("/api/passport/discoverable/", {
        json: { token: token(), discoverable: e.target.checked },
      });
      current.discoverable = !!res.discoverable;
      toast(res.discoverable ? "Listed in blind screening." : "Removed from blind screening.");
    } catch (err) {
      e.target.checked = !e.target.checked;
      toast(err.message || "Could not update blind screening.", true);
    }
  });

  refresh();
})();
