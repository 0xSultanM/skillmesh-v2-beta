"""Render check for the multi-job UI (Playwright).

Loads the captured /api/analyze/multi/ payload, puts it in sessionStorage,
opens /result/?multi=1, and screenshots it; also screenshots the compare
block on /app/.
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
PAYLOAD = Path(r"C:\Users\smpri\AppData\Local\Temp\opencode\multi-res.json")
OUT = Path(__file__).resolve().parent / "shots"
OUT.mkdir(exist_ok=True)

data = json.loads(PAYLOAD.read_text(encoding="utf-8"))

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text[:160]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:160]))

    page.goto(BASE + "/app/", wait_until="networkidle")
    page.evaluate("d => sessionStorage.setItem('sm:multiResults', JSON.stringify(d))", data)
    page.goto(BASE + "/result/?multi=1", wait_until="networkidle")
    page.wait_for_timeout(600)
    page.screenshot(path=str(OUT / "multi-results.png"), full_page=True)
    demand_rows = page.eval_on_selector_all(".demand-row", "els => els.length")
    step_cards = page.eval_on_selector_all(".roadmap-stat-card", "els => els.length")
    print("demand rows:", demand_rows, "| step cards:", step_cards, "| console errors:", errors)

    page.goto(BASE + "/app/", wait_until="networkidle")
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.screenshot(path=str(OUT / "app-compare.png"), full_page=False)
    print("compare block present:", page.locator("#jobCompare").count() == 1,
          "| add disabled:", page.locator("#addJobBtn").is_disabled())
    browser.close()

    if errors:
        raise SystemExit(1)
