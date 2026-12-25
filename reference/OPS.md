# Operations notes (Phase 3–5)

Local working copy only. No secrets here.

## Branch and deploy policy

- `main` is production.
- **One work branch:** `next`. All new features, fixes and tests land there, and its Vercel
  preview is the review surface.
- Merge `next` to `main` only when the owner approves. Do not create a branch per phase.
- Historical `phase-3-trust` ... `phase-7-media` branches are kept for reference; they are
  not part of the ongoing workflow.
- Preview URLs are protected by Vercel Authentication; production stays on `main` until the
  owner merges.

## Database

Supabase remains the shared database for preview and production. Free tier pauses after seven idle
days; `.github/workflows/keepalive.yml` runs twice a week and now pings `/api/health/`, which executes
`SELECT 1`.

Apply migrations from the local machine using the Supabase URL in `.env.local`:

```powershell
# Load DATABASE_URL from .env.local inside a Python process, then:
call_command("migrate", interactive=False)
```

Never run `RUN_STARTUP_SETUP=1` permanently. It is a one-deploy hook only.

## Recruiter onboarding (invite-only)

1. Create the user in Django admin, or:
   `manage.py create_recruiter <username> --company "Company" [--email ...] [--password ...]`
2. Staff then create the recruiter account only when there is a real pilot.
3. Revoke access by setting `RecruiterProfile.is_active = False` (keeps audit history) or disabling
   the Django user.
4. Recruiters see `/recruiter/` only after login. Pages are `noindex, nofollow` and
   `Cache-Control: private, no-store`.

## Contact consent

- A recruiter can shortlist and send a request with a message (10–600 characters).
- The candidate sees the request on `/passport/` (owner token in the browser) and can accept or
  decline.
- Contact details are stored on the `ContactRequest` only after acceptance and shown only to that
  recruiter. There is no email sending.
- Public `/screening/` never exposes names, proof links, goal/progress data, or contact details.

## Accessibility / security checks

- `reference/audit/audit.py` — mobile audit (390×844), console errors, horizontal overflow.
- `reference/audit/hardening.py` — skip link, reduced motion, `X-Robots-Tag`, 390/320 overflow,
  optional recruiter login.
- Headers: CSP (self scripts/styles/fonts), `X-Robots-Tag` on private/proof pages, no-store on API and
  recruiter/passport pages, `Permissions-Policy`, `X-Frame-Options: DENY`.
- `SECURE_REFERRER_POLICY = "same-origin"` (needed for CSRF-checked form posts; `no-referrer` produced
  `Origin: null` in Chromium).

## Quiz bank review

`reference/quiz-review/` contains `REVIEW.md`, `questions.csv`, and `questions.json` with the 40
seeded questions, answer keys, explanations, and 15 automatic flags. It is intentionally outside git
and awaiting owner review. Corrections should ship via `seed_quiz --bank-version 2`.

## Rollback

- Preview: delete the branch or ignore it; production is untouched.
- Production: revert the merge commit on `main` and redeploy, then re-apply any additive migrations
  only if they are safe to keep (Phase 3 recruiter tables are additive and unused by older code).
