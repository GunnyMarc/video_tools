#!/usr/bin/env python3
"""
Video Transcriber - Main Entry Point

Transcribe .mov, .mpeg, .mkv, .mp4, .avi, and .webm video files to markdown.

Usage:
    python main.py
    python main.py --model medium --device cuda
    python main.py -l en --style detailed
    python main.py --configure
    python main.py --clear-cache
    python main.py --help

For more options:
    python main.py --help
"""

import sys
from pathlib import Path

# Add src to path for direct execution
sys.path.insert(0, str(Path(__file__).parent))

from src.cli import main


if __name__ == "__main__":
    main()
