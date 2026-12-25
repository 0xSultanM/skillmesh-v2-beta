# SkillMesh — graph & working snapshot

This is a **standalone snapshot branch**. It is an orphan branch: it has no
shared history with `main` and **must never be merged into `main`**.

Created 2026-12-25 from the production state (`308ecc9`) for cross-device work.

## What is here

### Graph
- `graphify-out/graph.json` — 1,256 nodes, 2,480 edges
- `graphify-out/graph.html` — interactive graph (open directly in a browser)
- `graphify-out/GRAPH_REPORT.md` — audit report, communities, God Nodes
- `graphify-out/.graphify_labels.json` — 77 community labels
- `graphify-out/manifest.json`, `cost.json` — incremental state and run log

Graph health: 6 self-loop edges flagged; no dangling, missing, or collapsed
edges. 398 nodes and 820 edges were added in this update.

### Design and operations
- `reference/BRAND.md`, `DESIGN-V4.md`, `OPS.md`, `HANDOFF.md`
- `reference/brand-specimen.html`
- `reference/V2-designs/` — the 20 V2 design references
- `reference/audit/*.py` — Playwright audit/capture scripts
- `reference/audit/report.json`
- `reference/audit/design-compare/` — current-vs-design screenshots
- `reference/audit/skillhive/` — the SkillHive reference screenshots

## What is intentionally excluded

- `reference/quiz-review/` — contains quiz answer keys. Keep it local/private.
- `reference/audit/shots/` — 27 MB of regenerable audit screenshots.
- `graphify-out/cache/` — can be rebuilt.
- `graphify-out/.graphify_python` and `.graphify_root` — machine-specific paths.
- `.venv/`, `.env.local`, `db.sqlite3`, and every credential/secret file.

## Using the graph on another device

1. Put this snapshot beside (or over) the project working copy.
2. Open `graphify-out/graph.html` in a browser; no server is needed.
3. To query or update the graph, run `/graphify update .` from the project root.
   Graphify will recreate its machine-specific interpreter/root files.
4. The source project is `J:\OpenCode\SkillMesh\SkillMesh\deployment\v2-beta` on
   the original device. Adjust paths after cloning elsewhere.

## Branch rule

This branch is **not** part of the release flow. Do not merge it into `main`,
do not use it as a base for production work, and do not push credentials into it.
