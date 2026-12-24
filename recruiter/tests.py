import io
import json

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from analyzer.models import QuizAttempt
from passport.models import Passport
from taxonomy.models import Skill
from passport.views import _token_hash

from .models import ContactRequest, RecruiterProfile, Shortlist

TOKEN = "recruiter-test-token-123456"


def make_passport(**overrides):
    defaults = dict(
        public_id="pub-test-1",
        owner_hash=_token_hash(TOKEN),
        display_name="Hidden Name",
        headline="Backend engineer",
        skills=[
            {"slug": "python", "name": "Python", "level": 80, "verified_at": "2026-12-01T10:00:00+00:00"},
            {"slug": "sql", "name": "SQL", "level": 75, "verified_at": "2026-12-02T10:00:00+00:00"},
        ],
        progress={"target_role": "Backend Engineer", "hours_done": 10, "hours_total": 40, "streak_days": 3},
        discoverable=True,
        screening_id="scr-test-1",
    )
    defaults.update(overrides)
    return Passport.objects.create(**defaults)


class RecruiterAccessTests(TestCase):
    def setUp(self):
        cache.clear()
        User = get_user_model()
        self.user = User.objects.create_user("recruiter", password="pw-test-123")
        self.profile = RecruiterProfile.objects.create(user=self.user, company="Acme Talent")
        self.passport = make_passport()

    def test_login_is_required(self):
        res = self.client.get(reverse("recruiter-dashboard"))
        self.assertEqual(res.status_code, 302)
        self.assertIn(reverse("recruiter-login"), res["Location"])

    def test_account_without_profile_is_rejected(self):
        User = get_user_model()
        outsider = User.objects.create_user("outsider", password="pw-test-123")
        self.client.force_login(outsider)
        res = self.client.get(reverse("recruiter-dashboard"))
        self.assertEqual(res.status_code, 302)

    def test_dashboard_hides_identity(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse("recruiter-dashboard"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Candidate SCR-TE")
        self.assertNotContains(res, "Hidden Name")
        self.assertNotContains(res, self.passport.public_id)
        self.assertContains(res, "Python")

    def test_non_discoverable_candidate_is_hidden(self):
        make_passport(public_id="pub-hidden", owner_hash=_token_hash("other-token-123456789"),
                      display_name="Not Listed", screening_id="scr-hidden", discoverable=False)
        self.client.force_login(self.user)
        res = self.client.get(reverse("recruiter-dashboard"))
        self.assertNotContains(res, "Candidate SCR-HI")
        self.assertNotContains(res, "Not Listed")

    def test_shortlist_toggles(self):
        self.client.force_login(self.user)
        url = reverse("recruiter-shortlist", args=[self.passport.screening_id])
        self.client.post(url)
        self.assertTrue(Shortlist.objects.filter(recruiter=self.user, passport=self.passport).exists())
        self.client.post(url)
        self.assertFalse(Shortlist.objects.filter(recruiter=self.user, passport=self.passport).exists())

    def test_contact_request_and_duplicate_guard(self):
        self.client.force_login(self.user)
        url = reverse("recruiter-request", args=[self.passport.screening_id])
        self.client.post(url, {"message": "We are hiring a backend engineer. Are you open to a chat?"})
        self.assertEqual(ContactRequest.objects.filter(recruiter=self.user).count(), 1)
        self.client.post(url, {"message": "Second message should not create a duplicate request."})
        self.assertEqual(ContactRequest.objects.filter(recruiter=self.user).count(), 1)

    def test_short_message_is_rejected(self):
        self.client.force_login(self.user)
        url = reverse("recruiter-request", args=[self.passport.screening_id])
        self.client.post(url, {"message": "hi"})
        self.assertFalse(ContactRequest.objects.filter(recruiter=self.user).exists())


class CandidateConsentApiTests(TestCase):
    def setUp(self):
        cache.clear()
        User = get_user_model()
        self.user = User.objects.create_user("recruiter", password="pw-test-123")
        RecruiterProfile.objects.create(user=self.user, company="Acme Talent")
        self.passport = make_passport()
        self.req = ContactRequest.objects.create(
            recruiter=self.user, passport=self.passport, message="We are hiring a backend engineer."
        )

    def test_list_never_returns_identity(self):
        res = self.client.post("/api/passport/requests/", data=json.dumps({"token": TOKEN}), content_type="application/json")
        self.assertEqual(res.status_code, 200)
        body = res.content.decode()
        self.assertIn("Acme Talent", body)
        self.assertNotIn("Hidden Name", body)
        self.assertNotIn(self.passport.public_id, body)

    def test_wrong_token_cannot_see_requests(self):
        res = self.client.post("/api/passport/requests/", data=json.dumps({"token": "wrong-token-123456789"}),
                               content_type="application/json")
        self.assertEqual(res.status_code, 404)

    def test_accept_requires_contact(self):
        res = self.client.post("/api/passport/requests/respond/", data=json.dumps({
            "token": TOKEN, "id": self.req.id, "action": "accept", "contact": "",
        }), content_type="application/json")
        self.assertEqual(res.status_code, 422)
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "pending")

    def test_accept_shares_contact_only_after_consent(self):
        self.client.force_login(self.user)
        before = self.client.get(reverse("recruiter-candidate", args=[self.passport.screening_id]))
        self.assertNotContains(before, "Hidden Name")
        self.assertNotContains(before, "candidate@example.com")

        res = self.client.post("/api/passport/requests/respond/", data=json.dumps({
            "token": TOKEN, "id": self.req.id, "action": "accept", "contact": "candidate@example.com",
        }), content_type="application/json")
        self.assertEqual(res.status_code, 200)

        after = self.client.get(reverse("recruiter-candidate", args=[self.passport.screening_id]))
        self.assertContains(after, "Hidden Name")
        self.assertContains(after, "candidate@example.com")

    def test_decline_keeps_identity_hidden(self):
        res = self.client.post("/api/passport/requests/respond/", data=json.dumps({
            "token": TOKEN, "id": self.req.id, "action": "decline",
        }), content_type="application/json")
        self.assertEqual(res.status_code, 200)
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "declined")
        self.assertEqual(self.req.candidate_contact, "")

    def test_accepted_request_appears_in_recruiter_requests(self):
        self.client.force_login(self.user)
        self.client.post("/api/passport/requests/respond/", data=json.dumps({
            "token": TOKEN, "id": self.req.id, "action": "accept", "contact": "candidate@example.com",
        }), content_type="application/json")
        res = self.client.get(reverse("recruiter-requests"))
        self.assertContains(res, "ACCEPTED")
        self.assertContains(res, "candidate@example.com")


