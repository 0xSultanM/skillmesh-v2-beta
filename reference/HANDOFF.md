# SkillMesh AI: development handoff

Compact record of the "SkillMesh Development" session (13-14 Nov 2026), written so another session or AI agent can continue the work. Paste this whole file as context.

**Merged history (added 17 Nov 2026).** This file now holds both development sessions:

- **Sections 1 to 7:** the latest session, "SkillMesh Development" (13-14 Nov 2026). They describe the current state of the project and are unchanged apart from the folder note in section 1.
- **Section 8:** the first development session (9-10 Nov 2026), merged in from `old/handoff.md`.
- **Section 9:** what was merged on 17 Nov 2026 and where the pre-merge copies are.

Where the two sessions disagree, sections 1 to 7 are current. Section 8.1 lists the differences.

## 1. Project facts

- **Location:** `/Volumes/MindHive/Coding/hackathon` on the owner's Mac (external volume). It is **not a git repository**, so there is no history to diff against; edits are made directly to the files.
  - **Update, 17 Nov 2026:** the project was moved to `/Volumes/MindHive/Coding/SkillMesh V2` and then forked. **This copy is the fork, at `/Volumes/MindHive/Coding/SkillMesh V3`.** Use that path wherever this file says `/Volumes/MindHive/Coding/hackathon`. The `hackathon` folder still exists next to it and holds a separate, older copy.
  - **What the fork contains:** the same code, `graphify-out` and this file as `SkillMesh V2`, plus the graphify skill and rule files (`.devin/`, `.windsurf/`). It has no `.venv`, `.env`, `db.sqlite3` or `old` folder, so do the README "Quick start" first: create `.venv`, `pip install -r requirements.txt`, copy `.env.example` to `.env`, then `migrate`, `seed_taxonomy` and `seed_resources`.
- **What it is:** a Django 5 + SQLite app. Upload a resume, add a job (URL, pasted text or screenshot), optionally a GitHub profile. It returns an explainable fit score and a free learning roadmap ordered by prerequisites. **TutMesh** (`/tutmesh/`) is a browser-only tracker for roadmap progress, notes and study streaks.
- **Run:** `python manage.py runserver` using the project's `.venv`. First-time data: `migrate`, `seed_taxonomy`, `seed_resources` (see README for the optional `seed_videos`, `refresh_topics`).
- **Tests:** `python manage.py test` gives 71 passing tests (63 in `analyzer/tests.py`, 8 in `resources/tests.py`).
- **Apps:** `skillmesh/` (settings, URLs), `taxonomy/` (83 skills), `resources/` (learning-resource cache and discovery), `analyzer/` (parsing, extraction, scoring, roadmap, GitHub analysis and sign-in, JSON API), `web/` (templates, static files, security-headers middleware).
- **Frontend:** plain JavaScript and one CSS file, no build step.

| File | Role |
|---|---|
| `web/templates/web/base.html` | Layout; loads `app.css` |
| `web/templates/web/index.html` | Analyzer page; loads `common.js`, `media.js`, `app.js` |
| `web/templates/web/tutmesh.html` | TutMesh page; loads `common.js`, `media.js`, `tutmesh.js` |
| `web/static/web/common.js` | Shared helpers on `window.SM`: DOM helper `h`, `store`, export/import, difficulty chips, roadmap identity and de-duplication |
| `web/static/web/media.js` | Video player, reader, automatic time tracking, daily goal, streaks (`window.SM.media`) |
| `web/static/web/app.js` | Analyzer page logic |
| `web/static/web/tutmesh.js` | TutMesh page logic |
| `web/static/web/app.css` | All styles, light and dark theme, print rules |
| `analyzer/github_auth.py` | GitHub OAuth sign-in and the free-analysis allowance |

## 2. Rules to follow when editing (learned the hard way)

