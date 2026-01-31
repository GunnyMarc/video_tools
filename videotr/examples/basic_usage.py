#!/usr/bin/env python3
"""
Basic usage examples for the Video Transcriber.

This script demonstrates how to use the video transcriber
programmatically in your Python code.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def example_single_video():
    """Example: Transcribe a single video file."""
    from src import TranscriptionPipeline

    # Create a pipeline with default settings
    pipeline = TranscriptionPipeline(
        model="base",           # Use 'base' model (good balance)
        style="timestamped",    # Include timestamps in output
        language=None           # Auto-detect language
    )

    # Process a video file
    result = pipeline.process(
        video_path="path/to/your/video.mov",
        output_path="output/transcript.md"  # Optional
    )

    if result.success:
        print(f"Transcription successful!")
        print(f"Output saved to: {result.output_path}")
        print(f"Detected language: {result.transcription.language}")
        print(f"Total words: {result.transcription.word_count}")
        print(f"Total segments: {result.transcription.segment_count}")
    else:
        print(f"Transcription failed: {result.error}")


def example_with_callback():
    """Example: Transcribe with progress callback."""
    from src import TranscriptionPipeline

    def on_progress(progress: float, message: str):
        """Called during transcription with progress updates."""
        percent = progress * 100
        print(f"[{percent:5.1f}%] {message}")

    pipeline = TranscriptionPipeline(model="small")

    result = pipeline.process(
        video_path="path/to/your/video.mkv",
        progress_callback=on_progress
    )


def example_batch_processing():
    """Example: Batch process multiple videos."""
    from src import TranscriptionPipeline

    pipeline = TranscriptionPipeline(
        model="base",
        style="detailed"
    )

    videos = [
        "videos/lecture1.mov",
        "videos/lecture2.mpeg",
        "videos/lecture3.mkv"
    ]

    def on_batch_progress(current: int, total: int, message: str):
        print(f"[{current + 1}/{total}] {message}")

    results = pipeline.process_batch(
        video_paths=videos,
        output_dir="transcripts/",
        progress_callback=on_batch_progress
    )

    # Print summary
    successful = sum(1 for r in results if r.success)
    print(f"\nCompleted: {successful}/{len(results)} videos transcribed")


def example_individual_components():
    """Example: Use individual components for more control."""
    from src import AudioExtractor, Transcriber, MarkdownFormatter

    video_path = "path/to/your/video.mov"

    # Step 1: Extract audio from video
    extractor = AudioExtractor()

    # Get video information first
    video_info = extractor.get_video_info(video_path)
    print(f"Video duration: {video_info['duration_formatted']}")
    print(f"Has audio: {video_info['has_audio']}")

    # Extract audio to temporary file
    audio_path = extractor.extract_audio(
        video_path,
        audio_format="wav",
        sample_rate=16000,  # 16kHz is optimal for Whisper
        mono=True
    )
    print(f"Audio extracted to: {audio_path}")

    # Step 2: Transcribe audio
    transcriber = Transcriber(model_name="base")
    transcription = transcriber.transcribe(
        audio_path,
        language=None,          # Auto-detect
        word_timestamps=False   # Set to True for word-level timing
    )

    print(f"Detected language: {transcription.language}")
    print(f"Total segments: {len(transcription.segments)}")

    # Access individual segments
    for segment in transcription.segments[:5]:
        print(f"  [{segment.start_formatted}] {segment.text}")

    # Step 3: Format as markdown
    formatter = MarkdownFormatter(
        style="timestamped",
        include_metadata=True
    )

    markdown_content = formatter.format(
        transcription,
        video_path=video_path,
        video_info=video_info
    )

    # Save to file
    output_path = formatter.save(markdown_content, "output/transcript.md")
    print(f"Markdown saved to: {output_path}")

    # Cleanup temporary audio file
    extractor.cleanup(audio_path)


def example_different_styles():
    """Example: Generate transcripts in different markdown styles."""
    from src import MarkdownFormatter
    from src.transcriber import TranscriptionResult, TranscriptSegment

    # Create a sample transcription result
    segments = [
        TranscriptSegment(id=0, start=0.0, end=3.5, text="Hello and welcome."),
        TranscriptSegment(id=1, start=3.5, end=7.2, text="Today we'll learn about Python."),
        TranscriptSegment(id=2, start=7.2, end=12.0, text="Let's start with the basics."),
    ]

    result = TranscriptionResult(
        text="Hello and welcome. Today we'll learn about Python. Let's start with the basics.",
        segments=segments,
        language="en",
        language_probability=0.99,
        duration=12.0,
        model_used="base"
    )

    # Generate in different styles
    styles = ["simple", "timestamped", "detailed", "srt_style"]

    for style in styles:
        formatter = MarkdownFormatter(style=style, include_metadata=True)
        markdown = formatter.format(result, video_path="example.mov")

        output_path = f"output/transcript_{style}.md"
        formatter.save(markdown, output_path)
        print(f"Generated {style} style: {output_path}")


if __name__ == "__main__":
    print("Video Transcriber Examples")
    print("=" * 50)
    print()
    print("Available examples:")
    print("  1. example_single_video()")
    print("  2. example_with_callback()")
    print("  3. example_batch_processing()")
    print("  4. example_individual_components()")
    print("  5. example_different_styles()")
    print()
    print("Uncomment the example you want to run in the script,")
    print("or call the functions directly from Python.")
