"""Categorized n-gram keyword extractor with alias resolution and JD context snippets."""

from __future__ import annotations

import re

from src.models.ats_models import KeywordMatch, MatchStatus, SkillCategory
from src.utils.taxonomy import (
    STOPWORDS,
    all_canonical_terms,
    classify_term,
    get_aliases_for_canonical,
    get_display_name,
    normalize_term,
)


def _compile_term_pattern(term: str) -> re.Pattern[str]:
    """Build a boundary-safe case-insensitive regex for technical terms (handles C++, C#, .NET, CI/CD)."""
    escaped = re.escape(term)
    # Allow flexible whitespace for multi-word phrases
    escaped = re.sub(r"\\ ", r"\\s+", escaped)
    prefix = r"(?<![A-Za-z0-9_])" if term[0].isalnum() else r"(?<!\S)"
    suffix = r"(?![A-Za-z0-9_])" if term[-1].isalnum() else r"(?![A-Za-z0-9_])"
    return re.compile(f"{prefix}{escaped}{suffix}", re.IGNORECASE)


def _split_sentences(text: str) -> list[str]:
    """Split text into clean, readable sentences/bullet lines for context snippet lookup."""
    lines = re.split(r"[\r\n]+", text)
    sentences: list[str] = []
    for line in lines:
        cleaned = re.sub(r"^[\s•\-\*▪◦]+", "", line).strip()
        if not cleaned:
            continue
        parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", cleaned)
        for part in parts:
            s = part.strip()
            if s:
                sentences.append(s)
    return sentences


def _find_context_snippet(sentences: list[str], patterns: list[re.Pattern[str]]) -> str:
    """Return the first JD sentence matching any surface form of the keyword."""
    for sentence in sentences:
        for pat in patterns:
            if pat.search(sentence):
                if len(sentence) > 220:
                    return sentence[:217].rstrip() + "..."
                return sentence
    return ""


def _count_occurrences(text: str, patterns: list[re.Pattern[str]]) -> int:
    """Count non-overlapping occurrences across all surface forms of a canonical keyword."""
    if not text:
        return 0
    # Combine patterns longest-first so multi-word forms win over shorter aliases
    combined_source = "|".join(p.pattern for p in patterns)
    combined = re.compile(combined_source, re.IGNORECASE)
    return len(combined.findall(text))


def _build_recommendation(
    keyword: str,
    category: SkillCategory,
    status: MatchStatus,
    jd_count: int,
    resume_count: int,
) -> str:
    """Generate a concrete, actionable tailoring tip for the keyword."""
    if status == MatchStatus.MATCHED:
        return (
            f"Confirmed ({resume_count}x in resume vs. {jd_count}x in JD). "
            f"Keep '{keyword}' paired with measurable outcomes."
        )

    if status == MatchStatus.PARTIAL:
        return (
            f"Under-represented ({resume_count}x in resume vs. {jd_count}x in JD). "
            f"Reinforce '{keyword}' in 1-2 additional Experience bullets with concrete impact."
        )

    # MISSING
    if category == SkillCategory.HARD_SKILL:
        return (
            f"Add '{keyword}' to your Core Skills section and demonstrate hands-on usage "
            "in a recent Experience bullet with quantified results."
        )
    if category == SkillCategory.TOOL_PLATFORM:
        return (
            f"Add '{keyword}' to your Technical Tools / Stack section and mention the scale "
            "or workflow where you operated it."
        )
    if category == SkillCategory.CERTIFICATION:
        return (
            f"If you hold or are pursuing '{keyword}', list it prominently under Certifications "
            "with credential status or expected completion date."
        )
    if category == SkillCategory.SOFT_SKILL:
        return (
            f"Weave '{keyword}' naturally into a leadership or cross-team achievement bullet "
            "rather than listing it as an isolated buzzword."
        )
    return (
        f"Incorporate the domain term '{keyword}' into your Professional Summary or relevant "
        "project descriptions if it aligns with your background."
    )


