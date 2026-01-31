#!/usr/bin/env python3
"""
Video Transcriber - Main Entry Point

Transcribe .mov, .mpeg, and .mkv video files to markdown.

Usage:
    python main.py transcribe video.mov
    python main.py transcribe video.mkv --model medium --style detailed
    python main.py batch video1.mov video2.mpeg video3.mkv
    python main.py info video.mov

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
