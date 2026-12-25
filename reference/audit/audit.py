"""Mobile/desktop audit for the SkillMesh site (Playwright).

Checks each route for console errors, horizontal overflow, and captures
full-page screenshots at a phone viewport (and the homepage in dark mode).

Run:  .\\.venv\\Scripts\\python.exe ..\\..\\reference\\audit\\audit.py
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
ROUTES = [
    ("home", "/"),
    ("product", "/product/"),
    ("pricing", "/pricing/"),
    ("verification", "/verification/"),
    ("about", "/about/"),
    ("terms", "/terms/"),
    ("method", "/method/"),
    ("recruiter-login", "/recruiter/login/"),
    ("recruiter", "/recruiter/"),
    ("app", "/app/"),
    ("roadmap", "/roadmap/"),
    ("result", "/result/"),
    ("quiz", "/quiz/python/"),
    ("passport", "/passport/"),
    ("screening", "/screening/"),
    ("tutmesh", "/tutmesh/"),
    ("history", "/history/"),
    ("docs", "/docs/"),
]
OUT = Path(__file__).resolve().parent / "shots"
OUT.mkdir(exist_ok=True)
MOBILE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=2,
              is_mobile=True, has_touch=True)

# Minimal analysis payload so /roadmap/ renders without a live analyzer run.
ROADMAP_SEED = {
    "job": {"title": "Backend Engineer", "company": "Acme", "seniority": "mid"},
    "report": {
        "score": 42,
        "verdict": {"key": "not_yet", "label": "Not yet",
                    "message": "There are significant gaps. The roadmap below shows the fastest path."},
        "caps": [], "readiness": 0,
        "breakdown": [
            {"label": "Required skills", "points": 16.5, "weight": 0.55},
            {"label": "Nice-to-have skills", "points": 0, "weight": 0.15},
            {"label": "Experience level", "points": 10, "weight": 0.15},
            {"label": "Domain relevance", "points": 10, "weight": 0.10},
            {"label": "Education", "points": 5, "weight": 0.05},
        ],
        "quick_wins": ["Highlight your MySQL experience; it transfers to PostgreSQL and SQL."],
        "required": [
            {"slug": "linux", "name": "Linux", "status": "partial", "via": "Unix", "your_level": 45},
            {"slug": "sql", "name": "SQL", "status": "matched", "strength": "listed", "your_level": 100},
        ],
        "preferred": [
            {"slug": "docker", "name": "Docker", "status": "missing", "your_level": 0},
        ],
    },
    "roadmap": {
        "step_count": 2, "total_hours": 10, "total_weeks": 4, "hours_per_week": 8,
        "phases": [{
            "key": "foundation", "title": "Phase 1: Foundations",
            "description": "Prerequisites the job skills build on.",
            "steps": [
                {"slug": "linux", "name": "Linux", "priority": "foundation",
                 "reason": "Foundation for Docker", "hours": 6, "start_week": 1, "end_week": 2,
                 "difficulty": "medium", "project": "Containerise one of your projects.",
                 "resources": {
                     "video": [{"title": "Linux full course", "url": "https://example.com/video"}],
                     "content": [],
                     "topics": {"courses": [{"title": "Linux", "provider": "LearnQuest"}],
                                "topics": [{"name": "Shell basics",
                                            "sources": [{"course": "Linux", "url": "https://example.com/c"}]}]}}},
                {"slug": "sql", "name": "SQL", "priority": "required",
                 "reason": "Core query skill", "hours": 4, "start_week": 2, "end_week": 4,
                 "difficulty": "easy", "project": "Design a schema and write 10 queries.",
                 "resources": {"video": [], "content": [], "topics": None}},
            ],
        }],
    },
}

results = []
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(**MOBILE, color_scheme="light")
    page = ctx.new_page()

    errors = []
    page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))

    for name, route in ROUTES:
        errors.clear()
        if route in ("/roadmap/", "/result/"):
            page.goto(BASE + "/app/", wait_until="networkidle", timeout=45000)
            page.evaluate("d => sessionStorage.setItem('sm:analysisResults', JSON.stringify(d))", ROADMAP_SEED)
        page.goto(BASE + route, wait_until="networkidle", timeout=45000)
        overflow = page.evaluate(
            "() => ({ scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth })"
        )
        over = overflow["scroll"] - overflow["client"]
        page.screenshot(path=str(OUT / f"mobile-{name}.png"), full_page=True)
        results.append({
            "route": route,
            "console_errors": list(errors),
            "horizontal_overflow_px": over,
        })
        print(f"{route:16} overflow={over:>3}px  console_errors={len(errors)}")

    # homepage in dark mode
    ctx2 = browser.new_context(**MOBILE, color_scheme="dark")
    page2 = ctx2.new_page()
    page2.goto(BASE + "/", wait_until="networkidle", timeout=45000)
    page2.screenshot(path=str(OUT / "mobile-home-dark.png"), full_page=True)

    browser.close()

(OUT.parent / "report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
bad = [r for r in results if r["console_errors"] or r["horizontal_overflow_px"] > 1]
print("\nclean routes:", len(results) - len(bad), "/", len(results))
sys.exit(1 if bad else 0)
