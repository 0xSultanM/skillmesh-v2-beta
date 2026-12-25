"""End-to-end check for the passport UI (Playwright + local DB seeding)."""
import hashlib
import os
import sys

import django
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "skillmesh.settings")
django.setup()

from analyzer.models import QuizAttempt  # noqa: E402
from taxonomy.models import Skill  # noqa: E402

TOKEN = "ui-passport-token-12345"
th = hashlib.sha256(TOKEN.encode()).hexdigest()

for slug, score in (("python", 100), ("docker", 80)):
    QuizAttempt.objects.get_or_create(
        skill=Skill.objects.get(slug=slug), token_hash=th,
        defaults={"score": score, "passed": True},
    )

BASE = "http://127.0.0.1:8000"
OUT = os.path.join(os.path.dirname(__file__), "shots")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text[:160]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:160]))

    page.goto(BASE + "/app/", wait_until="networkidle")
    page.evaluate("t => localStorage.setItem('sm:quizToken', JSON.stringify(t))", TOKEN)
    page.goto(BASE + "/passport/", wait_until="networkidle")
    page.screenshot(path=os.path.join(OUT, "passport-create.png"), full_page=True)

    page.fill("#ppName", "Sultan M.")
    page.fill("#ppHeadline", "Backend engineer, learning in public")
    page.click("#ppSubmit")
    page.wait_for_selector("#passportResult:not([hidden])", timeout=15000)
    url = page.locator("#ppUrl").inner_text()
    print("proof url:", url)
    page.screenshot(path=os.path.join(OUT, "passport-live.png"), full_page=True)

    page.goto(url, wait_until="networkidle")
    page.screenshot(path=os.path.join(OUT, "passport-public.png"), full_page=True)
    body = page.content()
    print("public page has VERIFIED:", "VERIFIED" in body,
          "| name:", "Sultan M." in body,
          "| noindex:", "noindex" in body,
          "| console errors:", errors)

    browser.close()
    if errors or "VERIFIED" not in body:
        raise SystemExit(1)
