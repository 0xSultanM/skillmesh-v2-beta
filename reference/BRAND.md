# SkillMesh AI — Brand & Design System (Phase A)

**Version:** 1.0 · 2026-12-27
**Status:** Proposal for review — no template changes until approved
**Owner doc for:** Phase B (marketing pages), Phase C (in-app refresh), Phase D (Playwright verification)

---

## 1. Brand essence

**What it is.** SkillMesh AI is career intelligence with a receipt. It assesses you against a real job, shows the evidence behind every number, and hands you a prerequisite-ordered plan to close the gap.

**The name, read literally.** A *mesh* is many threads woven into one fabric. SkillMesh weaves many threads of evidence — resume claims, public code, assessments, projects — into one credible claim about a person. That is the whole visual territory: **threads, weaving, ledgers, stamps, verification.** Not "AI sparkles."

**Positioning line (used on the homepage, not as a logo lockup):**
> Your next job, with the receipts.

**Tagline (kept from submission):** From Skill Gaps to Career Goals.
**Product description (one sentence):** Explainable, privacy-first career intelligence: know your fit, see the evidence, close the gap.

**Audience.** Students and early-career developers (Bangladesh + global), career switchers, and — secondarily — recruiters who will pay for verified readiness.

**Brand attributes, in priority order:**

| Attribute | Means | Must never feel |
|---|---|---|
| Credible | every claim traceable to evidence | boastful, salesy |
| Precise | numbers, sources, states | vague, hedged |
| Private by default | no accounts needed, no data hoarding | surveillance-y, enterprise-cold |
| Patient | a plan, not a hustle-culture pep talk | hypey, urgent, "grind" |

**What this brand is not:** a generic AI startup (purple gradients, sparkle icons), a course marketplace (stock handshakes, smiling students), a gamified toy (confetti, cartoon mascots), or an enterprise compliance vendor (grey grid, "synergy").

---

## 2. Logo & wordmark

