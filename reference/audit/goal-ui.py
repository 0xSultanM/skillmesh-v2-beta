import hashlib, json, os, sys
import django
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.abspath("."))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "skillmesh.settings")
django.setup()
from passport.models import Passport

th = hashlib.sha256(b"ui-passport-token-12345").hexdigest()
p = Passport.objects.filter(owner_hash=th, revoked=False).first()
p.progress = {
    "target_role": "Senior Backend Engineer",
    "hours_done": 34,
    "hours_total": 120,
    "streak_days": 12,
    "milestones": [
        {"label": "Finish SQL fundamentals", "done": True},
        {"label": "Docker fundamentals", "done": True},
        {"label": "Ship a portfolio API", "done": False},
        {"label": "Kubernetes basics", "done": False},
    ],
}
p.save()

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True)
    page = b.new_context(viewport={"width":1280,"height":1000}).new_page()
    page.goto(f"http://127.0.0.1:8000/p/{p.public_id}/", wait_until="networkidle")
    page.screenshot(path="reference/audit/shots/public-goal.png", full_page=True)
    page.goto("http://127.0.0.1:8000/app/", wait_until="networkidle")
    page.evaluate("t => localStorage.setItem('sm:quizToken', JSON.stringify(t))", "ui-passport-token-12345")
    page.goto("http://127.0.0.1:8000/passport/", wait_until="networkidle")
    page.wait_for_selector("#passportResult:not([hidden])", timeout=10000)
    page.screenshot(path="reference/audit/shots/dashboard-goal.png", full_page=True)
    print("progress checkbox:", page.locator("#ppPublishProgress").is_checked(),
          "| role field:", page.locator("#ppTargetRole").input_value())
    b.close()
