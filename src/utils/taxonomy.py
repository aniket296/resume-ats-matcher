"""Offline curated skill taxonomy, alias normalizer, and stopword registry."""

from __future__ import annotations

import re

from src.models.ats_models import SkillCategory
from src.utils.config import get_config


# Canonical display labels keyed by lowercase normalized term
HARD_SKILLS: dict[str, str] = {
    "python": "Python",
    "java": "Java",
    "c++": "C++",
    "c#": "C#",
    "go": "Go",
    "golang": "Go",
    "rust": "Rust",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "sql": "SQL",
    "nosql": "NoSQL",
    "html": "HTML",
    "css": "CSS",
    "bash": "Bash",
    "powershell": "PowerShell",
    "r": "R",
    "scala": "Scala",
    "kotlin": "Kotlin",
    "swift": "Swift",
    "php": "PHP",
    "ruby": "Ruby",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "natural language processing": "Natural Language Processing",
    "computer vision": "Computer Vision",
    "data science": "Data Science",
    "data engineering": "Data Engineering",
    "data analysis": "Data Analysis",
    "data structures": "Data Structures",
    "algorithms": "Algorithms",
    "system design": "System Design",
    "distributed systems": "Distributed Systems",
    "microservices": "Microservices",
    "rest api": "REST API",
    "restful apis": "REST API",
    "graphql": "GraphQL",
    "grpc": "gRPC",
    "ci/cd": "CI/CD",
    "devops": "DevOps",
    "devsecops": "DevSecOps",
    "site reliability engineering": "Site Reliability Engineering",
    "cloud architecture": "Cloud Architecture",
    "infrastructure as code": "Infrastructure as Code",
    "cybersecurity": "Cybersecurity",
    "penetration testing": "Penetration Testing",
    "network security": "Network Security",
    "test driven development": "Test Driven Development",
    "unit testing": "Unit Testing",
    "integration testing": "Integration Testing",
    "automated testing": "Automated Testing",
    "object oriented programming": "Object-Oriented Programming",
    "functional programming": "Functional Programming",
    "etl": "ETL",
    "data warehousing": "Data Warehousing",
    "data modeling": "Data Modeling",
    "statistical modeling": "Statistical Modeling",
    "a/b testing": "A/B Testing",
    "agile": "Agile",
    "scrum": "Scrum",
    "kanban": "Kanban",
    "product management": "Product Management",
    "project management": "Project Management",
    "financial modeling": "Financial Modeling",
    "risk management": "Risk Management",
    "supply chain": "Supply Chain",
    "seo": "SEO",
    "sem": "SEM",
    "digital marketing": "Digital Marketing",
    "ux design": "UX Design",
    "ui design": "UI Design",
    "performance optimization": "Performance Optimization",
    "observability": "Observability",
    "llm": "LLM",
    "generative ai": "Generative AI",
    "prompt engineering": "Prompt Engineering",
    "rag": "RAG",
}

TOOLS_AND_PLATFORMS: dict[str, str] = {
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "git": "Git",
    "github": "GitHub",
    "github actions": "GitHub Actions",
    "gitlab": "GitLab",
    "gitlab ci": "GitLab CI",
    "jenkins": "Jenkins",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "helm": "Helm",
    "prometheus": "Prometheus",
    "grafana": "Grafana",
    "datadog": "Datadog",
    "splunk": "Splunk",
    "react": "React",
    "angular": "Angular",
    "vue": "Vue",
    "next.js": "Next.js",
    "node.js": "Node.js",
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "spring boot": "Spring Boot",
    ".net": ".NET",
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "elasticsearch": "Elasticsearch",
    "kafka": "Kafka",
    "rabbitmq": "RabbitMQ",
    "snowflake": "Snowflake",
    "bigquery": "BigQuery",
    "databricks": "Databricks",
    "apache spark": "Apache Spark",
    "airflow": "Airflow",
    "dbt": "dbt",
    "linux": "Linux",
    "windows server": "Windows Server",
    "jira": "Jira",
    "confluence": "Confluence",
    "figma": "Figma",
    "excel": "Excel",
    "power bi": "Power BI",
    "tableau": "Tableau",
    "salesforce": "Salesforce",
    "sap": "SAP",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "scikit-learn": "scikit-learn",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "playwright": "Playwright",
    "selenium": "Selenium",
    "pytest": "pytest",
    "nginx": "NGINX",
    "cloudflare": "Cloudflare",
    "firebase": "Firebase",
    "supabase": "Supabase",
    "vercel": "Vercel",
    "postman": "Postman",
}