class TrustLoopTests(TestCase):
    """Pass a quiz -> passport -> opt in -> recruiter sees evidence, never a name."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_taxonomy", stdout=io.StringIO())
        call_command("seed_quiz", stdout=io.StringIO())

    def setUp(self):
        cache.clear()
        quiz_skill = Skill.objects.get(slug="python")
        QuizAttempt.objects.create(skill=quiz_skill, token_hash=_token_hash(TOKEN), score=100, passed=True)
        User = get_user_model()
        self.user = User.objects.create_user("recruiter", password="pw-test-123")
        RecruiterProfile.objects.create(user=self.user, company="Acme Talent")

    def post(self, url, payload):
        return self.client.post(url, data=json.dumps(payload), content_type="application/json")

    def test_passport_to_recruiter_without_name_leak(self):
        res = self.post("/api/passport/create/", {"token": TOKEN, "display_name": "Hidden Candidate"})
        self.assertEqual(res.status_code, 200)
        res = self.post("/api/passport/discoverable/", {"token": TOKEN, "discoverable": True})
        self.assertEqual(res.status_code, 200)

        passport = Passport.objects.get(owner_hash=_token_hash(TOKEN))
        self.assertTrue(passport.screening_id)

        self.client.force_login(self.user)
        page = self.client.get(reverse("recruiter-dashboard"))
        self.assertContains(page, "Candidate")
        self.assertContains(page, "Python")
        self.assertNotContains(page, "Hidden Candidate")
        self.assertNotContains(page, passport.public_id)

        public = self.client.get(reverse("screening"))
        self.assertContains(public, "Python")
        self.assertNotContains(public, "Hidden Candidate")


class HardeningTests(TestCase):
    def setUp(self):
        cache.clear()
        User = get_user_model()
        self.user = User.objects.create_user("recruiter", password="pw-test-123")
        RecruiterProfile.objects.create(user=self.user, company="Acme Talent")

    def test_method_page_is_public(self):
        res = self.client.get("/method/")
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "How the fit score works")

    def test_recruiter_pages_are_private_and_noindex(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse("recruiter-dashboard"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("private", res["Cache-Control"])
        self.assertIn("no-store", res["Cache-Control"])

    def test_public_proof_pages_are_noindex(self):
        make_passport()
        res = self.client.get("/screening/")
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")

    def test_missing_screening_id_is_backfilled(self):
        p = make_passport(public_id="pub-noid", owner_hash=_token_hash("another-token-123456"),
                          screening_id=None)
        self.client.get(reverse("screening"))
        p.refresh_from_db()
        self.assertTrue(p.screening_id)
