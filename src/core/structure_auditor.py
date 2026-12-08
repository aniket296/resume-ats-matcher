"""Deterministic 7-point structural ATS formatting and layout auditor."""

from __future__ import annotations

import re

from src.models.ats_models import ParsedDocument, StructuralCheck
from src.utils.config import get_config

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[\s.\-]?)?(?:\(\d{2,4}\)|\d{2,4})[\s.\-]?\d{3,4}[\s.\-]?\d{3,4}(?!\d)"
)
_PROFILE_LINK_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:linkedin\.com/in/[\w\-]+|github\.com/[\w\-]+|"
    r"gitlab\.com/[\w\-]+|bitbucket\.org/[\w\-]+|[\w\-]+\.(?:dev|io|me|portfolio|tech)(?:/[\w\-]*)?)",
    re.IGNORECASE,
)

# Standard ATS section heading detectors (line-anchored or standalone headings)
_EXP_HEADER_RE = re.compile(
    r"(?im)^\s*(?:#{1,3}\s*)?(?:work\s+experience|professional\s+experience|experience|work\s+history|employment\s+history)\b"
)
_EDU_HEADER_RE = re.compile(
    r"(?im)^\s*(?:#{1,3}\s*)?(?:education|academic\s+background|qualifications)\b"
)
_SKILLS_HEADER_RE = re.compile(
    r"(?im)^\s*(?:#{1,3}\s*)?(?:technical\s+skills|core\s+skills|skills|competencies|technologies)\b"
)

# Quantified impact metrics: %, $, multipliers (3x), numeric KPIs (500+, 10M, 40ms, 99.9%)
_METRIC_RE = re.compile(
    r"(?:"
    r"\$\s?\d[\d,]*(?:\.\d+)?\s?[KMBkmb]?"
    r"|\b\d+(?:\.\d+)?\s?%"
    r"|\b\d+(?:\.\d+)?\s?[xX]\b"
    r"|\b\d[\d,]*(?:\.\d+)?\s?(?:[KMB]\+?|\+|ms|sec|seconds|users|clients|engineers|microservices|requests|rps|qps|tb|gb)\b"
    r")",
    re.IGNORECASE,
)


def audit_resume_structure(resume_doc: ParsedDocument) -> list[StructuralCheck]:
    """Run 7 deterministic ATS best-practice structural checks on a ParsedDocument."""
    text = resume_doc.raw_text or ""
    cfg = get_config()
    checks: list[StructuralCheck] = []

    # 1. CONTACT_EMAIL
    email_match = _EMAIL_RE.search(text)
    checks.append(
        StructuralCheck(
            check_id="CONTACT_EMAIL",
            title="Contact Email Address",
            passed=bool(email_match),
            severity="HIGH",
            details=(
                f"Detected email: {email_match.group(0)}"
                if email_match
                else "No valid email address found. Add a professional email in the top header (outside PDF headers/footers)."
            ),
        )
    )

    # 2. CONTACT_PHONE
    phone_match = _PHONE_RE.search(text)
    checks.append(
        StructuralCheck(
            check_id="CONTACT_PHONE",
            title="Contact Phone Number",
            passed=bool(phone_match),
            severity="MEDIUM",
            details=(
                f"Detected phone number: {phone_match.group(0).strip()}"
                if phone_match
                else "No phone number detected. Include a standard formatted phone number in your contact header."
            ),
        )
    )

    # 3. PROFILE_LINK
    link_match = _PROFILE_LINK_RE.search(text)
    checks.append(
        StructuralCheck(
            check_id="PROFILE_LINK",
            title="LinkedIn / GitHub / Portfolio URL",
            passed=bool(link_match),
            severity="LOW",
            details=(
                f"Detected profile URL: {link_match.group(0)}"
                if link_match
                else "No LinkedIn, GitHub, or portfolio link found. Adding a clickable profile URL improves recruiter verification."
            ),
        )
    )

    # 4. STANDARD_HEADERS
    missing_headers: list[str] = []
    if not _EXP_HEADER_RE.search(text):
        missing_headers.append("Experience / Work History")
    if not _EDU_HEADER_RE.search(text):
        missing_headers.append("Education")
    if not _SKILLS_HEADER_RE.search(text):
        missing_headers.append("Skills")

    checks.append(
        StructuralCheck(
            check_id="STANDARD_HEADERS",
            title="Standard ATS Section Headings",
            passed=len(missing_headers) == 0,
            severity="HIGH",
            details=(
                "All core ATS section headers detected (Experience, Education, Skills)."
                if not missing_headers
                else f"Missing standard section header(s): {', '.join(missing_headers)}. Use conventional headings so ATS parsers index sections accurately."
            ),
        )
    )

    # 5. QUANTIFIED_IMPACT
    metrics = _METRIC_RE.findall(text)
    metric_count = len(metrics)
    checks.append(
        StructuralCheck(
            check_id="QUANTIFIED_IMPACT",
            title="Quantified Impact Metrics (3+)",
            passed=metric_count >= 3,
            severity="MEDIUM",
            details=(
                f"Found {metric_count} quantified KPI/impact metrics (e.g., {', '.join(m.strip() for m in metrics[:4])})."
                if metric_count >= 3
                else f"Only {metric_count} quantified metric(s) detected. Add at least 3 measurable achievements (%, $, scale, latency, or volume)."
            ),
        )
    )

    # 6. WORD_COUNT_RANGE
    wc = resume_doc.word_count
    in_range = cfg.min_resume_words <= wc <= cfg.max_resume_words
    if wc < cfg.min_resume_words:
        wc_detail = (
            f"Resume is too short ({wc} words; target {cfg.min_resume_words}-{cfg.max_resume_words}). "
            "Expand role responsibilities and technical accomplishments."
        )
    elif wc > cfg.max_resume_words:
        wc_detail = (
            f"Resume is too long ({wc} words; target {cfg.min_resume_words}-{cfg.max_resume_words}). "
            "Tighten verbose bullets to keep recruiter scan time concise."
        )
    else:
        wc_detail = (
            f"Word count ({wc} words) is within the optimal ATS range "
            f"({cfg.min_resume_words}-{cfg.max_resume_words} words)."
        )

    checks.append(
        StructuralCheck(
            check_id="WORD_COUNT_RANGE",
            title="Optimal ATS Word Count Range",
            passed=in_range,
            severity="MEDIUM",
            details=wc_detail,
        )
    )

    # 7. SINGLE_COLUMN_SAFE
    single_col_ok = not resume_doc.has_multi_column_layout
    if single_col_ok:
        layout_detail = "Single-column ATS-safe reading order confirmed."
        if resume_doc.layout_warnings:
            layout_detail += " Note: " + " ".join(resume_doc.layout_warnings)
    else:
        layout_detail = (
            "Multi-column PDF layout trap detected! "
            + (
                " ".join(resume_doc.layout_warnings)
                if resume_doc.layout_warnings
                else "Reflow into a clean single-column layout so ATS parsers do not scramble adjacent columns."
            )
        )

    checks.append(
        StructuralCheck(
            check_id="SINGLE_COLUMN_SAFE",
            title="Single-Column ATS Layout Safety",
            passed=single_col_ok,
            severity="HIGH",
            details=layout_detail,
        )
    )

    return checks
