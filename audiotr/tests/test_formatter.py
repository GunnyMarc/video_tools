"""
Unit tests for the MarkdownFormatter module.
"""

import os
import tempfile
import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.formatter import MarkdownFormatter, MarkdownStyle
from src.transcriber import TranscriptionResult, TranscriptSegment


class TestMarkdownFormatter:
    """Tests for MarkdownFormatter class."""

    @pytest.fixture
    def sample_segments(self):
        """Create sample transcript segments for testing."""
        return [
            TranscriptSegment(id=0, start=0.0, end=3.5, text="Hello and welcome."),
            TranscriptSegment(id=1, start=3.5, end=7.2, text="Today we discuss Python."),
            TranscriptSegment(id=2, start=7.2, end=12.0, text="Let us begin."),
        ]

    @pytest.fixture
    def sample_result(self, sample_segments):
        """Create a sample transcription result for testing."""
        return TranscriptionResult(
            text="Hello and welcome. Today we discuss Python. Let us begin.",
            segments=sample_segments,
            language="en",
            language_probability=0.99,
            duration=12.0,
            model_used="base"
        )

    def test_markdown_styles_enum(self):
        """Test MarkdownStyle enum values."""
        assert MarkdownStyle.SIMPLE.value == "simple"
        assert MarkdownStyle.TIMESTAMPED.value == "timestamped"
        assert MarkdownStyle.DETAILED.value == "detailed"
        assert MarkdownStyle.SRT_STYLE.value == "srt_style"

    def test_format_simple(self, sample_result):
        """Test simple markdown formatting."""
        formatter = MarkdownFormatter(style="simple", include_metadata=False)
        result = formatter.format(sample_result)

        assert "## Transcript" in result
        assert sample_result.text in result
        assert "00:00" not in result  # No timestamps in simple mode

    def test_format_timestamped(self, sample_result):
        """Test timestamped markdown formatting."""
        formatter = MarkdownFormatter(style="timestamped", include_metadata=False)
        result = formatter.format(sample_result)

        assert "## Transcript" in result
        assert "**[00:00" in result  # Has timestamps
        assert "Hello and welcome." in result

    def test_format_detailed(self, sample_result):
        """Test detailed markdown formatting."""
        formatter = MarkdownFormatter(style="detailed", include_metadata=True)
        result = formatter.format(sample_result)

        assert "## Metadata" in result
        assert "## Transcript" in result
        assert "## Statistics" in result
        assert "Segment 1" in result
        assert "| Property | Value |" in result

    def test_format_srt_style(self, sample_result):
        """Test SRT-style markdown formatting."""
        formatter = MarkdownFormatter(style="srt_style", include_metadata=False)
        result = formatter.format(sample_result)

        assert "```srt" in result
        assert "```" in result
        assert "-->" in result  # SRT timing format

    def test_include_metadata(self, sample_result):
        """Test metadata inclusion."""
        # With metadata
        formatter = MarkdownFormatter(style="simple", include_metadata=True)
        result = formatter.format(sample_result)
        assert "## Metadata" in result
        assert "Language:" in result

        # Without metadata
        formatter = MarkdownFormatter(style="simple", include_metadata=False)
        result = formatter.format(sample_result)
        assert "## Metadata" not in result

    def test_audio_info_in_metadata(self, sample_result):
        """Test audio info is included in metadata."""
        formatter = MarkdownFormatter(style="timestamped", include_metadata=True)

        audio_info = {
            "duration_formatted": "05:30",
            "format": "mp3",
            "sample_rate": 44100,
            "channels": 2,
        }

        result = formatter.format(
            sample_result,
            audio_path="/path/to/audio.mp3",
            audio_info=audio_info
        )

        assert "audio.mp3" in result
        assert "05:30" in result

    def test_save_creates_file(self, sample_result):
        """Test saving markdown to file."""
        formatter = MarkdownFormatter()
        content = formatter.format(sample_result)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_transcript.md")
            saved_path = formatter.save(content, output_path)

            assert os.path.exists(saved_path)
            with open(saved_path, "r") as f:
                saved_content = f.read()
            assert saved_content == content

    def test_save_creates_directories(self, sample_result):
        """Test that save creates parent directories."""
        formatter = MarkdownFormatter()
        content = formatter.format(sample_result)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "subdir", "nested", "transcript.md")
            saved_path = formatter.save(content, output_path, create_dirs=True)

            assert os.path.exists(saved_path)

    def test_generate_output_path(self):
        """Test output path generation."""
        formatter = MarkdownFormatter()

        # Default behavior
        path = formatter.generate_output_path("/audio/my_recording.mp3")
        assert path.endswith("my_recording_transcript.md")
        assert "/audio/" in path

        # With custom output directory
        path = formatter.generate_output_path(
            "/audio/my_recording.mp3",
            output_dir="/output"
        )
        assert "/output/" in path
        assert "my_recording_transcript.md" in path


class TestTranscriptSegment:
    """Tests for TranscriptSegment data class."""

    def test_duration_property(self):
        """Test segment duration calculation."""
        segment = TranscriptSegment(id=0, start=5.0, end=10.5, text="Test")
        assert segment.duration == 5.5

    def test_formatted_times(self):
        """Test time formatting."""
        segment = TranscriptSegment(id=0, start=65.5, end=125.75, text="Test")

        assert segment.start_formatted == "01:05.500"
        assert segment.end_formatted == "02:05.750"

    def test_formatted_times_with_hours(self):
        """Test time formatting with hours."""
        segment = TranscriptSegment(id=0, start=3665.5, end=3725.0, text="Test")

        assert "01:01:05" in segment.start_formatted
        assert "01:02:05" in segment.end_formatted


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
