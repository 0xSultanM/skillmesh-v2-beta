import hashlib
import io
import json

from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, TestCase

from analyzer.models import QuizAttempt
from passport.models import Passport
from taxonomy.models import Skill

TOKEN = "owner-token-1234567890"
WRONG = "intruder-token-12345"


def th(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class PassportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_taxonomy", stdout=io.StringIO())
        call_command("seed_quiz", stdout=io.StringIO())

    def setUp(self):
        cache.clear()  # rate-limit windows must not leak between tests
        self.c = Client()
        QuizAttempt.objects.create(skill=Skill.objects.get(slug="python"), token_hash=th(TOKEN),
                                   score=100, passed=True)
        QuizAttempt.objects.create(skill=Skill.objects.get(slug="docker"), token_hash=th(TOKEN),
                                   score=80, passed=True)

    def post(self, url, payload):
        return self.c.post(url, data=json.dumps(payload), content_type="application/json")

    def create(self, **extra):
        return self.post("/api/passport/create/", {"token": TOKEN, **extra})

    def test_create_publishes_only_passed_skills(self):
        r = self.create(display_name="Sultan M.")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(len(data["skills"]), 2)
        self.assertTrue(data["url"].startswith("/p/"))
        page = self.c.get(data["url"])
        self.assertEqual(page.status_code, 200)
        body = page.content.decode()
        for needle in ("Python", "Docker", "VERIFIED", "Sultan M."):
            self.assertIn(needle, body)

    def test_client_cannot_inject_skills(self):
        forged = self.post("/api/passport/create/", {
            "token": WRONG, "skills": [{"slug": "python", "level": 99}],
        })
        self.assertEqual(forged.status_code, 422)
        self.assertEqual(Passport.objects.count(), 0)

    def test_creation_is_idempotent_and_refreshes_skills(self):
        first = self.create().json()
        QuizAttempt.objects.create(skill=Skill.objects.get(slug="sql"), token_hash=th(TOKEN),
                                   score=100, passed=True)
        second = self.create().json()
        self.assertEqual(first["public_id"], second["public_id"])
        self.assertEqual(len(second["skills"]), 3)
        self.assertEqual(Passport.objects.count(), 1)

    def test_revoke_requires_owner_and_hides_the_page(self):
        pid = self.create().json()["public_id"]
        self.assertEqual(self.post(f"/api/passport/{pid}/revoke/", {"token": WRONG}).status_code, 403)
        self.assertEqual(self.post(f"/api/passport/{pid}/revoke/", {"token": TOKEN}).status_code, 200)
        self.assertEqual(self.c.get(f"/p/{pid}/").status_code, 404)
        self.assertEqual(self.c.get(f"/api/passport/{pid}/").status_code, 404)

    def test_anonymous_page_is_noindex_and_has_no_identity(self):
        pid = self.create().json()["public_id"]
        body = self.c.get(f"/p/{pid}/").content.decode()
        self.assertIn('content="noindex"', body)
        self.assertNotIn("Identity", body.split("<h1")[0])  # header does not leak identity wording

    def test_lookup_returns_owner_passport_only(self):
        pid = self.create().json()["public_id"]
        own = self.c.get(f"/api/passport/lookup/?token={TOKEN}").json()
        self.assertEqual(own["passport"]["public_id"], pid)
        other = self.c.get(f"/api/passport/lookup/?token={WRONG}").json()
        self.assertIsNone(other["passport"])

    def test_screening_requires_opt_in_and_masks_identity(self):
        pid = self.create(display_name="Sultan M.").json()["public_id"]
        self.assertEqual(self.c.get("/api/screening/").json()["count"], 0)
        r = self.post("/api/passport/discoverable/", {"token": TOKEN, "discoverable": True})
        self.assertEqual(r.status_code, 200)
        data = self.c.get("/api/screening/").json()
        self.assertEqual(data["count"], 1)
        entry = data["entries"][0]
        self.assertNotIn("display_name", entry)
        self.assertNotEqual(entry["id"], pid)  # opaque screening id, not the proof link id
        page = self.c.get("/screening/").content.decode()
        self.assertIn("Python", page)
        self.assertNotIn("Sultan M.", page)
        self.post(f"/api/passport/{pid}/revoke/", {"token": TOKEN})
        self.assertEqual(self.c.get("/api/screening/").json()["count"], 0)

    def test_screening_skill_filter(self):
        self.create()
        self.post("/api/passport/discoverable/", {"token": TOKEN, "discoverable": True})
        self.assertEqual(self.c.get("/api/screening/?skill=python").json()["count"], 1)
        self.assertEqual(self.c.get("/api/screening/?skill=kubernetes").json()["count"], 0)

    def test_opt_in_requires_the_owner_token(self):
        self.create()
        r = self.post("/api/passport/discoverable/", {"token": WRONG, "discoverable": True})
        self.assertEqual(r.status_code, 404)
        self.assertFalse(Passport.objects.get().discoverable)

    def test_og_image_and_share_meta(self):
        pid = self.create(display_name="Sultan M.").json()["public_id"]
        og = self.c.get(f"/p/{pid}/og.png")
        self.assertEqual(og.status_code, 200)
        self.assertEqual(og["Content-Type"], "image/png")
        self.assertGreater(len(og.content), 5000)
        page = self.c.get(f"/p/{pid}/").content.decode()
        self.assertIn("og:image", page)
        self.assertIn(f"/p/{pid}/og.png", page)
        self.post(f"/api/passport/{pid}/revoke/", {"token": TOKEN})
        self.assertEqual(self.c.get(f"/p/{pid}/og.png").status_code, 404)

    def test_goal_proof_publishes_and_clamps(self):
        r = self.create(progress={
            "target_role": "Senior Backend Engineer",
            "hours_done": 34,
            "hours_total": 120,
            "streak_days": 12,
            "milestones": [{"label": "SQL fundamentals", "done": True}, {"label": "Portfolio API", "done": False}],
        })
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["progress"]["target_role"], "Senior Backend Engineer")
        page = self.c.get(data["url"]).content.decode()
        for needle in ("Currently training for Senior Backend Engineer", "IN PROGRESS", "34 of 120 roadmap hours", "12-day streak"):
            self.assertIn(needle, page)

    def test_goal_proof_clamps_bad_input_and_clears(self):
        r = self.create(progress={"target_role": "X" * 300, "hours_done": 999999, "hours_total": 10,
                                  "streak_days": -5,
                                  "milestones": [{"label": f"m{i}", "done": i % 2 == 0} for i in range(20)]})
        prog = r.json()["progress"]
        self.assertLessEqual(len(prog["target_role"]), 120)
        self.assertEqual(prog["hours_done"], 10)       # clamped to total
        self.assertEqual(prog["streak_days"], 0)       # negative -> 0
        self.assertEqual(len(prog["milestones"]), 12)  # truncated
        # clearing removes the panel
        cleared = self.create(progress={}).json()
        self.assertEqual(cleared["progress"], {})
        self.assertNotIn("Currently training for", self.c.get(cleared["url"]).content.decode())

    def test_screening_never_exposes_progress(self):
        self.create(progress={"target_role": "Secret Goal", "hours_total": 10})
        self.post("/api/passport/discoverable/", {"token": TOKEN, "discoverable": True})
        entry = self.c.get("/api/screening/").json()["entries"][0]
        self.assertNotIn("progress", entry)
        page = self.c.get("/screening/").content.decode()
        self.assertNotIn("Secret Goal", page)
