"""End-to-end check for the quiz UI (Playwright + local DB answers)."""
import json
import os
import sys

import django
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "skillmesh.settings")
django.setup()

from analyzer.models import QuizQuestion  # noqa: E402

BASE = "http://127.0.0.1:8000"
OUT = os.path.join(os.path.dirname(__file__), "shots")

# Preload answers before Playwright's event loop starts (ORM is sync-only).
ANSWERS = [(q.prompt, q.correct_index) for q in QuizQuestion.objects.filter(skill__slug="python", active=True)]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text[:160]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:160]))

    page.goto(BASE + "/quiz/python/", wait_until="networkidle")
    page.screenshot(path=os.path.join(OUT, "quiz-start.png"), full_page=True)
    fieldsets = page.eval_on_selector_all(".quiz-q", "els => els.length")
    print("questions rendered:", fieldsets)

    # Answer every question correctly using the local (dev) DB.
    seen = 0
    for fs in page.locator(".quiz-q").all():
        prompt_text = fs.locator(".quiz-prompt").inner_text()
        q = None
        for prompt, correct in ANSWERS:
            if prompt in prompt_text:
                q = correct
                break
        if q is None:
            print("!! no DB match for", prompt_text[:40])
            continue
        fs.locator(f'input[value="{q}"]').check()
        seen += 1
    print("answered:", seen)

    page.locator("button[type=submit]").click()
    page.wait_for_selector(".quiz-result", timeout=20000)
    page.screenshot(path=os.path.join(OUT, "quiz-passed.png"), full_page=True)
    text = page.locator(".quiz-result").inner_text()
    print("result text:", text.splitlines()[0:3])
    verified = page.evaluate("() => localStorage.getItem('sm:verified')")
    print("verified stored:", verified)
    print("console errors:", errors)

    browser.close()
    if errors or "verified at 70+" not in text:
        raise SystemExit(1)
