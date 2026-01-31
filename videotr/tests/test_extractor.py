"""
Unit tests for the AudioExtractor module.
"""

import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.extractor import AudioExtractor, AudioExtractionError, SUPPORTED_FORMATS


class TestAudioExtractor:
    """Tests for AudioExtractor class."""

    def test_supported_formats(self):
        """Test that expected formats are supported."""
        assert ".mov" in SUPPORTED_FORMATS
        assert ".mpeg" in SUPPORTED_FORMATS
        assert ".mkv" in SUPPORTED_FORMATS
        assert ".mp4" in SUPPORTED_FORMATS

    def test_is_supported_format(self):
        """Test format validation."""
        with patch.object(AudioExtractor, '_verify_ffmpeg'):
            extractor = AudioExtractor()

            assert extractor.is_supported_format("video.mov") is True
            assert extractor.is_supported_format("video.MOV") is True
            assert extractor.is_supported_format("video.mpeg") is True
            assert extractor.is_supported_format("video.mkv") is True
            assert extractor.is_supported_format("video.txt") is False
            assert extractor.is_supported_format("video.pdf") is False

    def test_format_duration(self):
        """Test duration formatting."""
        with patch.object(AudioExtractor, '_verify_ffmpeg'):
            extractor = AudioExtractor()

            assert extractor._format_duration(0) == "00:00"
            assert extractor._format_duration(65) == "01:05"
            assert extractor._format_duration(3661) == "01:01:01"

    def test_extract_audio_file_not_found(self):
        """Test error handling for missing files."""
        with patch.object(AudioExtractor, '_verify_ffmpeg'):
            extractor = AudioExtractor()

            with pytest.raises(AudioExtractionError, match="not found"):
                extractor.extract_audio("/nonexistent/video.mov")

    def test_extract_audio_unsupported_format(self):
        """Test error handling for unsupported formats."""
        with patch.object(AudioExtractor, '_verify_ffmpeg'):
            extractor = AudioExtractor()

            # Create a temp file with unsupported extension
            with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
                temp_path = f.name

            try:
                with pytest.raises(AudioExtractionError, match="Unsupported format"):
                    extractor.extract_audio(temp_path)
            finally:
                os.unlink(temp_path)


class TestSupportedFormats:
    """Tests for supported format constants."""

    def test_all_required_formats_present(self):
        """Ensure .mov, .mpeg, and .mkv are supported as per requirements."""
        required = {".mov", ".mpeg", ".mkv"}
        assert required.issubset(SUPPORTED_FORMATS)

    def test_formats_are_lowercase(self):
        """Ensure all format extensions are lowercase."""
        for fmt in SUPPORTED_FORMATS:
            assert fmt == fmt.lower()
            assert fmt.startswith(".")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
