"""Unit tests for multi-format document parsing and PDF multi-column ATS trap detection."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.core.document_parser import parse_document, parse_raw_text


def test_parse_single_column_pdf(single_column_pdf: Path) -> None:
    doc = parse_document(str(single_column_pdf))
    assert doc.file_type == "PDF"
    assert doc.page_count == 1
    assert doc.has_multi_column_layout is False
    assert "Jordan Vance" in doc.raw_text
    assert "Kubernetes" in doc.raw_text
    assert doc.word_count >= 150


def test_parse_multi_column_pdf_detects_trap(multi_column_pdf: Path) -> None:
    doc = parse_document(str(multi_column_pdf))
    assert doc.file_type == "PDF"
    assert doc.has_multi_column_layout is True
    assert len(doc.layout_warnings) >= 1
    assert "multi-column" in doc.layout_warnings[0].lower()


def test_parse_docx_extracts_paragraphs_and_tables(sample_docx_resume: Path) -> None:
    doc = parse_document(str(sample_docx_resume))
    assert doc.file_type == "DOCX"
    assert "Jordan Vance" in doc.raw_text
    assert "PostgreSQL" in doc.raw_text
    assert "Kubernetes" in doc.raw_text
    assert doc.word_count > 30


def test_parse_txt_document(sample_txt_jd: Path) -> None:
    doc = parse_document(str(sample_txt_jd))
    assert doc.file_type == "TXT"
    assert "Senior Cloud Backend Engineer" in doc.raw_text
    assert "Terraform" in doc.raw_text
    assert doc.word_count > 50


def test_parse_raw_text() -> None:
    doc = parse_raw_text("Python Docker Kubernetes AWS", label="Pasted Resume")
    assert doc.file_type == "RAW_TEXT"
    assert doc.file_name == "Pasted Resume"
    assert doc.word_count == 4


def test_parse_missing_or_unsupported_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        parse_document(str(tmp_path / "does_not_exist.pdf"))

    bad_file = tmp_path / "resume.xyz"
    bad_file.write_text("dummy", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported file format"):
        parse_document(str(bad_file))