- **Wordmark:** `SkillMesh` set in Bricolage Grotesque 700, tracking −2%, with `AI` as a suffix in IBM Plex Mono 600 at 0.62× the cap height, baseline-aligned, separated by a hair space. No icon lockup required; the wordmark carries the brand.
- **Favicon / app tile:** keep the existing rounded-square tile (32px, radius 8) in `--ink` (#0d2b2e) with a white `S` in Bricolage 800. Optional single brass dot (3px) at the tile's lower-right as the "verified" seed — use only at ≥32px.
- **Clear space:** cap height × 1 around the wordmark; never place over imagery; never outline, shadow, or gradient it.
- **Don't:** abbreviate to "SM," add a tagline to the mark, rotate it, or animate it.

---

## 3. Color

The existing teal/mint palette is kept (brand equity from the V2 work and the hackathon deck) and sharpened. Two additions: **paper/ink naming** for the neutral surfaces, and one new accent with a semantic job.

### Raw palette

| Token | Light | Dark | Role |
|---|---|---|---|
| `--ink` | `#0d2b2e` | `#061212` | Deepest surface (sidebar, hero panels, footer) |
| `--paper` | `#f0f4f3` | `#0a1a1a` | Page background |
| `--surface` | `#ffffff` | `#12292a` | Cards, sheets |
| `--surface-2` | `#f5f8f7` | `#1a3334` | Recessed areas, table stripes |
| `--teal` | `#0d7377` | `#14b8a6` | Primary action, links, thread lines |
| `--teal-ink` | `#0a5a5e` | `#0d9488` | Hover/pressed |
| `--mint` | `#e0f0ec` | `#0d3330` | Primary soft fills, selected states |
| `--sage` | `#7fb5a8` | `#5eead4` | Secondary accent, chart companion |
| `--text` | `#1a2e2e` | `#e0f0ec` | Body |
| `--text-2` | `#4a6a68` | `#a0c0bc` | Secondary text |
| `--muted` | `#57716f` | `#7a9a98` | Disabled, meta (light value darkened to pass AA — measured 4.7:1 on paper) |
| `--border` | `#d0ddd9` | `#1e3d3e` | Structural rules |
| `--border-2` | `#e0ebe8` | `#2a4a4b` | Hairlines inside groups |
| **`--brass`** | **`#755614`** | **`#d9b25f`** | **Verified evidence only** (light value darkened: 5.7:1 on brass-soft) |
| `--brass-soft` | `#f4ebdc` | `#2e2513` | Verified badge fill |
| `--good` | `#0d7377` | `#14b8a6` | Positive deltas |
| `--warn` | `#b45309` | `#fbbf24` | Caution states |
| `--bad` | `#dc2626` | `#f87171` | Destructive, failed checks |

### Why brass exists (the one deliberate new idea)

A verification stamp on a document is not neon, not a gradient — it's ink or foil. **Brass is the color of a seal, a medal, a credential.** It appears *only* where the product is asserting verified evidence: verified skill badges, passport tiers, "confirmed by code" chips, the verification page. If brass shows up anywhere decorative, it's a bug. Everything else stays teal.

### Rules

- One accent per view: teal **or** brass, never both competing for attention.
- No gradients as decoration. A gradient is allowed only inside a data visualization.
- Text on photos: never. Photos: only on the homepage story band, and only if they're genuinely useful (default: no photos).
- Every text/background pair ships only after a contrast check (target ≥ 4.5:1 body, ≥ 3:1 large text). Measured after the first specimen render: brass-on-soft 4.13:1 → adjusted to `#755614` (5.7:1); muted-on-white 3.0:1 → adjusted to `#57716f` (4.7:1 paper, 5.2:1 white). All remaining pairs pass AA.

---

## 4. Typography

Three faces, each with a job; all open-licensed (OFL), all **self-hosted** (see §10).

| Role | Face | Weights | Why |
|---|---|---|---|
| Display & headings | **Bricolage Grotesque** | 500 / 700 / 800 | A constructed, slightly off-grid grotesque — reads as a mesh: irregular on purpose, engineered underneath. Not Inter, not Space Grotesk. |
| Body & UI | **Public Sans** | 400 / 500 / 600 / 700 | Designed for public documents. This is a *credential* product; the body voice should feel like a well-set official page, not a startup blog. |
| Data & evidence | **IBM Plex Mono** | 400 / 500 / 600 | Scores, levels, hours, IDs, source labels. Monospace is used *because the content is data*, not as costume. |

**Fallbacks:** `"Bricolage Grotesque", "Trebuchet MS", sans-serif` · `"Public Sans", "Segoe UI", system-ui, sans-serif` · `"IBM Plex Mono", ui-monospace, monospace`.

### Scale (marketing surface)

| Token | Size / line | Face | Use |
|---|---|---|---|
| `display-hero` | 56 / 1.04, tracking −3% | Bricolage 700 | Homepage headline only |
| `display-xl` | 96 / 0.95 | Plex Mono 600, tabular | The hero *score numeral* |
| `h1` | 44 / 1.1 | Bricolage 700 | Page titles |
| `h2` | 32 / 1.15 | Bricolage 700 | Section heads |
| `h3` | 24 / 1.25 | Bricolage 600 | Card/step titles |
| `h4` | 19 / 1.3 | Bricolage 600 | Sub-heads |
| `body-lg` | 18 / 1.6 | Public Sans 400 | Lead paragraphs |
| `body` | 16 / 1.6 | Public Sans 400 | Default |
| `small` | 14 / 1.5 | Public Sans 400 | Fine print, captions |
| `micro` | 12.5 / 1.4 | Public Sans 500 | Field labels, table heads |
| `data` | 14 / 1.4 | Plex Mono 500, tabular | Numbers, levels, timestamps |

**App surface keeps its current density** (15px body) — the marketing pages may breathe at 16–18px.

### Typography rules

- Line length 60–75 characters for body; never full-width paragraphs on wide screens.
- Sentence case everywhere, including buttons and headings.
- **No all-caps labels or eyebrow text.** The single exception is the **stamp badge** (see §6) where capitals are part of the object's identity.
- Never emphasize a single word with color/italic inside a headline. Emphasis is done by sentence structure or a separate line.
- Numbers in running text use Public Sans with tabular figures; numbers in evidence contexts use Plex Mono.

---

## 5. Layout

**Marketing pages:** 1120px container, 12-column grid, 24px gutters, left-aligned throughout. Asymmetric splits (7/5, 8/4) are the default; centered stacks only for single-sentence statements. Max content width for prose: 720px.

**App:** existing sidebar shell (260px) stays. Phase C only swaps tokens/type; no structural redesign.

**Spacing scale:** 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96. Section rhythm on marketing pages: 96px top/bottom desktop, 64px mobile.

**Radii:** 8 (inputs, chips) / 12 (cards, buttons) / 16 (sheets, hero panels). Pills (999) only for badges.

**Shadows:** border-first design. Elevation = 1px `--border` + the existing tinted shadow, used only on interactive/hover states. No floating card stacks.

### The signature device — "The Evidence Ledger"

This is the one memorable element, and the homepage is built around it. It replaces the standard "big number + gradient + three stats" hero.

```
┌──────────────────────────────────────────────────────────────────┐
│  FIT SCORE                                              ┌──────┐ │
│  ┌──────┐   Senior Backend Engineer · Acme Corp         │ 68   │ │  ← Plex Mono numeral,
│  │ 68   │   ─────────────────────────────────           │ /100 │ │    claim/proof ledger
│  └──────┘   9 of 12 required skills evidenced           └──────┘ │
│                                                                  │
│  claim                          proof                 status     │
│  ──────────────────────────────────────────────────────────────  │
│  Python              ● applied · 6 yrs · GitHub ✓    [VERIFIED]  │
│  PostgreSQL          ● applied · schema design        [VERIFIED]  │
│  Docker              ○ listed only                    [CLAIMED]   │
│  Kubernetes          — no evidence                    [GAP]       │
│  ──────────────────────────────────────────────────────────────  │
│  Next: close 2 required gaps — 14 weeks · 8h/week     [ROADMAP]  │
└──────────────────────────────────────────────────────────────────┘
```

Rules: rows are separated by 1px hairlines, never boxed into individual cards. Status stamps are the only all-caps element, 1px brass border, 12.5px Plex Mono with 6% tracking, rotated −1.5° (maximum), never colored fills except `--brass-soft`. Thread lines: 1px teal rules with 4px dots only in the hero, connecting the score numeral to the ledger; nowhere else.

The homepage hero is **this artifact with real (or clearly labelled sample) data** — the product demonstrating itself. Headline sits above it, one sentence, ≤ 12 words.

---

## 6. Components

| Component | Spec |
|---|---|
| **Primary button** | `--teal` fill, white text, radius 12, 44px min height, Public Sans 600 15px. Hover `--teal-ink`; focus ring 2px teal, 2px offset. |
| **Secondary** | 1px `--border`, transparent fill, `--text` label; hover `--surface-2`. |
| **Stamp badge** | The only caps: `VERIFIED` (brass border/text), `CLAIMED` (muted border, `--text-2`), `GAP` (bad border), `PLANNED` (warn). Plex Mono 500 12.5px. |
| **Skill level chip** | Plex Mono tabular numeral + 1-word label, `--surface-2` fill, no border. |
| **Card** | Used for *discrete objects only* (a job, a roadmap phase, a tier). 1px `--border`, radius 12, padding 24. Never for layout grouping of arbitrary blurb grids. |
| **Form field** | Label `micro` above, 1px border, radius 8, 44px height, error text `--bad` below field, never a toast-only error. |
| **Empty state** | One sentence of what to do: "No analysis yet. Start with your resume or a job link." + primary action. |
| **Error state** | What happened + how to fix, in the interface's voice. No apologies, no vague "something went wrong." |

---

## 7. Motion

One orchestrated moment on the homepage: on load, the ledger rows stamp in sequentially (opacity 0→1, scale 0.98→1, 40ms stagger, 240ms each, cubic-bezier(0.2, 0.7, 0.2, 1)), once per session (sessionStorage flag). Nothing else animates on scroll. All transitions are responses to user action (expand, hover, copy-confirm) at 120–160ms. `prefers-reduced-motion: reduce` disables the stamp and all transforms.

---

## 8. Voice & copy

- Active voice; buttons say what they do: **Analyze my fit** (→ produces "Fit score"), **Copy proof link**, **Start learning plan**.
- One name per action across the flow: the button "Analyze my fit" leads to a page headed "Your fit", and the PDF is "Fit report".
- Describe, don't sell: "Explainable scoring — each number links to its evidence" beats "Revolutionary AI".
- Numbers carry units and sources: "14 weeks at 8 h/week", "83 skills in the taxonomy", "Confirmed by your GitHub".
- Errors: state the fix. Empty: state the first action.
- **Banned words:** unleash, supercharge, revolutionary, cut through the noise, 10x, game-changer, seamless, empower (as a verb).
- Emoji: none in interface chrome. Seeded docs content may keep existing ones until the Phase B copy pass.

---

## 9. Accessibility

- WCAG 2.2 AA: 4.5:1 body text, 3:1 large text and UI borders that convey state.
- Focus visible everywhere: 2px `--teal`, 2px offset, never removed.
- Keyboard-complete: nav, ledger (if interactive), forms, dark-mode toggle.
- `prefers-reduced-motion` honored everywhere.
- 200% zoom and 320px width must not clip or overlap.
- Dark mode is a first-class theme (already exists via `data-theme="dark"`), not an afterthought.

---

## 10. Implementation notes (Phase B/C)

1. **Fonts, self-hosted.** Place OFL `.woff2` files in `web/static/web/fonts/` and declare `@font-face` in the CSS. This satisfies the existing CSP (`font-src 'self'`) with **zero** third-party requests — a genuine privacy improvement over the current Google Fonts `<link>` (which the CSP already blocks in production; see the bug note below). Bundles needed: Bricolage Grotesque (variable or 500/700/800), Public Sans (400/500/600/700), IBM Plex Mono (400/500/600). Subset to Latin; add Noto Sans Bengali later only when Bangla localization ships.
2. **Token migration.** Extend the existing `:root` in `app.css`: add `--font-display`, `--font-body`, `--font-mono`, `--brass`, `--brass-soft`; map existing `--font` → body, `--primary` → teal. No renames that break current rules; additive first.
3. **Known bug to fix in Phase B:** `web/templates/web/base.html` and `docs/templates/docs/base.html` load Google Fonts, blocked by `style-src 'self'` — remove those links, replace with self-hosted faces.
4. **Docs module** (`docs.css`) gets the same tokens in Phase C to avoid two visual dialects.
5. **Files this phase produces:** this document, a visual specimen (`reference/brand-specimen.html`), and the font files in `reference/fonts/` — all gitignored, nothing shipped.

---

## 11. Self-critique (why this isn't the default output)

| Default I avoided | What this system does instead |
|---|---|
| Inter/Space Grotesk everywhere | Public Sans (public-document voice) + Bricolage (constructed) + Plex Mono (data only) |
| Hero = big number + gradient + three stat cards | Hero = the actual product artifact (score + evidence ledger) |
| Uniform rounded card grid | Hairline ledger rows; cards reserved for discrete objects |
| Terracotta/orange accent on cream | Teal ink system with a *semantic* brass accent (verification only) |
| ALL-CAPS eyebrows, middle-dot meta, "→" CTAs | Sentence-case everything except stamps, which are objects |
| Decorative gradients, scroll animations | One load orchestration; motion only as response |
| Generic startup copy | Descriptive claims with units, sources, and next actions |

**Residual risks called out honestly:** brass must not creep into decoration (it loses meaning); Bricolage needs careful optical sizing at small sizes (never below 19px); the ledger hero is strong but must degrade gracefully to static content for no-JS/slow connections.

---

## 12. Open questions for the owner

1. **Brass accent:** approve as the single verified-evidence color? (Alternative: keep verification teal-on-teal and drop brass entirely — more conservative, slightly less distinctive.)
2. **Homepage sample data:** the hero ledger will show a *labelled sample analysis* ("Sample — Senior Backend Engineer") until server-side rendering of real data is wired. Acceptable?
3. **Bangla:** confirm Noto Sans Bengali is deferred to localization phase (no impact on Phase A).
