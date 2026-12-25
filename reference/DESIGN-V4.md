# Design pass v4 — “The Ledger”

Reference for the app-surface revamp. The product’s promise is *evidence, not guesswork*, so the
interface is built as a public record: claims, proof, status stamps, and one next action. This pass
implements the system already specified in `reference/BRAND.md`; it does not introduce a new brand.

## Direction

**Audience:** students and early-career developers checking a real posting, plus career switchers.
**Job of the screen:** show what the role asks for, what the person can prove, and the shortest path
to close the gap — without overclaiming.

The memorable device is the **evidence ledger**: hairline rows, a score gauge with tick marks, and
status stamps. Brass is reserved for verified evidence only. Empty states use a woven mesh mark
(threads → fabric), not an illustration or mascot.

## Tokens

| Role | Value |
|---|---|
| Ink | `#0d2b2e` (sidebar, hero panels) |
| Paper | `#f0f4f3` (page) |
| Surface | `#ffffff` / recessed `#f5f8f7` |
| Teal | `#0d7377` (actions, threads, focus) |
| Mint | `#e0f0ec` (soft fills, selected states) |
| Brass | `#755614` on `#f4ebdc` (verified only) |
| Warn / bad | `#b45309` / `#dc2626` |

Radii: 8 controls, 12 cards, 16 sheets. Borders first; no decorative shadows. No gradients except
inside data visualisation (the gauge is a flat stroke).

## Type

- **Bricolage Grotesque** 600/700/800 — display, page titles, card titles.
- **Public Sans** 400–700 — UI, body, labels, buttons.
- **IBM Plex Mono** 400/500/600 — scores, hours, weeks, dates, counts only. Never for eyebrows.

Sentence case everywhere. The only all-caps element is the status stamp: `VERIFIED`, `CLAIMED`,
`PARTIAL`, `GAP`, `READY`. Stamps are Plex Mono 10.5px, 1px border, rotated −1.5°.

## Layout

- Sidebar 260px; navigation is not a sequence, so the 01/02/03 markers are gone. Active item gets a
  2px teal thread and a quiet wash.
- Page header: sentence-case eyebrow with a 22px rule, 2.7rem display title, 62ch subtitle.
- Results: one fit sheet (gauge + verdict + summary, then skill-evidence ledger and score ledger),
  an actions band, then the roadmap preview in ledger columns.
- Roadmap: summary strip with three hairline stats, phases with sentence-case labels, numbered step
  cards (a real sequence), proof project, resource bar, learning checklist.
- TutMesh: roadmap sheet, streak strip, activity ledger (metrics + full-width heatmap), steps with
  collapsible resources and notes.
- History: ledger table; fit score + verdict stamp; a “Next step” sub-row with delete.
- Verify: two-column layout with a sticky “What this proves” rail.

## Motion

One orchestrated moment: on the first results view, the gauge draws and ledger rows stamp in
(45ms stagger, 280ms each, cubic-bezier(.2,.7,.2,1)). Once per session via `sm:fitSeen`.
`prefers-reduced-motion` disables the animation and renders the final state. Everything else is a
120–160ms response to a user action.

## Copy rules applied

- No middle-dot meta strings; commas or separate spans with hairline dividers.
- No ALL-CAPS labels outside stamps.
- No CTA arrows.
- Numbers carry units: “96 hours”, “12 weeks at 8 h/week”.
- Empty states state the first action; errors state the fix.
- Difficulty is a label (“Medium”), not a stamp.

## Verification

- Django tests: **95/95**.
- Playwright mobile audit: **15/15 routes**, 0 console errors, 0px overflow, including `/roadmap/`
  and `/result/`.
- Widths checked: 1440, 390, 320. Dark mode checked on analyzer, results, roadmap, TutMesh.
- Screenshots: `reference/audit/design-compare/cur-*.png`, dark and mobile in `reference/audit/shots/`.

## Files

- `web/static/web/app-v4.css` — the v4 layer (tokens, ledger, stamps, responsive, motion).
- `web/static/web/app.js` — results ledger, multi-job result tidy-up.
- `web/static/web/roadmap.js`, `tutmesh.js`, `history.js`, `quiz.js`, `common.js` — stamp helper and
  sentence-case/meta updates.
- `web/templates/web/base.html`, `index.html`, `tutmesh.html`, `history.html`, `quiz.html` — shell,
  icons, mesh marks, copy.
