import json, os
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

PAYLOAD = json.loads(Path(r"C:\Users\smpri\AppData\Local\Temp\opencode\pr-res.json").read_text(encoding="utf-8"))
OUT = Path("reference/audit/design-compare")
OUT.mkdir(parents=True, exist_ok=True)

def export_doc():
    r = PAYLOAD
    steps = [s for p in r["roadmap"]["phases"] for s in p["steps"]]
    progress = {"steps": {steps[0]["slug"]: True, steps[1]["slug"]: True} if len(steps) > 1 else {},
                "resources": {}, "topics": {}, "notes": {}, "time": {}}
    return {
        "format": "skillmesh.roadmap", "version": 1, "id": "rm_design_compare",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "job": {"title": r["job"]["title"], "company": r["job"]["company"], "seniority": r["job"]["seniority"]},
        "summary": {"score": r["report"]["score"], "verdict": r["report"]["verdict"]["label"],
                    "readiness": r["report"].get("readiness", 0),
                    "critical_gaps": r["report"].get("critical_gaps", [])},
        "roadmap": r["roadmap"], "progress": progress,
    }

doc = export_doc()
tm = {"roadmaps": {doc["id"]: doc}, "order": [doc["id"]]}
history = [{"id": "rm_design_compare", "job": PAYLOAD["job"], "report": PAYLOAD["report"],
            "roadmap": PAYLOAD["roadmap"], "saved_at": datetime.now(timezone.utc).isoformat()}]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1, color_scheme="light")
    pg = ctx.new_page()

    pg.goto("http://127.0.0.1:8000/app/", wait_until="networkidle")
    pg.screenshot(path=str(OUT / "cur-01-app-empty.png"), full_page=True)
    pg.click('[data-job-mode="paste"]')
    pg.screenshot(path=str(OUT / "cur-04-app-paste.png"), full_page=True)
    pg.click('[data-job-mode="screenshot"]')
    pg.screenshot(path=str(OUT / "cur-05-app-screenshot.png"), full_page=True)
    pg.click('[data-profile-mode="github"]')
    pg.screenshot(path=str(OUT / "cur-06-app-github.png"), full_page=True)

    # results
    pg.goto("http://127.0.0.1:8000/app/", wait_until="networkidle")
    pg.evaluate("d => sessionStorage.setItem('sm:analysisResults', JSON.stringify(d))", PAYLOAD)
    pg.goto("http://127.0.0.1:8000/result/", wait_until="domcontentloaded")
    pg.wait_for_selector(".results-container", timeout=15000)
    pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / "cur-08-result.png"), full_page=True)

    # expanded roadmap (design 09)
    pg.goto("http://127.0.0.1:8000/roadmap/", wait_until="domcontentloaded")
    pg.wait_for_selector(".rm-card", timeout=15000)
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / "cur-09-roadmap.png"), full_page=True)

    # privacy
    pg.goto("http://127.0.0.1:8000/privacy/", wait_until="networkidle")
    pg.screenshot(path=str(OUT / "cur-02-privacy.png"), full_page=True)

    # history empty + saved
    pg.goto("http://127.0.0.1:8000/app/", wait_until="networkidle")
    pg.evaluate("() => localStorage.removeItem('sm:history')")
    pg.goto("http://127.0.0.1:8000/history/", wait_until="networkidle")
    pg.screenshot(path=str(OUT / "cur-10-history-empty.png"), full_page=True)
    pg.evaluate("h => localStorage.setItem('sm:history', JSON.stringify(h))", history)
    pg.reload(wait_until="networkidle")
    pg.screenshot(path=str(OUT / "cur-11-history-saved.png"), full_page=True)

    # tutmesh empty + seeded
    pg.goto("http://127.0.0.1:8000/app/", wait_until="networkidle")
    pg.evaluate("() => localStorage.removeItem('sm:tutmesh')")
    pg.goto("http://127.0.0.1:8000/tutmesh/", wait_until="networkidle")
    pg.screenshot(path=str(OUT / "cur-12-tutmesh-empty.png"), full_page=True)
    pg.evaluate("t => localStorage.setItem('sm:tutmesh', JSON.stringify(t))", tm)
    pg.reload(wait_until="networkidle")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / "cur-15-tutmesh.png"), full_page=True)

    b.close()
print("captured to", OUT)