CERTIFICATIONS: dict[str, str] = {
    "aws certified": "AWS Certified",
    "aws solutions architect": "AWS Solutions Architect",
    "azure administrator": "Azure Administrator",
    "azure solutions architect": "Azure Solutions Architect",
    "google cloud certified": "Google Cloud Certified",
    "pmp": "PMP",
    "cissp": "CISSP",
    "cism": "CISM",
    "cisa": "CISA",
    "cpa": "CPA",
    "cfa": "CFA",
    "scrum master": "Scrum Master",
    "csm": "CSM",
    "comptia security+": "CompTIA Security+",
    "comptia network+": "CompTIA Network+",
    "cka": "CKA",
    "ckad": "CKAD",
    "six sigma": "Six Sigma",
    "itil": "ITIL",
    "ccna": "CCNA",
    "ccnp": "CCNP",
    "oscp": "OSCP",
    "ceh": "CEH",
    "togaf": "TOGAF",
    "phr": "PHR",
    "shrm-cp": "SHRM-CP",
}

SOFT_SKILLS: dict[str, str] = {
    "leadership": "Leadership",
    "cross-functional collaboration": "Cross-Functional Collaboration",
    "cross functional collaboration": "Cross-Functional Collaboration",
    "stakeholder management": "Stakeholder Management",
    "mentorship": "Mentorship",
    "mentoring": "Mentorship",
    "problem solving": "Problem Solving",
    "problem-solving": "Problem Solving",
    "strategic planning": "Strategic Planning",
    "communication": "Communication",
    "written communication": "Written Communication",
    "verbal communication": "Verbal Communication",
    "teamwork": "Teamwork",
    "collaboration": "Collaboration",
    "adaptability": "Adaptability",
    "critical thinking": "Critical Thinking",
    "analytical thinking": "Analytical Thinking",
    "time management": "Time Management",
    "conflict resolution": "Conflict Resolution",
    "decision making": "Decision Making",
    "ownership": "Ownership",
    "attention to detail": "Attention to Detail",
    "customer obsession": "Customer Obsession",
    "negotiation": "Negotiation",
    "presentation skills": "Presentation Skills",
    "executive presence": "Executive Presence",
    "coaching": "Coaching",
}

# Common shorthand / variant aliases mapped to canonical lowercase keys
ALIASES: dict[str, str] = {
    "k8s": "kubernetes",
    "kube": "kubernetes",
    "postgres": "postgresql",
    "psql": "postgresql",
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "golang": "go",
    "ci/cd": "ci/cd",
    "cicd": "ci/cd",
    "ci-cd": "ci/cd",
    "ml": "machine learning",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "sre": "site reliability engineering",
    "iac": "infrastructure as code",
    "tdd": "test driven development",
    "oop": "object oriented programming",
    "restful": "rest api",
    "rest apis": "rest api",
    "restful apis": "rest api",
    "restful api": "rest api",
    "nodejs": "node.js",
    "node": "node.js",
    "nextjs": "next.js",
    "reactjs": "react",
    "vuejs": "vue",
    "dotnet": ".net",
    "spark": "apache spark",
    "sklearn": "scikit-learn",
    "tf": "tensorflow",
    "google cloud": "gcp",
    "google cloud platform": "gcp",
    "amazon web services": "aws",
    "microsoft azure": "azure",
    "security+": "comptia security+",
    "network+": "comptia network+",
    "gen ai": "generative ai",
    "genai": "generative ai",
    "llms": "llm",
    "cross functional collaboration": "cross-functional collaboration",
    "problem-solving": "problem solving",
    "mentoring": "mentorship",
}

