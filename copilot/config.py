"""Paths, constants and environment loading."""
from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"
if load_dotenv:
    load_dotenv(ENV_PATH)

DATA_DIR = Path(os.getenv("COPILOT_DATA_DIR", ROOT / "data"))
KB_DIR = Path(os.getenv("COPILOT_KB_DIR", ROOT / "knowledge_base"))
SEED_DIR = ROOT / "knowledge_base" / "registry"
PROMPTS_DIR = ROOT / "prompts"
DB_PATH = DATA_DIR / "brain_research.db"

DOC_CATEGORIES = [
    "documentation",
    "operators",
    "datasets",
    "examples",
    "failed_examples",
    "research_notes",
    "submission_requirements",
]

FAMILIES = [
    "momentum", "reversal", "value", "quality", "sentiment", "event-driven",
    "volatility", "liquidity", "industry-relative", "interaction", "other",
]

STATUSES = ["Pending", "Needs improvement", "Successful", "Failed"]
REG_STATUSES = ["UNVERIFIED", "VERIFIED"]
