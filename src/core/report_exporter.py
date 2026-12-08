"""Dual report exporters: UTF-8-SIG Keyword Gap CSV and Prioritized Markdown Action Plan."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from src.models.ats_models import AtsAnalysisResult, MatchStatus
from src.utils.logger import get_logger

logger = get_logger("report_exporter")


def export_keyword_matrix_csv(result: AtsAnalysisResult, csv_path: str) -> Path:
    """Export the full keyword gap matrix to a UTF-8-SIG CSV file (Excel-friendly on Windows)."""
    out = Path(csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    headers = [
        "Keyword",
        "Category",
        "Weight",
        "Status",
        "JD_Frequency",
        "Resume_Frequency",
        "JD_Context",
        "Recommendation",
    ]

    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for kw in result.keyword_matches:
            writer.writerow(
                [
                    kw.keyword,
                    kw.category.value,
                    f"{kw.weight:.2f}",
                    kw.status.value,
                    kw.jd_count,
                    kw.resume_count,
                    kw.jd_context_snippet,
                    kw.recommendation,
                ]
            )

    logger.info("Exported keyword matrix CSV to %s (%d rows)", out, len(result.keyword_matches))
    return out


def export_action_plan_markdown(result: AtsAnalysisResult, md_path: str) -> Path:
    """Export a prioritized Markdown ATS tailoring action plan."""
    out = Path(md_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    missing_kws = [k for k in result.keyword_matches if k.status == MatchStatus.MISSING]
    partial_kws = [k for k in result.keyword_matches if k.status == MatchStatus.PARTIAL]
    matched_kws = [k for k in result.keyword_matches if k.status == MatchStatus.MATCHED]
    failed_checks = [c for c in result.structural_checks if not c.passed]
    passed_checks = [c for c in result.structural_checks if c.passed]

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines: list[str] = [
        "# ATS Resume Tailoring Action Plan",
        "",
        f"- **Resume:** `{result.resume_name}`",
        f"- **Target Job Description:** `{result.jd_name}`",
        f"- **Generated:** {timestamp}",
        f"- **Readiness Verdict:** **{result.readiness_verdict}**",
        "",
        "---",
        "",
        "## 1. Score Summary",
        "",
        "| Metric | Score |",
        "| :--- | ---: |",
        f"| **Overall Weighted ATS Score** | **{result.overall_score:.1f}%** |",
        f"| Hard Skills (45% weight) | {result.hard_skill_score:.1f}% |",
        f"| Tools & Certifications (25% weight) | {result.tool_cert_score:.1f}% |",
        f"| Soft Skills & Domain Terms (15% weight) | {result.soft_skill_score:.1f}% |",
        f"| TF-IDF Semantic Fit (15% weight) | {result.semantic_similarity_score:.1f}% |",
        f"| Matched Keywords | {result.matched_count} |",
        f"| Partial Keywords | {len(partial_kws)} |",
        f"| Missing Keywords | {result.missing_count} |",
        "",
        "---",
        "",
        "## 2. High-Impact Missing Keywords to Add",
        "",
    ]

    if not missing_kws and not partial_kws:
        lines.append("All extracted job description keywords are already covered in your resume.")
        lines.append("")
    else:
        for kw in missing_kws:
            lines.append(
                f"- [ ] **{kw.keyword}** (`{kw.category.value}` | Weight `{kw.weight:.1f}` | JD Mentions: `{kw.jd_count}`)"
            )
            if kw.jd_context_snippet:
                lines.append(f"  - *JD Context:* \"{kw.jd_context_snippet}\"")
            lines.append(f"  - *Action:* {kw.recommendation}")
        if partial_kws:
            lines.append("")
            lines.append("### Partial Matches to Strengthen")
            lines.append("")
            for kw in partial_kws:
                lines.append(
                    f"- [ ] **{kw.keyword}** (`{kw.category.value}` | Resume `{kw.resume_count}x` vs. JD `{kw.jd_count}x`)"
                )
                lines.append(f"  - *Action:* {kw.recommendation}")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## 3. Structural ATS Formatting Fixes",
            "",
        ]
    )

    if not failed_checks:
        lines.append("All 7 structural ATS formatting checks passed.")
        lines.append("")
    else:
        for chk in failed_checks:
            lines.append(f"- [ ] **[{chk.severity}] {chk.title}** (`{chk.check_id}`)")
            lines.append(f"  - {chk.details}")
        lines.append("")

    if passed_checks:
        lines.append("### Passed Structural Checks")
        lines.append("")
        for chk in passed_checks:
            lines.append(f"- [x] **{chk.title}** — {chk.details}")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## 4. Matched Keywords Confirmed",
            "",
        ]
    )

    if not matched_kws:
        lines.append("No target keywords matched yet.")
        lines.append("")
    else:
        lines.append("| Keyword | Category | JD Freq | Resume Freq |")
        lines.append("| :--- | :--- | ---: | ---: |")
        for kw in matched_kws:
            lines.append(
                f"| {kw.keyword} | {kw.category.value} | {kw.jd_count} | {kw.resume_count} |"
            )
        lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Exported Markdown action plan to %s", out)
    return out