1. **Bump the version tag on every change to static files.** Templates load assets as `...js?v=4` and `app.css?v=4`. There is no automatic cache-busting. If HTML changes but the browser keeps an old cached script, the script fails on a missing element and the whole page stops responding. This is the most likely cause of the "app isn't working" report early in the session. Change `?v=4` to `?v=5` in `base.html`, `index.html` and `tutmesh.html` together.
2. **Keep CRLF line endings** in everything under `web/` and in `analyzer/tests.py`. `analyzer/github_auth.py` uses LF.
3. **Never read, print or copy `.env`.** To check configuration, print booleans only (for example through `manage.py shell`).
4. **Back up before overwriting.** Because there is no git, copy the files you are about to change to a sibling folder first.
5. **The Content-Security-Policy is strict:** no inline scripts, and no string `eval`. In Playwright, `wait_for_function` needs an arrow-function string such as `"() => ..."`.
6. **Browser storage is the only persistence for user data** (see section 4). There are no user accounts and no server-side user data.
7. The owner wants modern, branded design (indigo to violet to cyan gradients, pill shapes) and expects changes to be verified, not basic.

## 3. What was changed in this session

### Round 1: automatic extraction and History panel
- **Resume:** the "Read my resume" button was removed. Parsing starts as soon as a file is chosen or dropped. A status line (`#resumeStatus`) shows progress, the result or the error.
- **Job:** the "Extract requirements" button was removed. Extraction runs right after a URL fetch, a screenshot scan or a paste. For typed text it runs 1.5 seconds after typing stops, or when the box loses focus, once there are at least 80 characters. Status line: `#jobStatus`.
- **History drawer:** closes on any click outside it, with a dimmed backdrop. Clicks inside (including Delete) keep it open. Close and Escape still work.
- The first attempt at this round was reverted at the owner's request, then redone with the version tag (rule 1).

### Round 2: six UI changes
1. **Difficulty filter:** Easy / Medium / Hard chips with counts, right-aligned, on the analyzer roadmap and on the TutMesh Steps card. Built by `difficultyFilter()` in `common.js`.
2. **Print Report:** print styles hide `#roadmapCard`, so the printout ends after "Skill by skill".
3. **Resume / GitHub selector:** card 1 is "Your profile" with two tabs. Resume is the default. Panels are marked `data-profile-panel`, tabs `data-profile-mode`; `setProfileMode()` in `app.js` switches them.
4. **Nice-to-haves:** restyled as a gradient toggle switch (`.switch`).
5. **TutMesh goal editing:** an edit button on the streak card (narrowed in round 3).
6. **Hide completed:** the same switch in compact form, showing "N of M done".
- **Backend:** the free GitHub analysis now resets after 24 hours in the session as well as per IP (`_session_used()` and `gh_free_at` in `github_auth.py`). Before, the same browser stayed blocked for up to 7 days.

### Round 3: six more changes
1. **GitHub sign-in:**
   - The button did nothing because the OAuth keys are missing from `.env` (see section 5). The code path itself works.
   - After sign-in the app fills in the user's own GitHub username and analyzes their public repositories automatically (`handleAuthReturn()` in `app.js`).
   - No scopes are requested, so only public data is readable. The token stays in the signed, HttpOnly session cookie and is never sent to the page.
   - Cancelling on GitHub returns `?gh=cancelled` with a clear message.
   - The banner (`.gh-auth`) was redesigned with proper padding: title, one line of text, a privacy note, then the button.
2. **Study time:** now the main control of the analyze bar (`.study`): a large gradient hours badge, a gradient slider (`.study-range`, fill driven by the CSS variable `--p`) and a pace hint. Nice-to-haves became a smaller, quieter switch (`.switch.compact.quiet`).
3. **Export and filter:**
   - The label reads "Export or track your progress".
   - The stray "null" was the empty slot of the "Show all" link: when no filter was active, `null` was passed to `replaceChildren`, which prints it as text. The link was removed; clicking an active chip again shows everything.
   - Chips are 40 px tall with a count badge.
