"""Unit tests for the 7-point structural ATS auditor and CSV/Markdown report exporters."""

from __future__ import annotations

import csv
from pathlib import Path

from src.core.ats_scorer import analyze_ats_match
from src.core.document_parser import parse_document, parse_raw_text
from src.core.report_exporter import (
    export_action_plan_markdown,
    export_keyword_matrix_csv,
)
from src.core.structure_auditor import audit_resume_structure


def test_structural_auditor_passes_all_7_checks(sample_resume_text: str) -> None:
    # Ensure optimal word count (200-1100 words)
    padded_text = sample_resume_text + ("\nDelivered scalable cloud services across regions." * 8)
    doc = parse_raw_text(padded_text, "WellFormatted.txt")
    checks = audit_resume_structure(doc)

    assert len(checks) == 7
    expected_ids = {
        "CONTACT_EMAIL",
        "CONTACT_PHONE",
        "PROFILE_LINK",
        "STANDARD_HEADERS",
        "QUANTIFIED_IMPACT",
        "WORD_COUNT_RANGE",
        "SINGLE_COLUMN_SAFE",
    }
    assert {c.check_id for c in checks} == expected_ids
    assert all(c.passed for c in checks), [c for c in checks if not c.passed]


def test_structural_auditor_flags_failures_and_multicolumn(multi_column_pdf: Path) -> None:
    # Minimal text missing email, phone, link, headers, metrics, and too short
    bare_doc = parse_raw_text("Software developer who writes code.", "Bare.txt")
    bare_checks = {c.check_id: c for c in audit_resume_structure(bare_doc)}
    assert bare_checks["CONTACT_EMAIL"].passed is False
    assert bare_checks["CONTACT_PHONE"].passed is False
    assert bare_checks["PROFILE_LINK"].passed is False
    assert bare_checks["STANDARD_HEADERS"].passed is False
    assert bare_checks["QUANTIFIED_IMPACT"].passed is False
    assert bare_checks["WORD_COUNT_RANGE"].passed is False
    assert bare_checks["SINGLE_COLUMN_SAFE"].passed is True

    # Multi-column PDF fails SINGLE_COLUMN_SAFE
    mc_doc = parse_document(str(multi_column_pdf))
    mc_checks = {c.check_id: c for c in audit_resume_structure(mc_doc)}
    assert mc_checks["SINGLE_COLUMN_SAFE"].passed is False
    assert mc_checks["SINGLE_COLUMN_SAFE"].severity == "HIGH"


def test_export_keyword_matrix_csv(
    tmp_path: Path, sample_resume_text: str, sample_jd_text: str
) -> None:
    res = analyze_ats_match(
        parse_raw_text(sample_resume_text, "Resume.txt"),
        parse_raw_text(sample_jd_text, "JD.txt"),
    )
    csv_path = tmp_path / "keyword_gap.csv"
    export_keyword_matrix_csv(res, str(csv_path))

    assert csv_path.exists()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))

    assert rows[0] == [
        "Keyword",
        "Category",
        "Weight",
        "Status",
        "JD_Frequency",
        "Resume_Frequency",
        "JD_Context",
        "Recommendation",
    ]
    assert len(rows) == len(res.keyword_matches) + 1
    keywords_in_csv = {r[0] for r in rows[1:]}
    assert "Python" in keywords_in_csv
    assert "Terraform" in keywords_in_csv


def test_export_action_plan_markdown(
    tmp_path: Path, sample_resume_text: str, sample_jd_text: str
) -> None:
    res = analyze_ats_match(
        parse_raw_text(sample_resume_text, "Resume.txt"),
        parse_raw_text(sample_jd_text, "JD.txt"),
    )
    md_path = tmp_path / "action_plan.md"
    export_action_plan_markdown(res, str(md_path))

    assert md_path.exists()
    content = md_path.read_text(encoding="utf-8")
    assert "## 1. Score Summary" in content
    assert "## 2. High-Impact Missing Keywords to Add" in content
    assert "## 3. Structural ATS Formatting Fixes" in content
    assert "## 4. Matched Keywords Confirmed" in content
    assert "Terraform" in content
    assert "Python" in content
