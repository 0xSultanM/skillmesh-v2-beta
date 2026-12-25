"""Accessibility / header / responsive checks (local).

Run with the dev server on 127.0.0.1:8000:
  .\\.venv\\Scripts\\python.exe ..\\..\\reference\\audit\\hardening.py

Recruiter login checks run only when RECRUITER_USER/RECRUITER_PASS are set.
"""
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = Path(__file__).resolve().parent / "shots"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    # Skip link + reduced motion
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(BASE + "/app/", wait_until="networkidle")
    page.keyboard.press("Tab")
    first = page.evaluate("() => document.activeElement.className + '|' + document.activeElement.textContent.trim()")
    print("first tab:", first)

    reduced = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    rp = reduced.new_page()
    rp.goto(BASE + "/app/", wait_until="networkidle")
    seed = {
        "job": {"title": "Backend Engineer", "company": "Acme", "seniority": "mid"},
        "report": {"score": 42, "verdict": {"key": "not_yet", "label": "Not yet", "message": "Gaps."},
                   "caps": [], "readiness": 33, "breakdown": [], "quick_wins": [], "required": [], "preferred": []},
        "roadmap": {"step_count": 0, "total_hours": 0, "total_weeks": 1, "hours_per_week": 8, "phases": []},
    }
    rp.evaluate("d => sessionStorage.setItem('sm:analysisResults', JSON.stringify(d))", seed)
    rp.goto(BASE + "/result/", wait_until="networkidle")
    print("reduced-motion intro:", rp.locator(".fit-sheet.motion-intro").count())

    # Headers
    resp = ctx.request.get(BASE + "/screening/")
    print("screening X-Robots-Tag:", resp.headers.get("x-robots-tag"))

    # Widths
    for width in (390, 320):
        c = browser.new_context(viewport={"width": width, "height": 844}, is_mobile=True, has_touch=True)
        pg = c.new_page()
        for route in ("/app/", "/result/", "/roadmap/", "/tutmesh/", "/history/", "/quiz/python/",
                      "/method/", "/recruiter/login/"):
            pg.goto(BASE + route, wait_until="networkidle")
            over = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            print(width, route, "overflow", over)
        c.close()

    # Recruiter (optional)
    user, password = os.getenv("RECRUITER_USER"), os.getenv("RECRUITER_PASS")
    if user and password:
        c = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        pg = c.new_page()
        pg.goto(BASE + "/recruiter/login/", wait_until="networkidle")
        pg.fill("#id_username", user)
        pg.fill("#id_password", password)
        pg.click("button[type=submit]")
        pg.wait_for_url("**/recruiter/", timeout=15000)
        over = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        print("recruiter mobile overflow", over)
        pg.screenshot(path=str(OUT / "hardening-recruiter-mobile.png"), full_page=True)
        c.close()

    browser.close()