4. **No duplicate roadmaps:**
   - A roadmap's identity is a hash of job title, company and the sorted skill slugs: `roadmapKey()` in `common.js`. The analysis id is `rm_<hash>`.
   - "Open in TutMesh" reopens the existing roadmap and keeps its progress.
   - "Save" in History replaces the existing entry for the same roadmap.
   - Importing the same roadmap again asks to replace it.
   - Duplicates already stored are merged on page load, with progress combined: `dedupeTutmesh()` and `dedupeHistory()`.
5. **Daily goal only:** the button is "Edit goal" and sets the watch and read goals (1 to 240 minutes). The "Counted today" inputs and `activity.setToday()` were removed, so tracked time cannot be typed in. Changing the goal does not rewrite past streak days.
6. **Study activity:** the heatmap covers the past 12 months with month names and Mon/Wed/Fri labels. Two cards on the left show total minutes tracked (watched and read) and the weekly streak, meaning weeks in a row (Sunday to Saturday) with at least one streak day: `activity.weeks()` in `media.js`.

## 4. Browser storage keys

All keys are prefixed `sm:` in `localStorage`.

| Key | Contents |
|---|---|
| `sm:history` | Saved analyses, newest first, at most 20, one per roadmap |
| `sm:tutmesh` | `{ roadmaps: {id: doc}, order: [id] }`; each `doc.progress` holds `steps`, `resources`, `topics`, `notes`, `time` |
| `sm:activity` | `{ days: { "YYYY-MM-DD": { video, read, ok? } } }` in seconds; `ok` freezes a past day's streak verdict when the goal changes |
| `sm:goals` | `{ video, read }` daily goal in seconds; default 600 and 300 |
| `sm:progress:<analysisId>` | Step checkboxes on the analyzer roadmap |
| `sm:theme` | `light` or `dark` |
| `sm:draft` (sessionStorage) | Form state kept across the GitHub sign-in redirect |

## 5. Open items

- **GitHub sign-in needs keys (owner action).** Create an OAuth App at https://github.com/settings/developers with callback URL `http://127.0.0.1:8000/auth/github/callback/`, add `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` to `.env`, restart the server, and open the site at `127.0.0.1:8000` rather than `localhost:8000` so it matches the callback. For another domain set `GITHUB_OAUTH_REDIRECT_URI`.
- **Not yet confirmed by the owner:** rounds 2 and 3 were tested in a browser on the development VM, not in the owner's own browser.
- **Not tested against real GitHub:** sign-in was exercised end to end with a local stand-in for GitHub's authorize page and API.
- **Print:** checked with the browser's print styles, not a real print dialog.

## 6. Backups on the Mac

| Folder | Contents |
|---|---|
| `/Volumes/MindHive/Coding/hackathon_backup_before_ui_update` | Files as they were after round 1 |
| `/Volumes/MindHive/Coding/hackathon_backup_before_ui_update_2` | Files as they were after round 2 |

To undo round 3, copy the files from the second folder back into the project (`web/static/web/`, `web/templates/web/`, `analyzer/`).

## 7. How changes were verified

- `python manage.py test` and `python manage.py check` on the Mac.
- `node --check` on each JavaScript file.
- A Playwright script against a local dev server covering: resume and job extraction, analysis, difficulty filters, print styles, profile tabs, GitHub free limit and sign-in and sign-out, History and TutMesh de-duplication (including merging old duplicates and re-import), goal editing, heatmap and metrics, light and dark themes, and a 420 px wide viewport.

## 8. Earlier session: first development (9-10 Nov 2026)

Merged from `old/handoff.md`, whose title was "SkillMesh AI: Conversation Summary". Sections 8.2 to 8.6 are that file word for word; only the heading levels and section numbers were changed (its sections 1 to 5 are now 8.2 to 8.6). It describes the project as it stood on 10 Nov 2026. In it, "I" is the assistant of that session and "you" is the owner. Its header read:

**Project folder:** `C:\Users\HP\OneDrive\Desktop\pirinc`
**Dates:** 2026-11-09 to 2026-11-10

This file records everything covered in the chat: every prompt you gave (verbatim), the decisions made, what was built, the files involved, and what's still open.

