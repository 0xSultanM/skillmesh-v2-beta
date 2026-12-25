import hashlib, os, sys
import django
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.abspath("."))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "skillmesh.settings")
django.setup()
from analyzer.models import QuizAttempt
from taxonomy.models import Skill

TOKEN = "cooldown-ui-token-12345"
th = hashlib.sha256(TOKEN.encode()).hexdigest()
QuizAttempt.objects.filter(token_hash=th).delete()
QuizAttempt.objects.create(skill=Skill.objects.get(slug="python"), token_hash=th, score=40, passed=False)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_context(viewport={"width":1280,"height":900}).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
    pg.goto("http://127.0.0.1:8000/app/", wait_until="networkidle")
    pg.evaluate("t => localStorage.setItem('sm:quizToken', JSON.stringify(t))", TOKEN)
    pg.goto("http://127.0.0.1:8000/quiz/python/", wait_until="networkidle")
    pg.wait_for_selector(".quiz-countdown", timeout=15000)
    print("cooldown card:", pg.locator(".quiz-title").inner_text())
    print("countdown:", pg.locator(".quiz-countdown").inner_text(), "| button disabled:", pg.locator(".quiz-result button").is_disabled())
    pg.screenshot(path="reference/audit/shots/quiz-cooldown.png", full_page=True)
    print("page errors:", errs)
    b.close()
