"""
Multi-job analysis: market demand across several postings, plus a
market-weighted learning roadmap.

Rules (deliberately simple and auditable):

* Each posting counts a skill once — required if the posting requires it,
  otherwise preferred. demand = postings asking / total postings.
* Aggregated gain for a skill = sum over postings of
  (1 - credit) x component weight x 100, divided by the number of postings.
  Dividing keeps it on the same 0-100 scale as a single analysis, so the
  roadmap's points-per-hour priority stays comparable.
* A skill evidenced (credit >= 0.75) in every posting produces no step.
"""
from __future__ import annotations

from . import scoring
from .roadmap import build_roadmap
from .scoring import WEIGHTS

MAX_JOBS = 10
MIN_GAIN = 0.1  # below this the gap is noise, not a step


def aggregate_multi(jobs: list[dict], profile: dict, hours_per_week: float = 10,
                    include_preferred: bool = True, resource_lookup=None) -> dict:
    total = len(jobs)
    if not total:
        raise ValueError("At least one job is required.")

    stats: dict[str, dict] = {}
    summaries: list[dict] = []

    for job in jobs:
        report = scoring.score(job, profile)
        summaries.append({
            "title": job.get("title") or "",
            "company": job.get("company") or "",
            "score": report["score"],
            "verdict": report["verdict"]["label"],
        })
        required_slugs = {r["slug"] for r in (report.get("required") or [])}
        preferred_slugs = {r["slug"] for r in (report.get("preferred") or [])} - required_slugs

        def unique_rows(rows):
            """One row per skill per posting (highest credit wins), so a
            duplicated entry can never double-count demand or gain."""
            best: dict[str, dict] = {}
            for r in rows:
                cur = best.get(r["slug"])
                if cur is None or float(r.get("credit") or 0) > float(cur.get("credit") or 0):
                    best[r["slug"]] = r
            return list(best.values())

        for kind, rows in (("required", unique_rows(report.get("required") or [])),
                           ("preferred", unique_rows(report.get("preferred") or []))):
            weight = WEIGHTS.get(kind, 0.0)
            for r in rows:
                slug = r["slug"]
                st = stats.setdefault(slug, {
                    "slug": slug, "name": r["name"],
                    "required_count": 0, "preferred_count": 0,
                    "gain_sum": 0.0, "min_credit": 1.0, "max_credit": 0.0,
                    "required_level": 0, "your_level": 0, "vias": [],
                })
                if slug in required_slugs:
                    # count once per posting; required wins over preferred
                    if kind == "required":
                        st["required_count"] += 1
                elif slug in preferred_slugs and kind == "preferred":
                    st["preferred_count"] += 1
                credit = float(r.get("credit") or 0.0)
                st["gain_sum"] += max(0.0, (1.0 - credit) * weight * 100.0)
                st["min_credit"] = min(st["min_credit"], credit)
                st["max_credit"] = max(st["max_credit"], credit)
                st["required_level"] = max(st["required_level"], int(r.get("required_level") or 0))
                st["your_level"] = max(st["your_level"], int(r.get("your_level") or 0))
                if r.get("via"):
                    st["vias"].append(r["via"])

    required_rows: list[dict] = []
    preferred_rows: list[dict] = []
    gain_override: dict[str, float] = {}
    step_meta: dict[str, dict] = {}
    demand: list[dict] = []

    for st in stats.values():
        asked = st["required_count"] + st["preferred_count"]
        if not asked:
            continue
        agg_gain = st["gain_sum"] / total
        demand.append({
            "slug": st["slug"],
            "name": st["name"],
            "asked_in": asked,
            "jobs_total": total,
            "demand": round(asked / total, 2),
            "required_count": st["required_count"],
            "preferred_count": st["preferred_count"],
            "has": st["max_credit"] >= 0.75,
            "score_gain": round(agg_gain, 1),
        })
        if agg_gain < MIN_GAIN:
            continue
        kind_required = st["required_count"] > 0
        if not kind_required and not include_preferred:
            continue
        row = {
            "slug": st["slug"],
            "name": st["name"],
            "known": True,
            "status": "missing" if st["min_credit"] <= 0.05 else "partial",
            "credit": st["min_credit"],
            "your_level": st["your_level"],
            "required_level": st["required_level"],
            "via": (st["vias"][0] if st["vias"] else None),
            "demand": asked,
        }
        (required_rows if kind_required else preferred_rows).append(row)
        gain_override[st["slug"]] = agg_gain
        step_meta[st["slug"]] = {
            "demand": round(asked / total, 2),
            "asked_in": asked,
            "jobs_total": total,
            "required_count": st["required_count"],
            "preferred_count": st["preferred_count"],
        }

    demand.sort(key=lambda d: (-d["asked_in"], not d["has"], d["name"].lower()))
    score_result = {"required": required_rows, "preferred": preferred_rows}
    plan = build_roadmap(
        score_result, profile, hours_per_week=hours_per_week,
        include_preferred=include_preferred, resource_lookup=resource_lookup,
        gain_override=gain_override, step_meta=step_meta,
    )

    scores = [s["score"] for s in summaries]
    return {
        "job_count": total,
        "jobs": summaries,
        "average_score": round(sum(scores) / total, 1) if scores else 0,
        "demand": demand,
        "roadmap": plan,
        "hours_per_week": hours_per_week,
    }