### 8.1 What changed between the first session and the latest one

| Topic | First session (9-10 Nov) | Latest session (13-14 Nov) |
|---|---|---|
| Project folder | `C:\Users\HP\OneDrive\Desktop\pirinc` (Windows) | `/Volumes/MindHive/Coding/hackathon` on the Mac during the session; `/Volumes/MindHive/Coding/SkillMesh V2` since 17 Nov |
| Starting the server | `.venv\Scripts\activate`, then `python manage.py runserver` | `python manage.py runserver` with the project's `.venv` on the Mac |
| Tests | 34 passing | 71 passing (63 in `analyzer/tests.py`, 8 in `resources/tests.py`) |
| Pages | `base`, `index`, `privacy` templates | The same plus `tutmesh.html` (`/tutmesh/`) |
| Frontend files | `app.css`, `app.js` | The same plus `common.js`, `media.js`, `tutmesh.js`, `theme.js` |
| Prompt 3 features (TutMesh, PDF export, difficulty levels) | Requested, then found on disk as changes made outside that chat, not reviewed or tested | Present in the current code: the TutMesh page, JSON and PDF export, Easy / Medium / Hard difficulty filter |
| "Third export option" and "two tabs" | Asked as a clarifying question, never answered | Not recorded as answered. The current code has JSON and PDF export plus "Open in TutMesh", and splits each step's resources into Video and Blog/Content tabs |
| GitHub analyzer and sign-in | `github.py` and `github_auth.py` found on disk, not reviewed | Round 3 changed what happens after sign-in; the free analysis now resets after 24 hours; OAuth keys still missing from `.env` (section 5) |
| Git | Not a git repository | Still not a git repository |

Open items from the first session that neither handoff records as done:

- Testing live Claude extraction and live YouTube / Brave discovery with real API keys.
- Running `python manage.py check_links` on the curated resources.
- `git init` and a first commit.

---

### 8.2 Your prompts (verbatim)

#### Prompt 1: Product idea and plan request
> We're building an AI tool called SkillMesh AI which aims to provide a dashboard where any applicants upload their resume/cv and provide job url or paste job details to analyze if they are really competitant for the job or not. If they aren't compitant for the job, then our tool will provide a roadmap with tutorial, blog or bootcamp links which are free to attend to skill up the gap and land their desired job within no time.
>
> So there will be two option for the applicants to provide url or paste job description. So the workflow would be
> - Provide Job URL: any job url would be provided and our tool will scarp the essential details to have as a skill in any applicants. Also tool would be able to scrap the data from any public url, not from any platform where login is required to see the data.
> - Provide/Paste Job description: In there there will two option: one would be for text paste option and another one would be upload or paste image and our tool would scan the essential details.
>
> Regarding the resume upload or job paste, no data would be stored in any other db, however everything would be done on the browser.
>
> Regarding the tutorial or roadmap, our tool would search for the playlist from youtube which isn't from a channel where repeated content isn't uploaded and the contents are informative. Not just general tutorial from any youtuber. Also popular and informative blog post would be provided.
>
> Now's make a plan and details for this ai tool

#### Prompt 2: Build request (model switched to Opus via `/model opus` first)
> based the above plan, start building the codebase using python, sqlite, django and other essential technology

#### Prompt 3: UI and feature changes (sent with 2 screenshots: the "Skill by skill" table and the "Your learning roadmap" section)
> in the 1st image where skill by skill option is showing, the system must have a progress bar of showing, how much skill they have compare to the industry level requirement.
>
> in the 2nd image where learning roadmap is showing, make sure to add export option where 3 option would be available:
> 1. JSON format: User can export the roadmap as json file and then they can import it in a page called "TutMesh" to use in browser to track in our website. So make sure to make a new page for such tool/option
>
> 2. PDF format: User can export as pdf and the pdf exporter must export it as professional as well as good looking so that user can maintain learning streak.
>
> Now again about the 2nd image where the learning paths are showing as normal, however the design need to be more modern and eye catching. Also the following things need to be added :
> - In the right side of the topic, there would be a leveling like easy, medium or hard level for those
> - Don't just attach the link, but attach the content details as dropdown description
> - add two tab

