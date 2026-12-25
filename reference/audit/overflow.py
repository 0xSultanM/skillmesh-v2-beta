"""Find elements wider than the mobile viewport on each route."""
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
ROUTES = ["/", "/app/", "/docs/", "/product/"]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 390, "height": 844},
                              device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    for route in ROUTES:
        page.goto(BASE + route, wait_until="networkidle", timeout=45000)
        offenders = page.evaluate("""
        () => {
          const vw = document.documentElement.clientWidth;
          const out = [];
          document.querySelectorAll('*').forEach(el => {
            const r = el.getBoundingClientRect();
            if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) {
              const style = getComputedStyle(el);
              if (style.position === 'fixed' || style.display === 'none') return;
              out.push({
                tag: el.tagName.toLowerCase(),
                cls: (el.className && el.className.toString().slice(0, 60)) || '',
                left: Math.round(r.left), right: Math.round(r.right), width: Math.round(r.width)
              });
            }
          });
          return out.slice(0, 12);
        }
        """)
        print("==", route)
        for o in offenders:
            print("  ", o)
    browser.close()
