"""Unit tests for categorized n-gram keyword extraction, alias resolution, and ATS scoring."""

from __future__ import annotations

from src.core.ats_scorer import (
    analyze_ats_match,
    compare_resume_variants,
    compute_tfidf_cosine,
)
from src.core.document_parser import parse_raw_text
from src.core.keyword_extractor import extract_jd_keywords
from src.models.ats_models import MatchStatus, SkillCategory


def test_ngram_and_alias_matching() -> None:
    jd_text = (
        "We need expertise in Machine Learning, REST API, Kubernetes, PostgreSQL, "
        "CI/CD, and Cross-Functional Collaboration."
    )
    resume_text = (
        "Built ML models and restful apis deployed on k8s with postgres and cicd pipelines. "
        "Led cross functional collaboration across engineering."
    )
    matches = extract_jd_keywords(jd_text, resume_text)
    by_key = {m.normalized_key: m for m in matches}

    assert "machine learning" in by_key
    assert by_key["machine learning"].status == MatchStatus.MATCHED
    assert by_key["machine learning"].category == SkillCategory.HARD_SKILL

    assert "kubernetes" in by_key
    assert by_key["kubernetes"].keyword == "Kubernetes"
    assert by_key["kubernetes"].status == MatchStatus.MATCHED

    assert "postgresql" in by_key
    assert by_key["postgresql"].status == MatchStatus.MATCHED

    assert "ci/cd" in by_key
    assert by_key["ci/cd"].status == MatchStatus.MATCHED

    assert "cross-functional collaboration" in by_key
    assert by_key["cross-functional collaboration"].category == SkillCategory.SOFT_SKILL
    assert by_key["cross-functional collaboration"].status == MatchStatus.MATCHED


def test_context_snippet_and_missing_keyword_detection(
    sample_resume_text: str, sample_jd_text: str
) -> None:
    matches = extract_jd_keywords(sample_jd_text, sample_resume_text)
    by_key = {m.normalized_key: m for m in matches}

    # Terraform, Kafka, GraphQL are in sample JD but absent from sample resume
    for missing_key in ("terraform", "kafka", "graphql"):
        assert missing_key in by_key
        assert by_key[missing_key].status == MatchStatus.MISSING
        assert by_key[missing_key].jd_context_snippet != ""
        assert by_key[missing_key].recommendation != ""


def test_tfidf_cosine_bounds_and_monotonicity() -> None:
    identical = compute_tfidf_cosine(
        "Python Kubernetes Docker microservices cloud architecture",
        "Python Kubernetes Docker microservices cloud architecture",
    )
    disjoint = compute_tfidf_cosine(
        "Python Kubernetes Docker microservices",
        "culinary pastry baking sourdough kitchen",
    )
    partial = compute_tfidf_cosine(
        "Python Kubernetes microservices",
        "Python Docker Terraform cloud",
    )

    assert identical == 100.0
    assert disjoint == 0.0
    assert disjoint < partial < identical


def test_weighted_ats_scoring_monotonicity(
    sample_resume_text: str, sample_jd_text: str
) -> None:
    jd_doc = parse_raw_text(sample_jd_text, "Target JD")
    strong_resume = parse_raw_text(sample_resume_text, "Strong_Resume.txt")
    weak_resume = parse_raw_text(
        "Hospitality associate skilled in front-desk check-in, inventory, and scheduling.",
        "Weak_Resume.txt",
    )

    strong_res = analyze_ats_match(strong_resume, jd_doc)
    weak_res = analyze_ats_match(weak_resume, jd_doc)

    assert 0.0 <= weak_res.overall_score <= 100.0
    assert 0.0 <= strong_res.overall_score <= 100.0
    assert strong_res.overall_score > weak_res.overall_score + 40.0
    assert strong_res.hard_skill_score > weak_res.hard_skill_score
    assert strong_res.matched_count > weak_res.matched_count
    assert len(strong_res.structural_checks) == 7


def test_compare_resume_variants_ranks_highest_first(
    sample_resume_text: str, sample_jd_text: str
) -> None:
    jd_doc = parse_raw_text(sample_jd_text, "Senior JD")
    v_weak = parse_raw_text("Retail clerk with point of sale experience.", "Variant_C_Weak.txt")
    v_mid = parse_raw_text(
        "Backend engineer with Python, SQL, Docker, and Git experience.",
        "Variant_B_Mid.txt",
    )
    v_strong = parse_raw_text(
        sample_resume_text + "\nAdditional skills: Terraform, Kafka, GraphQL, AWS Certified, CKA, HIPAA, SOC2.",
        "Variant_A_Tailored.txt",
    )

    ranked = compare_resume_variants([v_weak, v_mid, v_strong], jd_doc)
    assert [v.variant_label for v in ranked] == [
        "Variant_A_Tailored.txt",
        "Variant_B_Mid.txt",
        "Variant_C_Weak.txt",
    ]
    assert ranked[0].overall_score > ranked[1].overall_score > ranked[2].overall_score