#### Prompt 4: This summary
> Give me a markdown summary of everything we've covered in this chat. Include any decisions, context, files, and instructions and all the propmt i give. create a file write in that file.

---

### 8.3 Phase 1: Product plan (answer to Prompt 1)

The plan was delivered in chat. Key points:

- **Principles:** privacy first (no accounts, no database of user data), honest and explainable scoring, free and curated resources only.
- **User flow:** upload resume → choose job input (URL, or paste text / image) → review the extracted skills (editable) → fit report → roadmap → export.
- **The "browser-only" constraint:** a pure browser app can't scrape cross-origin pages (CORS) or hide an LLM API key. The fix is a small **stateless** server layer that stores nothing. The honest privacy claim is "nothing is stored on our servers", not "nothing ever leaves your device".
- **Job URL scraping cascade:** schema.org `JobPosting` JSON-LD first, then main-content extraction, then (optionally) headless rendering. Login walls are detected and the user is sent to paste instead. SSRF protection and rate limits apply.
- **Image input:** OCR runs in the browser (tesseract.js), so the image is never uploaded.
- **Extraction:** LLM with strict JSON schema output. Skill names are normalized against a taxonomy (ESCO / O*NET-style).
- **Scoring (hybrid and deterministic):** 0.55 required + 0.15 preferred + 0.15 experience + 0.10 domain + 0.05 education, with caps for critical gaps.
- **Resources:**
  - YouTube playlists are scored on channel quality, low duplication, engagement and recency, with an allow list and a block list.
  - Blogs are ranked by domain trust, with paywalls filtered out.
  - The LLM never invents URLs, and every link is health-checked.
  - YouTube quota is a constraint (search costs 100 units; the default is 10k/day), so results are precomputed and cached per skill.
- **Phases:** Foundations → MVP core → job input → roadmap → polish → later features.
- **Open decisions raised:** LLM approach, whether a serverless layer is acceptable, tech stack, and target audience.

---

### 8.4 Phase 2: Codebase built (answer to Prompt 2)

#### Key decisions
| Decision | Choice |
|---|---|
| Stack | Python 3.14 venv, **Django 6.0**, **SQLite**, vanilla JS (no build step), anthropic SDK 2.6 |
| What SQLite stores | **Public data only:** the skill taxonomy and the learning-resource cache. Never resumes or job text |
| Resume handling | In memory only (`MemoryFileUploadHandler`, 5 MB cap). Never written to disk or logged |
| Screenshot OCR | In the browser with tesseract.js 5.1.1 (jsDelivr), so the image never leaves the device |
| LLM | Optional. Claude `claude-opus-5-5` via `beta.messages.parse` (structured outputs with Pydantic), `effort: medium`, server-side refusal fallback (`fallbacks="default"`), prompt-injection-hardened system prompt, contact details redacted before sending |
| No API key | Rule-based heuristic extractor, so the app works fully without keys |
| Links | Only from the vetted SQLite cache. Labelled "search" links are shown when nothing vetted exists |
| User history | Browser `localStorage` only, with a "Delete all local data" button |
| Security | SSRF-safe fetcher, CSP, `Cache-Control: no-store` on the API, per-IP rate limits, all scraped and user content rendered with `textContent` |

