"""
Orchestrates extraction (LLM first, heuristics as fallback) and normalises
all skill names onto the taxonomy so matching is deterministic.

Successful LLM extractions are cached so repeat analyses answer in
milliseconds. The cache is de-identified by construction (see analyzer.models):
keys are hashes of the PII-redacted text and cached profiles have their resume
evidence quotes stripped. Raw documents are never stored. Set
EXTRACTION_CACHE=0 to return the endpoints to strict statelessness.
"""
from __future__ import annotations

import hashlib
import logging
import random
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from taxonomy.normalizer import get_index

from . import heuristics, llm
from .models import AnalyzedDocument
from .privacy import redact_pii

log = logging.getLogger(__name__)

CACHE_RETENTION_DAYS = 30


def _cache_enabled() -> bool:
    return settings.SKILLMESH.get("EXTRACTION_CACHE", True)


def _fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "ignore")).hexdigest()


def _cache_get(kind: str, fp: str) -> dict | None:
    if not _cache_enabled():
        return None
    try:
        # atomic() keeps a missing table (fresh deploy before migrate) from
        # poisoning the connection: the error rolls back to a savepoint.
        with transaction.atomic():
            row = AnalyzedDocument.objects.filter(kind=kind, fingerprint=fp).first()
    except Exception:
        log.warning("Extraction cache read failed; continuing without cache.")
        return None
    return row.payload if row else None


def _cache_put(kind: str, fp: str, payload: dict) -> None:
    if not _cache_enabled():
        return
    try:
        with transaction.atomic():
            AnalyzedDocument.objects.get_or_create(
                kind=kind, fingerprint=fp, defaults={"payload": payload})
            # Opportunistic retention (~1 in 64 writes) so the table cannot grow unbounded.
            if random.randint(1, 64) == 1:
                cutoff = timezone.now() - timedelta(days=CACHE_RETENTION_DAYS)
                AnalyzedDocument.objects.filter(created_at__lt=cutoff).delete()
    except Exception:
        log.warning("Extraction cache write failed; ignoring.")


def _cacheable_profile(profile: dict) -> dict:
    """Cache matching semantics, not resume quotes."""
    out = dict(profile)
    out["skills"] = [{**s, "evidence": ""} for s in profile.get("skills") or []]
    return out


def _norm_skill_list(names: list[str]) -> list[dict]:
    idx = get_index()
    out, seen = [], set()
    for raw in names or []:
        slug, name, known = idx.normalize(str(raw))
        if not slug or slug in seen:
            continue
        seen.add(slug)
        out.append({"slug": slug, "name": name, "known": known})
    return out


def normalize_job(data: dict, source: str) -> dict:
    required = _norm_skill_list(data.get("required_skills", []))
    req_slugs = {s["slug"] for s in required}
    preferred = [s for s in _norm_skill_list(data.get("preferred_skills", [])) if s["slug"] not in req_slugs]
    return {
        "title": (data.get("title") or "").strip(),
        "company": (data.get("company") or "").strip(),
        "seniority": data.get("seniority") or "unknown",
        "years_required": max(0, int(data.get("years_required") or 0)),
        "education": data.get("education") or "",
        "domain": (data.get("domain") or "").strip(),
        "hard_requirements": [h for h in (data.get("hard_requirements") or []) if h][:10],
        "summary": (data.get("summary") or "").strip(),
        "required": required,
        "preferred": preferred,
        "source": source,
    }


def normalize_profile(data: dict, source: str) -> dict:
    idx = get_index()
    skills, by_slug = [], {}
    for s in data.get("skills") or []:
        raw = s.get("name", "") if isinstance(s, dict) else str(s)
        slug, name, known = idx.normalize(raw)
        if not slug:
            continue
        strength = (s.get("strength") if isinstance(s, dict) else None) or "listed"
        evidence = (s.get("evidence") if isinstance(s, dict) else "") or ""
        if slug in by_slug:
            if strength == "applied":
                by_slug[slug].update(strength="applied", evidence=evidence or by_slug[slug]["evidence"])
            continue
        entry = {"slug": slug, "name": name, "known": known, "strength": strength, "evidence": evidence[:240]}
        by_slug[slug] = entry
        skills.append(entry)
    return {
        "headline": (data.get("headline") or "").strip(),
        "seniority": data.get("seniority") or "unknown",
        "years_experience": max(0, int(data.get("years_experience") or 0)),
        "education": data.get("education") or "",
        "domains": [d for d in (data.get("domains") or []) if d][:8],
        "skills": skills,
        "source": source,
    }


def _prepare(text: str) -> str:
    return redact_pii(text) if settings.SKILLMESH.get("REDACT_PII", True) else text


def analyze_job_text(text: str) -> dict:
    prepared = _prepare(text)
    fp = _fingerprint(prepared)
    hit = _cache_get(AnalyzedDocument.Kind.JOB, fp)
    if hit is not None:
        return {**hit, "cached": True}
    try:
        data = llm.extract_job(prepared)
        job = normalize_job(data, "llm")
        if job["required"] or job["preferred"]:
            _cache_put(AnalyzedDocument.Kind.JOB, fp, job)
            return job
    except llm.LLMUnavailable:
        pass
    return normalize_job(heuristics.extract_job(text), "heuristic")


def analyze_resume_text(text: str) -> dict:
    prepared = _prepare(text)
    fp = _fingerprint(prepared)
    hit = _cache_get(AnalyzedDocument.Kind.PROFILE, fp)
    if hit is not None:
        return {**hit, "cached": True}
    try:
        data = llm.extract_profile(prepared)
        profile = normalize_profile(data, "llm")
        if profile["skills"]:
            _cache_put(AnalyzedDocument.Kind.PROFILE, fp, _cacheable_profile(profile))
            return profile
    except llm.LLMUnavailable:
        pass
    return normalize_profile(heuristics.extract_profile(text), "heuristic")
