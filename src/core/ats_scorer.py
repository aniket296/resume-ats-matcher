"""Weighted multi-factor ATS scoring engine with pure-Python TF-IDF cosine similarity."""

from __future__ import annotations

import math
import re
from collections import Counter

from src.core.keyword_extractor import extract_jd_keywords
from src.models.ats_models import (
    AtsAnalysisResult,
    KeywordMatch,
    MatchStatus,
    ParsedDocument,
    SkillCategory,
    StructuralCheck,
    VariantComparison,
)
from src.utils.logger import get_logger
from src.utils.taxonomy import STOPWORDS

logger = get_logger("ats_scorer")

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9\+\#\.\-/]*", re.IGNORECASE)


def _tokenize(text: str) -> list[str]:
    """Tokenize text into normalized content tokens excluding stopwords."""
    tokens: list[str] = []
    for raw in _TOKEN_RE.findall(text.lower()):
        tok = raw.strip(".-/")
        if len(tok) < 2 or tok in STOPWORDS or tok.isdigit():
            continue
        tokens.append(tok)
    return tokens


def compute_tfidf_cosine(text_a: str, text_b: str) -> float:
    """Compute pure-Python smoothed TF-IDF cosine similarity scaled to [0.0, 100.0]."""
    tokens_a = _tokenize(text_a)
    tokens_b = _tokenize(text_b)
    if not tokens_a or not tokens_b:
        return 0.0

    tf_a = Counter(tokens_a)
    tf_b = Counter(tokens_b)
    vocab = set(tf_a.keys()) | set(tf_b.keys())

    # Smoothed IDF across 2 documents: log((N + 1) / (df + 1)) + 1.0
    n_docs = 2
    vec_a: dict[str, float] = {}
    vec_b: dict[str, float] = {}

    for term in vocab:
        df = (1 if term in tf_a else 0) + (1 if term in tf_b else 0)
        idf = math.log((n_docs + 1) / (df + 1)) + 1.0
        if term in tf_a:
            vec_a[term] = (1.0 + math.log(tf_a[term])) * idf
        if term in tf_b:
            vec_b[term] = (1.0 + math.log(tf_b[term])) * idf

    dot = sum(vec_a[t] * vec_b[t] for t in (set(vec_a.keys()) & set(vec_b.keys())))
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    cosine = dot / (norm_a * norm_b)
    return round(max(0.0, min(100.0, cosine * 100.0)), 1)


def _category_coverage(matches: list[KeywordMatch]) -> float | None:
    """Compute weighted coverage percentage [0.0, 100.0] for a subset of KeywordMatch items."""
    if not matches:
        return None

    total_weight = 0.0
    earned_weight = 0.0
    for kw in matches:
        # Slightly emphasize terms repeated multiple times in the JD
        effective_weight = kw.weight * (1.0 + 0.1 * min(kw.jd_count - 1, 5))
        total_weight += effective_weight
        if kw.status == MatchStatus.MATCHED:
            earned_weight += effective_weight
        elif kw.status == MatchStatus.PARTIAL:
            earned_weight += effective_weight * 0.55

    if total_weight <= 0.0:
        return None
    return round((earned_weight / total_weight) * 100.0, 1)


def _run_structural_audit(resume_doc: ParsedDocument) -> list[StructuralCheck]:
    """Invoke structural auditor if available."""
    try:
        from src.core.structure_auditor import audit_resume_structure
    except ImportError:
        return []
    return audit_resume_structure(resume_doc)


def analyze_ats_match(
    resume_doc: ParsedDocument,
    jd_doc: ParsedDocument,
) -> AtsAnalysisResult:
    """Compute a complete weighted multi-factor ATS compatibility analysis."""
    logger.info("Running ATS match: resume='%s' vs jd='%s'", resume_doc.file_name, jd_doc.file_name)

    keyword_matches = extract_jd_keywords(jd_doc.raw_text, resume_doc.raw_text)
    structural_checks = _run_structural_audit(resume_doc)
    semantic_score = compute_tfidf_cosine(resume_doc.raw_text, jd_doc.raw_text)

    hard_kws = [k for k in keyword_matches if k.category == SkillCategory.HARD_SKILL]
    tool_cert_kws = [
        k
        for k in keyword_matches
        if k.category in (SkillCategory.TOOL_PLATFORM, SkillCategory.CERTIFICATION)
    ]
    soft_domain_kws = [
        k
        for k in keyword_matches
        if k.category in (SkillCategory.SOFT_SKILL, SkillCategory.DOMAIN_TERM)
    ]

    hard_cov = _category_coverage(hard_kws)
    tool_cert_cov = _category_coverage(tool_cert_kws)
    soft_cov = _category_coverage(soft_domain_kws)

    # Target factor weights: 45% Hard Skills, 25% Tools & Certs, 15% Soft/Domain, 15% Semantic
    weighted_components: list[tuple[float, float]] = [(semantic_score, 0.15)]
    if hard_cov is not None:
        weighted_components.append((hard_cov, 0.45))
    if tool_cert_cov is not None:
        weighted_components.append((tool_cert_cov, 0.25))
    if soft_cov is not None:
        weighted_components.append((soft_cov, 0.15))

    total_factor_weight = sum(w for _, w in weighted_components)
    if total_factor_weight > 0:
        overall = sum(score * w for score, w in weighted_components) / total_factor_weight
    else:
        overall = 0.0
    overall = round(max(0.0, min(100.0, overall)), 1)

    matched_count = sum(1 for k in keyword_matches if k.status == MatchStatus.MATCHED)
    missing_kws = [k for k in keyword_matches if k.status == MatchStatus.MISSING]
    missing_count = len(missing_kws)
    top_missing = [k.keyword for k in missing_kws[:8]]

    return AtsAnalysisResult(
        resume_name=resume_doc.file_name,
        jd_name=jd_doc.file_name,
        overall_score=overall,
        hard_skill_score=hard_cov if hard_cov is not None else semantic_score,
        tool_cert_score=tool_cert_cov if tool_cert_cov is not None else semantic_score,
        soft_skill_score=soft_cov if soft_cov is not None else semantic_score,
        semantic_similarity_score=semantic_score,
        keyword_matches=keyword_matches,
        structural_checks=structural_checks,
        matched_count=matched_count,
        missing_count=missing_count,
        top_missing_keywords=top_missing,
    )


def compare_resume_variants(
    resume_docs: list[ParsedDocument],
    jd_doc: ParsedDocument,
) -> list[VariantComparison]:
    """Score multiple resume variants against the same JD and rank highest score first."""
    comparisons: list[VariantComparison] = []
    for doc in resume_docs:
        res = analyze_ats_match(doc, jd_doc)
        comparisons.append(
            VariantComparison(
                variant_label=doc.file_name,
                file_path=doc.file_path,
                overall_score=res.overall_score,
                hard_skill_score=res.hard_skill_score,
                matched_count=res.matched_count,
                missing_count=res.missing_count,
                top_missing=res.top_missing_keywords[:5],
            )
        )

    comparisons.sort(key=lambda v: (-v.overall_score, -v.hard_skill_score, v.variant_label.lower()))
    return comparisons