#### Apps and files created in this chat
```
manage.py, requirements.txt, .env.example, .gitignore, README.md
skillmesh/   settings.py (privacy, upload, security and SKILLMESH config), urls.py, wsgi.py, asgi.py
taxonomy/    models.py (Skill: aliases, prerequisites, related, learn_hours), normalizer.py (alias index,
             longest match, safe word boundaries for C++/C#/.NET), signals.py, admin.py,
             data/skills.json (83 skills), management/commands/seed_taxonomy.py
resources/   models.py (LearningResource, Channel), quality.py (pure scoring functions), youtube.py,
             blogs.py, service.py (cache-first selection, live discovery), admin.py,
             data/curated.json (40 hand-picked free resources and 19 trusted channels),
             management/commands/seed_resources.py, refresh_resources.py, check_links.py, tests.py
analyzer/    net.py (SSRF-safe GET), documents.py (PDF/DOCX/TXT), privacy.py (PII redaction),
             jobpage.py (JSON-LD, main-content fallback, login-wall detection), heuristics.py, llm.py,
             extraction.py, scoring.py, roadmap.py, ratelimit.py, views.py, urls.py, tests.py
web/         views.py, urls.py, middleware.py (CSP, no-store), templates (base, index, privacy),
             static/web/app.css, app.js
```

#### API (as built)
| Endpoint | Purpose |
|---|---|
| `GET /api/health/` | Which optional features are on |
| `POST /api/resume/parse/` | File or text → profile (skills with evidence and "applied/listed" strength) |
| `POST /api/job/scrape/` | Public URL → job text (`422 login_required` for walled sites) |
| `POST /api/job/parse/` | Text → required/preferred skills, years, level, hard requirements |
| `POST /api/analyze/` | Edited job and profile → score report and roadmap |

#### Scoring details
- **Credit per wanted skill:**
  - Used in real work ("applied"): 1.0
  - Only listed: 0.75
  - Implied by a skill you hold (e.g. React implies JavaScript): 0.85
  - A related skill (e.g. MySQL when PostgreSQL is wanted): 0.45
- **Caps:**
  - At most 55 when fewer than 40% of required skills are evidenced.
  - At most 65 when experience is under half of what's required.
- **Verdicts:** Strong (≥80 with no critical gaps), Competitive (≥70), Stretch (≥50), Not yet (below 50).

#### Roadmap details
- Prerequisites you lack are pulled in automatically and ordered first (topological sort).
- Phases: Foundations → Close the required gaps → Stand out.
- Weeks are scheduled from the hours per week you choose.
- Each step has a "Prove it" portfolio project idea and up to 4 resources.

#### Fixes made during the build
- Removed ambiguous aliases (`rest`, `express`, `spring`, `solid`, `ts`) and stopped using slugs and 1–2 character names ("Go", "R") as matchable aliases.
- `years_required` now only counts numbers that appear near the word "experience".
- The content-farm penalty was strengthened: a steeper channel-reputation curve plus a penalty for mass-uploading channels.
- The JSON-LD minimum text length was lowered.
- Custom (non-taxonomy) skills now keep their slug correctly through the analyze endpoint.

#### Verification
- `python manage.py test`: **34 tests passed.**
- Browser end-to-end test with Playwright: upload resume → paste job → extract → analyze. It produced a score of 62 ("Stretch"), a skill matrix, and a 9-skill, 12-week roadmap with **0 console errors**.
- Database migrated and seeded (83 skills, 40 resources, 19 channels).

#### Not verified at that point
- **Live services:** Claude extraction, live YouTube search and Brave search never ran against the real services, because no API keys were provided.
- **Curated links:** the 40 links weren't health-checked. Run `python manage.py check_links`.
- **Git:** the folder isn't a git repository (no `git init` was done).

#### How to run
```bash
.venv\Scripts\activate
python manage.py runserver
# optional keys in .env: ANTHROPIC_API_KEY, YOUTUBE_API_KEY, BRAVE_SEARCH_API_KEY
```

---

### 8.5 Phase 3: Your change request (Prompt 3), status

#### Requested
1. **Skill-by-skill table:** a progress bar showing how much of each skill you have compared with the industry-level requirement.
2. **Roadmap export, with "3 options":**
   - **JSON:** import into a new in-browser tracking page called **"TutMesh"**.
   - **PDF:** a professional, good-looking export that helps the user keep a learning streak.
   - The third option was **not specified** (the message listed only 2).
