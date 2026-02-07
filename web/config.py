"""Web configuration: sys.path setup, constants from sibling packages, settings."""

import os
import sys

# Resolve repo root (parent of web/)
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Add repo root to sys.path so sibling packages are importable:
#   from videotr.src.pipeline import TranscriptionPipeline
#   from audiotr.src.pipeline import TranscriptionPipeline
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

# transtr/summarizer.py uses a bare import: "from config_manager import ..."
# This only resolves if transtr/ itself is on sys.path.
TRANSTR_DIR = os.path.join(REPO_ROOT, "transtr")
if TRANSTR_DIR not in sys.path:
    sys.path.insert(0, TRANSTR_DIR)

# --- Import constants from sibling packages (read-only) ---

from videotr.src.config import WHISPER_MODELS, DEVICE_CHOICES
from videotr.src.extractor import SUPPORTED_FORMATS as VIDEO_FORMATS
from audiotr.src.processor import SUPPORTED_FORMATS as AUDIO_FORMATS
from transtr.config_manager import (
    AVAILABLE_MODELS as SUMMARIZER_MODELS,
    MODEL_DISPLAY_LABELS,
    is_openai_model,
    is_google_model,
    is_cloud_model,
)

MARKDOWN_STYLES = ["simple", "timestamped", "detailed", "srt_style"]
TRANSCRIPT_FORMATS = {".txt", ".md", ".csv", ".rtf", ".tsv"}

INPUT_DIRS = {
    "videotr": os.path.join(REPO_ROOT, "videotr", "input"),
    "audiotr": os.path.join(REPO_ROOT, "audiotr", "input"),
    "transtr": os.path.join(REPO_ROOT, "transtr", "input"),
}


class WebSettings:
    """Mutable settings stored in app.state. Updated via /settings page."""

    def __init__(self):
        self.whisper_model: str = "base"
        self.device: str = "auto"
        self.language: str = "auto"
        self.markdown_style: str = "timestamped"
        self.include_metadata: bool = True
        self.ollama_base_url: str = "http://localhost:11434"

    def get_effective_device(self):
        return None if self.device == "auto" else self.device

    def get_effective_language(self):
        return None if self.language == "auto" else self.language

    def to_dict(self):
        return {
            "whisper_model": self.whisper_model,
            "device": self.device,
            "language": self.language,
            "markdown_style": self.markdown_style,
            "include_metadata": self.include_metadata,
            "ollama_base_url": self.ollama_base_url,
        }
