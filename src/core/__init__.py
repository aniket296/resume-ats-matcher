"""Core document parsing, keyword extraction, ATS scoring, auditing, and export modules."""

from src.core.ats_scorer import (
    analyze_ats_match,
    compare_resume_variants,
    compute_tfidf_cosine,
)
from src.core.document_parser import parse_document, parse_raw_text
from src.core.keyword_extractor import extract_jd_keywords
from src.core.report_exporter import (
    export_action_plan_markdown,
    export_keyword_matrix_csv,
)
from src.core.structure_auditor import audit_resume_structure

__all__ = [
    "analyze_ats_match",
    "audit_resume_structure",
    "compare_resume_variants",
    "compute_tfidf_cosine",
    "export_action_plan_markdown",
    "export_keyword_matrix_csv",
    "extract_jd_keywords",
    "parse_document",
    "parse_raw_text",
]
