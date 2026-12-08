"""Strongly-typed domain models for the Resume & Keyword ATS Matcher Utility."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class SkillCategory(str, Enum):
    """Canonical keyword skill category for weighted ATS scoring."""

    HARD_SKILL = "Hard Skill"
    TOOL_PLATFORM = "Tool / Platform"
    CERTIFICATION = "Certification"
    SOFT_SKILL = "Soft Skill"
    DOMAIN_TERM = "Domain Term"


class MatchStatus(str, Enum):
    """Match status of a target JD keyword against a candidate resume."""

    MATCHED = "MATCHED"
    PARTIAL = "PARTIAL"
    MISSING = "MISSING"


@dataclass
class ParsedDocument:
    """Normalized representation of a parsed resume or job description."""

    file_path: str
    file_name: str
    file_type: str  # PDF, DOCX, TXT, RAW_TEXT
    raw_text: str
    word_count: int = 0
    page_count: int = 1
    has_multi_column_layout: bool = False
    layout_warnings: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.word_count == 0 and self.raw_text.strip():
            self.word_count = len(self.raw_text.split())


@dataclass
class KeywordMatch:
    """Detailed match record for a single extracted JD keyword."""

    keyword: str
    normalized_key: str
    category: SkillCategory
    weight: float
    jd_count: int
    resume_count: int
    status: MatchStatus
    jd_context_snippet: str = ""
    recommendation: str = ""


@dataclass
class StructuralCheck:
    """Result of an individual deterministic ATS formatting/structure audit rule."""

    check_id: str
    title: str
    passed: bool
    severity: str  # HIGH, MEDIUM, LOW
    details: str


@dataclass
class AtsAnalysisResult:
    """Complete weighted ATS compatibility report for a resume vs. job description."""

    resume_name: str
    jd_name: str
    overall_score: float
    hard_skill_score: float
    tool_cert_score: float
    soft_skill_score: float
    semantic_similarity_score: float
    keyword_matches: list[KeywordMatch] = field(default_factory=list)
    structural_checks: list[StructuralCheck] = field(default_factory=list)
    matched_count: int = 0
    missing_count: int = 0
    top_missing_keywords: list[str] = field(default_factory=list)

    @property
    def partial_count(self) -> int:
        return sum(1 for kw in self.keyword_matches if kw.status == MatchStatus.PARTIAL)

    @property
    def readiness_verdict(self) -> str:
        if self.overall_score >= 75.0:
            return "STRONG MATCH"
        if self.overall_score >= 50.0:
            return "MODERATE MATCH"
        return "NEEDS TAILORING"


@dataclass
class VariantComparison:
    """Summary metrics for comparing multiple resume variants against a single JD."""

    variant_label: str
    file_path: str
    overall_score: float
    hard_skill_score: float
    matched_count: int
    missing_count: int
    top_missing: list[str] = field(default_factory=list)
