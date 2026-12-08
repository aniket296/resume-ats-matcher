"""Pytest fixtures for synthetic PDF (single & multi-column), DOCX, TXT resumes and JDs."""

from __future__ import annotations

from pathlib import Path

import docx
import pytest

try:
    import pymupdf as fitz
except ImportError:
    import fitz  # type: ignore[no-redef]


SAMPLE_RESUME_TEXT = """Jordan Vance
jordan.vance@example.com | (415) 555-0192 | https://linkedin.com/in/jordanvance | https://github.com/jordanvance

Summary
Senior Backend Systems Engineer with 8+ years of experience designing distributed microservices,
REST API platforms, and cloud-native data pipelines using Python, SQL, Docker, and Kubernetes.

Experience
Staff Software Engineer — CloudScale Inc. (2021–Present)
- Architected Python and FastAPI microservices handling 12M daily requests with 99.98% uptime.
- Migrated legacy monolith to Kubernetes (k8s) and Docker on AWS, cutting infrastructure costs by $240K/year.
- Built automated CI/CD workflows with GitHub Actions and pytest, reducing deployment lead time by 60%.
- Optimized PostgreSQL (postgres) indexing and Redis caching, lowering P99 latency from 320ms to 42ms.
- Led cross-functional collaboration and mentorship across a team of 9 engineers.

Senior Software Engineer — FinCore Systems (2018–2021)
- Delivered real-time ETL data pipelines in Python and SQL processing 500GB/day with zero data loss.
- Implemented system design standards, unit testing, and observability dashboards in Grafana and Prometheus.
- Partnered with product management on stakeholder management and quarterly strategic planning.

Education
B.S. in Computer Science — University of Washington

Skills
Python, SQL, REST API, Microservices, System Design, Distributed Systems, CI/CD, Agile, Unit Testing,
Docker, Kubernetes, AWS, PostgreSQL, Redis, Linux, Git, GitHub Actions, FastAPI, pytest, Grafana, Prometheus,
Leadership, Cross-Functional Collaboration, Mentorship, Stakeholder Management, Problem Solving
"""

SAMPLE_JD_TEXT = """Senior Cloud Backend Engineer

About the Role
We are seeking a Senior Backend Engineer to design and scale mission-critical distributed systems.

Required Qualifications
- 5+ years of production engineering with Python, SQL, and REST API architecture.
- Strong expertise in Microservices, System Design, Distributed Systems, and CI/CD automation.
- Hands-on experience deploying containerized workloads using Docker, Kubernetes, and Terraform on AWS.
- Deep proficiency with PostgreSQL, Redis, Kafka, and Linux production environments.
- Experience with GraphQL and automated testing frameworks such as pytest.
- AWS Certified Solutions Architect or CKA certification preferred.
- Demonstrated Leadership, Cross-Functional Collaboration, and Stakeholder Management skills.
- Experience maintaining HIPAA and SOC2 compliance across cloud workloads is a strong plus.
"""


@pytest.fixture
def sample_resume_text() -> str:
    return SAMPLE_RESUME_TEXT


@pytest.fixture
def sample_jd_text() -> str:
    return SAMPLE_JD_TEXT


@pytest.fixture
def single_column_pdf(tmp_path: Path) -> Path:
    """Create a clean single-column digital PDF resume."""
    pdf_path = tmp_path / "single_column_resume.pdf"
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)
    rect = fitz.Rect(50, 40, 562, 752)
    page.insert_textbox(rect, SAMPLE_RESUME_TEXT, fontsize=9.5)
    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture
def multi_column_pdf(tmp_path: Path) -> Path:
    """Create a synthetic two-column PDF resume designed to trigger ATS layout warnings."""
    pdf_path = tmp_path / "multi_column_resume.pdf"
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)

    left_top = fitz.Rect(36, 70, 230, 240)
    right_top = fitz.Rect(280, 70, 575, 240)
    left_bottom = fitz.Rect(36, 270, 230, 440)
    right_bottom = fitz.Rect(280, 270, 575, 440)

    page.insert_textbox(
        left_top,
        "TECHNICAL SKILLS\nPython, SQL, Docker, Kubernetes, AWS, PostgreSQL, Redis, Linux, Git",
        fontsize=10,
    )
    page.insert_textbox(
        right_top,
        "WORK EXPERIENCE\nSenior Engineer — Built distributed microservices handling 5M requests daily.",
        fontsize=10,
    )
    page.insert_textbox(
        left_bottom,
        "EDUCATION\nB.S. Computer Science\nState University, 2017\nGPA 3.8/4.0",
        fontsize=10,
    )
    page.insert_textbox(
        right_bottom,
        "KEY ACHIEVEMENTS\nReduced cloud spend by 35% and improved CI/CD deployment velocity by 3x.",
        fontsize=10,
    )

    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture
def sample_docx_resume(tmp_path: Path) -> Path:
    """Create a clean DOCX resume containing paragraphs and a skills table."""
    docx_path = tmp_path / "resume_sample.docx"
    document = docx.Document()
    document.add_heading("Jordan Vance", level=1)
    document.add_paragraph(
        "jordan.vance@example.com | (415) 555-0192 | https://github.com/jordanvance"
    )
    document.add_heading("Experience", level=2)
    document.add_paragraph(
        "Built Python REST API microservices deployed with Docker and Kubernetes on AWS, "
        "improving throughput by 45% and saving $150K annually across 10M requests."
    )
    document.add_heading("Education", level=2)
    document.add_paragraph("B.S. Computer Science, University of Washington")
    document.add_heading("Skills", level=2)

    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Languages"
    table.cell(0, 1).text = "Python, SQL, Bash"
    table.cell(1, 0).text = "Cloud & DevOps"
    table.cell(1, 1).text = "AWS, Docker, Kubernetes, PostgreSQL"

    document.save(str(docx_path))
    return docx_path


@pytest.fixture
def sample_txt_jd(tmp_path: Path) -> Path:
    """Write the rich software engineering JD fixture to a .txt file."""
    jd_path = tmp_path / "senior_backend_jd.txt"
    jd_path.write_text(SAMPLE_JD_TEXT, encoding="utf-8")
    return jd_path
