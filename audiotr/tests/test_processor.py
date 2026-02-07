"""
Unit tests for the AudioProcessor module.
"""

import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.processor import AudioProcessor, AudioProcessingError, SUPPORTED_FORMATS


class TestAudioProcessor:
    """Tests for AudioProcessor class."""

    def test_supported_formats(self):
        """Test that expected audio formats are supported."""
        assert ".mp3" in SUPPORTED_FORMATS
        assert ".wav" in SUPPORTED_FORMATS
        assert ".aac" in SUPPORTED_FORMATS
        assert ".flac" in SUPPORTED_FORMATS
        assert ".m4a" in SUPPORTED_FORMATS
        assert ".ogg" in SUPPORTED_FORMATS
        assert ".wma" in SUPPORTED_FORMATS
        assert ".opus" in SUPPORTED_FORMATS
        assert ".aiff" in SUPPORTED_FORMATS
        assert ".alac" in SUPPORTED_FORMATS

    def test_is_supported_format(self):
        """Test format validation."""
        with patch.object(AudioProcessor, '_verify_ffmpeg'):
            processor = AudioProcessor()

            assert processor.is_supported_format("audio.mp3") is True
            assert processor.is_supported_format("audio.MP3") is True
            assert processor.is_supported_format("audio.wav") is True
            assert processor.is_supported_format("audio.flac") is True
            assert processor.is_supported_format("audio.m4a") is True
            assert processor.is_supported_format("audio.ogg") is True
            assert processor.is_supported_format("audio.txt") is False
            assert processor.is_supported_format("audio.pdf") is False
            assert processor.is_supported_format("audio.mov") is False

    def test_format_duration(self):
        """Test duration formatting."""
        with patch.object(AudioProcessor, '_verify_ffmpeg'):
            processor = AudioProcessor()

            assert processor._format_duration(0) == "00:00"
            assert processor._format_duration(65) == "01:05"
            assert processor._format_duration(3661) == "01:01:01"

    def test_prepare_audio_file_not_found(self):
        """Test error handling for missing files."""
        with patch.object(AudioProcessor, '_verify_ffmpeg'):
            processor = AudioProcessor()

            with pytest.raises(AudioProcessingError, match="not found"):
                processor.prepare_audio("/nonexistent/audio.mp3")

    def test_prepare_audio_unsupported_format(self):
        """Test error handling for unsupported formats."""
        with patch.object(AudioProcessor, '_verify_ffmpeg'):
            processor = AudioProcessor()

            # Create a temp file with unsupported extension
            with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
                temp_path = f.name

            try:
                with pytest.raises(AudioProcessingError, match="Unsupported format"):
                    processor.prepare_audio(temp_path)
            finally:
                os.unlink(temp_path)


class TestSupportedFormats:
    """Tests for supported format constants."""

    def test_all_required_formats_present(self):
        """Ensure all common audio formats are supported."""
        required = {".mp3", ".wav", ".aac", ".flac", ".m4a", ".ogg"}
        assert required.issubset(SUPPORTED_FORMATS)

    def test_formats_are_lowercase(self):
        """Ensure all format extensions are lowercase."""
        for fmt in SUPPORTED_FORMATS:
            assert fmt == fmt.lower()
            assert fmt.startswith(".")

    def test_no_video_formats(self):
        """Ensure no video formats are in the supported list."""
        video_formats = {".mov", ".mpeg", ".mpg", ".mkv", ".mp4", ".avi", ".webm"}
        assert SUPPORTED_FORMATS.isdisjoint(video_formats)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
