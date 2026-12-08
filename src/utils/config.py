"""Application configuration loader backed by .env and local user state directory."""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root or current working directory if present
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=_PROJECT_ROOT / ".env", override=False)
load_dotenv(override=False)


def _get_float(key: str, default: float) -> float:
    raw = os.getenv(key)
    if raw is None:
        return default
    try:
        return float(raw.strip())
    except ValueError:
        return default


def _get_int(key: str, default: int) -> int:
    raw = os.getenv(key)
    if raw is None:
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


@dataclass(frozen=True)
class AppConfig:
    """Typed runtime configuration values."""

    log_level: str
    weight_hard_skill: float
    weight_tool_platform: float
    weight_certification: float
    weight_soft_skill: float
    weight_domain_term: float
    min_resume_words: int
    max_resume_words: int
    state_dir: Path
    log_file: Path


def get_state_dir() -> Path:
    """Return (and create if needed) ~/.resume_ats_matcher/, falling back to temp dir if unwritable."""
    state_dir = Path.home() / ".resume_ats_matcher"
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        return state_dir
    except OSError:
        fallback = Path(tempfile.gettempdir()) / "resume_ats_matcher"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def get_config() -> AppConfig:
    """Build current AppConfig from environment variables with safe defaults."""
    state_dir = get_state_dir()
    return AppConfig(
        log_level=os.getenv("APP_LOG_LEVEL", "INFO").strip().upper(),
        weight_hard_skill=_get_float("WEIGHT_HARD_SKILL", 2.0),
        weight_tool_platform=_get_float("WEIGHT_TOOL_PLATFORM", 1.8),
        weight_certification=_get_float("WEIGHT_CERTIFICATION", 1.6),
        weight_soft_skill=_get_float("WEIGHT_SOFT_SKILL", 1.0),
        weight_domain_term=_get_float("WEIGHT_DOMAIN_TERM", 1.2),
        min_resume_words=_get_int("MIN_RESUME_WORDS", 200),
        max_resume_words=_get_int("MAX_RESUME_WORDS", 1100),
        state_dir=state_dir,
        log_file=state_dir / "app.log",
    )


def get_weight_hard_skill() -> float:
    return get_config().weight_hard_skill


def get_weight_tool_platform() -> float:
    return get_config().weight_tool_platform


def get_weight_certification() -> float:
    return get_config().weight_certification


def get_weight_soft_skill() -> float:
    return get_config().weight_soft_skill


def get_min_resume_words() -> int:
    return get_config().min_resume_words


def get_max_resume_words() -> int:
    return get_config().max_resume_words