# Comprehensive English & job-posting boilerplate stopwords
STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "about", "above", "across", "after", "again", "against", "all", "also",
        "am", "an", "and", "any", "are", "as", "at", "be", "because", "been", "before",
        "being", "below", "between", "both", "but", "by", "can", "could", "did", "do",
        "does", "doing", "down", "during", "each", "either", "few", "for", "from",
        "further", "had", "has", "have", "having", "he", "her", "here", "hers", "him",
        "his", "how", "i", "if", "in", "into", "is", "it", "its", "just", "may", "me",
        "might", "more", "most", "must", "my", "need", "no", "nor", "not", "now", "of",
        "off", "on", "once", "only", "or", "other", "our", "out", "over", "own", "same",
        "she", "should", "so", "some", "such", "than", "that", "the", "their", "them",
        "then", "there", "these", "they", "this", "those", "through", "to", "too",
        "under", "until", "up", "us", "very", "was", "we", "were", "what", "when",
        "where", "which", "while", "who", "whom", "why", "will", "with", "within",
        "without", "would", "you", "your",
        # Job-posting boilerplate & HR filler
        "equal", "opportunity", "employer", "benefits", "click", "apply", "salary",
        "compensation", "dental", "vision", "medical", "401k", "pto", "vacation",
        "parental", "leave", "diversity", "inclusion", "belonging", "disability",
        "veteran", "status", "religion", "gender", "race", "color", "national",
        "origin", "sexual", "orientation", "accommodation", "applicant", "applicants",
        "candidate", "candidates", "position", "role", "company", "organization",
        "team", "teams", "work", "working", "experience", "years", "year", "plus",
        "preferred", "required", "requirements", "responsibilities", "qualifications",
        "summary", "description", "overview", "about us", "what you", "who you",
        "join", "seeking", "looking", "ideal", "strong", "excellent", "proven",
        "ability", "skills", "skill", "knowledge", "understanding", "familiarity",
        "proficiency", "proficient", "hands-on", "using", "used", "build", "building",
        "develop", "developing", "design", "designing", "maintain", "maintaining",
        "support", "supporting", "ensure", "ensuring", "drive", "driving", "deliver",
        "delivering", "collaborate", "collaborating", "partner", "partnering",
        "remote", "hybrid", "onsite", "full-time", "part-time", "contract", "location",
        "locations", "united", "states", "usa", "inc", "llc", "corp", "ltd",
        "monday", "friday", "january", "february", "march", "april", "june", "july",
        "august", "september", "october", "november", "december",
        "senior", "junior", "staff", "principal", "lead", "manager", "director",
        "engineer", "developer", "analyst", "specialist", "architect", "consultant",
        "bachelor", "master", "degree", "bs", "ms", "phd", "equivalent", "field",
        "related", "minimum", "bonus", "equity", "stock", "options", "culture",
        "mission", "values", "growth", "career", "impact", "fast-paced", "dynamic",
        "environment", "passion", "passionate", "self-starter", "motivated",
        "equal opportunity", "click apply", "health insurance", "paid time",
        "job description", "work environment", "competitive salary",
    }
)


def normalize_term(term: str) -> str:
    """Normalize a raw term to its canonical lowercase taxonomy key."""
    cleaned = re.sub(r"\s+", " ", term.strip().lower())
    cleaned = cleaned.strip(".,;:!?()[]{}\"'`")
    return ALIASES.get(cleaned, cleaned)


def get_display_name(normalized_key: str, fallback: str | None = None) -> str:
    """Return canonical display casing for a normalized term."""
    key = normalize_term(normalized_key)
    for mapping in (HARD_SKILLS, TOOLS_AND_PLATFORMS, CERTIFICATIONS, SOFT_SKILLS):
        if key in mapping:
            return mapping[key]
    if fallback:
        return fallback.strip()
    return key.title()


def get_aliases_for_canonical(canonical_key: str) -> list[str]:
    """Return all known surface forms (canonical + aliases) for a canonical term."""
    key = normalize_term(canonical_key)
    forms = {key}
    for alias, target in ALIASES.items():
        if target == key:
            forms.add(alias)
    return sorted(forms, key=len, reverse=True)


def all_canonical_terms() -> dict[str, SkillCategory]:
    """Return a merged dictionary of every canonical taxonomy term to its SkillCategory."""
    merged: dict[str, SkillCategory] = {}
    for k in HARD_SKILLS:
        merged[normalize_term(k)] = SkillCategory.HARD_SKILL
    for k in TOOLS_AND_PLATFORMS:
        merged[normalize_term(k)] = SkillCategory.TOOL_PLATFORM
    for k in CERTIFICATIONS:
        merged[normalize_term(k)] = SkillCategory.CERTIFICATION
    for k in SOFT_SKILLS:
        merged[normalize_term(k)] = SkillCategory.SOFT_SKILL
    return merged


def classify_term(term: str) -> tuple[SkillCategory, float]:
    """Classify a term into its SkillCategory and configured scoring weight."""
    cfg = get_config()
    key = normalize_term(term)

    if key in HARD_SKILLS:
        return SkillCategory.HARD_SKILL, cfg.weight_hard_skill
    if key in TOOLS_AND_PLATFORMS:
        return SkillCategory.TOOL_PLATFORM, cfg.weight_tool_platform
    if key in CERTIFICATIONS:
        return SkillCategory.CERTIFICATION, cfg.weight_certification
    if key in SOFT_SKILLS:
        return SkillCategory.SOFT_SKILL, cfg.weight_soft_skill
    return SkillCategory.DOMAIN_TERM, cfg.weight_domain_term