3. **Roadmap redesign:** more modern and eye-catching.
   - An **Easy / Medium / Hard** level badge on the right side of each topic.
   - Resource **content details in a dropdown**, not just a bare link.
   - **"add two tab"**: the message ended here, so what the two tabs should be was **not specified**.

#### What happened
- I asked a clarifying question about the 3rd export format and the two tabs (options offered: Timeline/Checklist, Required/Nice-to-have, Roadmap/Resources, Videos/Reading; and .ics, Markdown, CSV, or JSON + PDF only). **You declined the question and interrupted**, so I stopped and made no changes.
- The dev server task then reported "failed (exit 255)". That was only because I'd stopped the server after testing.

#### Changes found on disk that were not made in this chat
While I was paused, files in the project changed outside this conversation. I didn't write or review these:
- **TutMesh page:** `web/views.py` (`tutmesh` view), `web/urls.py` (`/tutmesh/`), `web/templates/web/tutmesh.html`, `web/static/web/tutmesh.js`.
- **PDF export:** `analyzer/pdf.py`, `POST /api/roadmap/pdf/`, and `reportlab` added to `requirements.txt`.
- **GitHub analyzer:** `analyzer/github.py`, `analyzer/github_auth.py`, `/api/github/analyze/`, the `/auth/github/login|callback|logout/` routes, and `GITHUB_TOKEN` in `.env.example`.
- **Resources:**
  - `LearningResource.group` and `highlights()` (feeding the dropdown details), plus a new `SkillSyllabus` model (migration `0002_skillsyllabus.py`).
  - New modules `resources/topics.py`, `websearch.py` and `youtube_keyless.py`; keyless web search in `blogs.py`.
  - New commands `refresh_topics.py` and `seed_videos.py`, with data in `resources/data/video_candidates.json`.
  - `--pause` and `--missing-only` options on `refresh_resources`.
- **UI:**
  - Light/dark theme toggle (`web/static/web/theme.js`, `base.html`).
  - New `media.js` and `common.js`, and `analyzer/reader.py`.
  - CSP now allows the YouTube IFrame player and sandboxed content frames.
  - Edits to `index.html`, `app.js` and `app.css`.
- **Other files edited:** `analyzer/roadmap.py`, `scoring.py`, `views.py`, `net.py`, `tests.py`, `resources/service.py`, `curated.json`, `taxonomy/data/skills.json`, `skillmesh/settings.py`, `README.md`.
- **New top-level items:** `plan.md`, `SkillMesh AI job fit dashboard (fork).md`, and a `graphify-out/` folder (knowledge-graph output).

These are treated as the current state of the project. They haven't been reviewed or test-run in this chat.

---

### 8.6 Open items / next steps
1. Say what the **two roadmap tabs** should be, and whether there's a **3rd export format**.
2. Check whether the external changes above already cover the Prompt 3 features (TutMesh, PDF, progress bars, difficulty levels, dropdowns). If so, review them and run the test suite and a browser test.
3. Add API keys to `.env` and test live AI extraction and resource discovery.
4. Run `python manage.py check_links` to validate the curated resources.
5. Optionally run `git init` and make a first commit.

## 9. Merge notes (17 Nov 2026)

- **This file:** section 8 was added from `old/handoff.md`. `old/handoff.md` itself was not changed.
- **Knowledge graph:** `graphify-out/graph.json` is now a merge of `old/graphify-out` (first build, 10 Nov) and the 14 Nov build of the current code. Where both describe the same thing, the 14 Nov version is kept. Entries that exist only in the first build carry a `merged_from` field. `graphify-out/GRAPH_REPORT.md` has a "Merge Note" with the counts.
- **Pre-merge copies:** `/Volumes/MindHive/Coding/SkillMesh V2_backup_before_merge` holds `HANDOFF.md` and `graphify-out/` as they were before the merge.
- **Fork:** `SkillMesh V3` was copied from `SkillMesh V2` after this merge. `old/handoff.md`, `old/graphify-out` and the pre-merge copies are not in the fork; they stay in and next to `/Volumes/MindHive/Coding/SkillMesh V2`.
