import hashlib, os, sys
import django
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.abspath("."))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "skillmesh.settings")
django.setup()
from passport.models import Passport

def th(t): return hashlib.sha256(t.encode()).hexdigest()

Passport.objects.filter(owner_hash__in=[th("screen-a-token-123456"), th("screen-b-token-123456"), th("screen-c-token-123456")]).delete()
Passport.objects.create(owner_hash=th("screen-a-token-123456"), display_name="Secret Person", headline="Backend engineer",
                        discoverable=True, skills=[
    {"slug": "python", "name": "Python", "level": 70, "verified_at": "2026-12-24"},
    {"slug": "docker", "name": "Docker", "level": 70, "verified_at": "2026-12-24"},
    {"slug": "sql", "name": "SQL", "level": 70, "verified_at": "2026-12-25"},
])
Passport.objects.create(owner_hash=th("screen-b-token-123456"), display_name="", headline="",
                        discoverable=True, skills=[{"slug": "python", "name": "Python", "level": 70, "verified_at": "2026-12-25"}])
Passport.objects.create(owner_hash=th("screen-c-token-123456"), display_name="Invisible Person", discoverable=False,
                        skills=[{"slug": "python", "name": "Python", "level": 70, "verified_at": "2026-12-24"}])

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_context(viewport={"width":1280,"height":900}).new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
    pg.goto("http://127.0.0.1:8000/screening/", wait_until="networkidle")
    body = pg.content()
    print("cards:", pg.locator(".screening-card").count())
    print("leaks names:", ("Secret Person" in body) or ("Invisible Person" in body))
    pg.screenshot(path="reference/audit/shots/screening.png", full_page=True)
    pg.goto("http://127.0.0.1:8000/passport/", wait_until="networkidle")
    pg.evaluate("t => localStorage.setItem('sm:quizToken', JSON.stringify(t))", "screen-a-token-123456")
    pg.goto("http://127.0.0.1:8000/passport/", wait_until="networkidle")
    pg.wait_for_selector("#passportResult:not([hidden])", timeout=10000)
    print("dashboard toggle checked:", pg.locator("#ppDiscoverable").is_checked())
    print("page errors:", errs)
    b.close()
