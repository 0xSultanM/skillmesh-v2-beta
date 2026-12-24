/* Skill verification quiz. Depends on common.js (window.SM). */
(() => {
  "use strict";
  const { $, h, store, post, toast } = window.SM;
  const app = $("#quizApp");
  if (!app) return;

  const slug = app.dataset.slug;
  const name = app.dataset.name || slug;
  const TOKEN_KEY = "quizToken";
  let timer = null;

  function token() {
    let t = store.get(TOKEN_KEY);
    if (!t || typeof t !== "string" || t.length < 16) {
      t = window.crypto && crypto.randomUUID
        ? crypto.randomUUID()
        : String(Date.now()) + Math.random().toString(36).slice(2);
      store.set(TOKEN_KEY, t);
    }
    return t;
  }

  function verifiedMap() { return store.get("verified", {}); }

  function markVerified(level) {
    const map = verifiedMap();
    map[slug] = { level: level || 70, at: new Date().toISOString() };
    store.set("verified", map);
  }

  function stopTimer() {
    if (timer) { clearInterval(timer); timer = null; }
  }

  function backActions() {
    return h("div", { class: "quiz-actions" },
      h("a", { class: "btn", href: "/app/", text: "Back to the analyzer" }),
    );
  }

  function countdownButton(label, seconds, onReady) {
    const value = h("b", { class: "quiz-countdown" });
    const btn = h("button", { class: "btn primary", type: "button", text: label, disabled: true });
    let left = Math.max(0, Math.round(seconds));
    const paint = () => {
      value.textContent = left > 0 ? `${left}s` : "ready";
      btn.disabled = left > 0;
    };
    paint();
    stopTimer();
    timer = setInterval(() => {
      left -= 1;
      paint();
      if (left <= 0) {
        stopTimer();
        btn.onclick = onReady;
      }
    }, 1000);
    return h("div", null, h("p", { class: "quiz-sub", text: "A fresh attempt opens in " }, value), btn);
  }

  function renderUnavailable(message) {
    stopTimer();
    app.replaceChildren(
      h("div", { class: "quiz-result" },
        h("h1", { class: "quiz-title", text: `Verify ${name}` }),
        h("p", { class: "quiz-sub", text: message || "No question bank is available for this skill yet." }),
        backActions(),
      ),
    );
  }

  function renderPassed(res) {
    stopTimer();
    app.replaceChildren(
      h("div", { class: "quiz-result" },
        h("span", { class: "stamp-verified-badge", text: "VERIFIED" }),
        h("h1", { class: "quiz-title", text: `${name} verified at 70+` }),
        h("p", { class: "quiz-sub", text: `Score ${res.score}% · pass mark 70%. This now counts as evidence in your fit score.` }),
        h("p", { class: "quiz-note", text: "Passed assessments are merged into every analysis as a verified source, and appear as brass stamps on your roadmap cards." }),
        h("div", { class: "quiz-actions" },
          h("a", { class: "btn primary", href: "/app/", text: "Analyze with this evidence" }),
          h("a", { class: "btn", href: "/passport/", text: "Create my proof link" }),
        ),
      ),
    );
  }

  function renderCooldown(seconds) {
    app.replaceChildren(
      h("div", { class: "quiz-result" },
        h("h1", { class: "quiz-title", text: "One moment — a short cooldown is active" }),
        h("p", { class: "quiz-sub", text: `Your last attempt on ${name} did not pass. The cooldown protects the question bank from brute force; a fresh set of questions opens shortly.` }),
        countdownButton("Try again", seconds, init),
        backActions(),
      ),
    );
  }

  function renderFailed(res) {
    app.replaceChildren(
      h("div", { class: "quiz-result" },
        h("h1", { class: "quiz-title", text: "Not verified yet" }),
        h("p", { class: "quiz-sub", text: `Score ${res.score}% · pass mark is 70%. Review the misses below, then try a new set.` }),
        res.missed && res.missed.length
          ? h("div", { class: "quiz-missed" },
              h("h2", { class: "quiz-missed-title", text: "Review these" }),
              h("ul", null, ...res.missed.map(m => h("li", null,
                h("strong", { text: m.prompt }),
                m.explanation ? h("div", { class: "quiz-expl", text: m.explanation }) : null,
              ))),
            )
          : null,
        countdownButton("Try a new set", res.retry_after || 60, init),
        backActions(),
      ),
    );
  }

  function renderQuiz(data) {
    stopTimer();
    const form = h("form", { class: "quiz-form" },
      h("div", { class: "quiz-head" },
        h("h1", { class: "quiz-title", text: `Verify ${data.skill.name}` }),
        h("p", { class: "quiz-sub", text: `${data.questions.length} questions · pass mark ${data.pass_mark}% · graded on the server, answers never leave it` }),
      ),
      ...data.questions.map((q, i) => {
        const groupId = `qg-${q.id}`;
        return h("div", { class: "quiz-q", role: "group", "aria-labelledby": groupId },
          h("h3", { class: "quiz-prompt", id: groupId, text: `${i + 1}. ${q.prompt}` }),
          ...q.choices.map((choice, ci) => h("label", { class: "quiz-choice" },
            h("input", { type: "radio", name: `q-${q.id}`, value: String(ci), required: true }),
            h("span", { text: choice }),
          )),
        );
      }),
      h("div", { class: "quiz-actions" },
        h("button", { class: "btn primary", type: "submit", text: "Submit answers" }),
        h("a", { class: "btn", href: "/app/", text: "Back to the analyzer" }),
      ),
    );
    app.replaceChildren(form);

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const answers = data.questions.map(q => {
        const sel = form.querySelector(`input[name="q-${q.id}"]:checked`);
        return sel ? { id: q.id, choice: Number(sel.value) } : null;
      }).filter(Boolean);
      if (answers.length < data.questions.length) {
        toast("Answer every question first.", true);
        return;
      }
      const btn = form.querySelector("button[type=submit]");
      btn.disabled = true;
      btn.classList.add("loading");
      try {
        const res = await post(`/api/quiz/${encodeURIComponent(slug)}/submit/`, {
          json: { token: token(), answers },
        });
        if (res && res.cooldown) {
          renderCooldown(res.retry_after || 60);
        } else if (res && (res.passed || res.already_verified)) {
          markVerified(res.verified_level || 70);
          renderPassed(res);
        } else {
          renderFailed(res);
        }
      } catch (err) {
        toast(err.message || "Could not grade the quiz.", true);
      } finally {
        btn.disabled = false;
        btn.classList.remove("loading");
      }
    });
  }

  async function init() {
    try {
      const statusRes = await fetch(`/api/quiz/${encodeURIComponent(slug)}/status/?token=${encodeURIComponent(token())}`);
      const status = await statusRes.json();
      if (status && status.verified) {
        markVerified(status.verified_level || 70);
        renderPassed({ score: status.score || 100 });
        return;
      }
    } catch (e) { /* fall through to a fresh attempt */ }

    try {
      const res = await fetch(`/api/quiz/${encodeURIComponent(slug)}/?token=${encodeURIComponent(token())}`);
      const data = await res.json();
      if (!res.ok || data.error) {
        renderUnavailable(data.error && data.error.message);
        return;
      }
      if (data.cooldown) {
        renderCooldown(data.retry_after || 60);
        return;
      }
      renderQuiz(data);
    } catch (e) {
      renderUnavailable("Could not load the quiz. Check your connection and try again.");
    }
  }

  init();
})();
