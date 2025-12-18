"""Configuration and constants for MC T Blacklight"""

from enum import Enum
from pathlib import Path
from typing import Literal

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Documentation paths
DOCS_DIR = PROJECT_ROOT
SYSTEM_PROMPT_PATH = DOCS_DIR / "mc_t_blacklight_system_prompt.md"
BIBLE_PATH = DOCS_DIR / "mc_t_blacklight_blacklight_bible.md"

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAG_CONTENT_DIR = DATA_DIR / "rag_content"
DATASETS_DIR = DATA_DIR / "datasets"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"

# Ensure data directories exist
DATA_DIR.mkdir(exist_ok=True)
RAG_CONTENT_DIR.mkdir(exist_ok=True)
DATASETS_DIR.mkdir(exist_ok=True)
EMBEDDINGS_DIR.mkdir(exist_ok=True)


class Mode(str, Enum):
    """Operational modes for the chatbot"""
    CHAT = "chat"
    COACH = "coach"
    COLLAB = "collab"


class Intensity(str, Enum):
    """Response intensity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RhymeScheme(str, Enum):
    """Rhyme scheme options"""
    FREE = "free"
    AABB = "aabb"
    ABAB = "abab"
    INTERNAL_ONLY = "internal-only"


class Cleanliness(str, Enum):
    """Content cleanliness levels"""
    CLEAN = "clean"
    EXPLICIT = "explicit"


# Default style controls
DEFAULT_INTENSITY = Intensity.MEDIUM
DEFAULT_RHYME_DENSITY = 2
DEFAULT_SCHEME = RhymeScheme.FREE
DEFAULT_CLEANLINESS = Cleanliness.EXPLICIT
DEFAULT_MODE = Mode.CHAT