def _extract_domain_candidates(jd_text: str, existing_keys: set[str]) -> list[tuple[str, str]]:
    """Extract significant capitalized/technical domain terms not already in the curated taxonomy."""
    candidates: dict[str, tuple[str, int]] = {}

    # 1. All-caps acronyms (2-6 chars, e.g., HIPAA, SOC2, GDPR, OAuth2, ERP, CRM)
    for match in re.finditer(r"\b[A-Z][A-Z0-9]{1,5}(?:-[A-Z0-9]{2,4})?\b", jd_text):
        raw = match.group(0)
        norm = normalize_term(raw)
        if (
            len(norm) < 2
            or norm in STOPWORDS
            or norm in existing_keys
            or raw.isdigit()
        ):
            continue
        prev_display, prev_cnt = candidates.get(norm, (raw, 0))
        candidates[norm] = (prev_display, prev_cnt + 1)

    # 2. CamelCase or dotted technical identifiers (e.g., OpenTelemetry, ClickHouse, FastAPI)
    for match in re.finditer(r"\b[A-Z][a-z]+[A-Z][A-Za-z0-9]+\b", jd_text):
        raw = match.group(0)
        norm = normalize_term(raw)
        if norm in STOPWORDS or norm in existing_keys:
            continue
        prev_display, prev_cnt = candidates.get(norm, (raw, 0))
        candidates[norm] = (prev_display, prev_cnt + 1)

    # Return only meaningful terms (prefer repeated or clearly technical ones, cap at 10)
    ranked = sorted(candidates.items(), key=lambda kv: (-kv[1][1], kv[0]))
    return [(norm, display) for norm, (display, _cnt) in ranked[:10]]


def extract_jd_keywords(jd_text: str, resume_text: str) -> list[KeywordMatch]:
    """Extract categorized keywords from JD text and match them against resume text."""
    if not jd_text or not jd_text.strip():
        return []

    sentences = _split_sentences(jd_text)
    canonical_map = all_canonical_terms()
    matches: list[KeywordMatch] = []
    seen_keys: set[str] = set()

    # 1. Scan all curated taxonomy terms (1-gram, 2-gram, 3-gram + aliases)
    for canonical_key in sorted(canonical_map.keys(), key=len, reverse=True):
        if canonical_key in seen_keys or canonical_key in STOPWORDS:
            continue
        surface_forms = get_aliases_for_canonical(canonical_key)
        patterns = [_compile_term_pattern(form) for form in surface_forms]

        jd_count = _count_occurrences(jd_text, patterns)
        if jd_count <= 0:
            continue

        seen_keys.add(canonical_key)
        resume_count = _count_occurrences(resume_text, patterns)
        category, weight = classify_term(canonical_key)
        display_name = get_display_name(canonical_key)

        if resume_count == 0:
            status = MatchStatus.MISSING
        elif jd_count >= 3 and resume_count == 1:
            status = MatchStatus.PARTIAL
        else:
            status = MatchStatus.MATCHED

        snippet = _find_context_snippet(sentences, patterns)
        recommendation = _build_recommendation(
            display_name, category, status, jd_count, resume_count
        )

        matches.append(
            KeywordMatch(
                keyword=display_name,
                normalized_key=canonical_key,
                category=category,
                weight=weight,
                jd_count=jd_count,
                resume_count=resume_count,
                status=status,
                jd_context_snippet=snippet,
                recommendation=recommendation,
            )
        )

    # 2. Extract significant domain-specific technical/acronym terms not in taxonomy
    for norm_key, display_raw in _extract_domain_candidates(jd_text, seen_keys):
        patterns = [_compile_term_pattern(display_raw)]
        jd_count = _count_occurrences(jd_text, patterns)
        if jd_count <= 0:
            continue
        seen_keys.add(norm_key)
        resume_count = _count_occurrences(resume_text, patterns)
        category, weight = classify_term(norm_key)

        if resume_count == 0:
            status = MatchStatus.MISSING
        elif jd_count >= 3 and resume_count == 1:
            status = MatchStatus.PARTIAL
        else:
            status = MatchStatus.MATCHED

        snippet = _find_context_snippet(sentences, patterns)
        recommendation = _build_recommendation(
            display_raw, category, status, jd_count, resume_count
        )

        matches.append(
            KeywordMatch(
                keyword=display_raw,
                normalized_key=norm_key,
                category=category,
                weight=weight,
                jd_count=jd_count,
                resume_count=resume_count,
                status=status,
                jd_context_snippet=snippet,
                recommendation=recommendation,
            )
        )

    # Sort: MISSING -> PARTIAL -> MATCHED, then by weight desc, jd_count desc, keyword asc
    status_order = {
        MatchStatus.MISSING: 0,
        MatchStatus.PARTIAL: 1,
        MatchStatus.MATCHED: 2,
    }
    matches.sort(
        key=lambda m: (status_order[m.status], -m.weight, -m.jd_count, m.keyword.lower())
    )
    return matches
