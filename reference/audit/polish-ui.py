import hashlib, os, sys
import django
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.abspath("."))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "skillmesh.settings")
django.setup()
from passport.models import Passport

th = hashlib.sha256(b"ui-passport-token-12345").hexdigest()
p = Passport.objects.filter(owner_hash=th, revoked=False).first()
if not p:
    p = Passport.objects.create(owner_hash=th, display_name="Sultan M.",
        headline="Backend engineer, learning in public",
        skills=[{"slug":"python","name":"Python","level":70,"verified_at":"2026-12-24"},
                {"slug":"docker","name":"Docker","level":70,"verified_at":"2026-12-24"}])

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True)
    page = b.new_context(viewport={"width":1280,"height":900}).new_page()
    page.goto(f"http://127.0.0.1:8000/p/{p.public_id}/", wait_until="networkidle")
    page.screenshot(path="reference/audit/shots/passport-polished.png", full_page=True)
    og = page.request.get(f"http://127.0.0.1:8000/p/{p.public_id}/og.png")
    open("reference/audit/shots/passport-og.png", "wb").write(og.body())
    print("public id:", p.public_id, "| og status:", og.status, "| og bytes:", len(og.body()))
    b.close()
