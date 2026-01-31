"""
Command-line interface for video transcription.

Provides a user-friendly CLI for transcribing video files to markdown.
"""

import os
import sys
from pathlib import Path
from typing import Optional, List

import click

from .pipeline import TranscriptionPipeline
from .extractor import SUPPORTED_FORMATS


WHISPER_MODELS = ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"]
MARKDOWN_STYLES = ["simple", "timestamped", "detailed", "srt_style"]


def print_banner():
    """Print the application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║           VIDEO TRANSCRIBER - Video to Markdown           ║
║        Supports: .mov, .mpeg, .mkv, .mp4, .avi, .webm     ║
╚═══════════════════════════════════════════════════════════╝
    """
    click.echo(click.style(banner, fg="cyan"))


def validate_video_path(ctx, param, value):
    """Validate that the video file exists and is supported."""
    if value is None:
        return None

    path = Path(value)

    if not path.exists():
        raise click.BadParameter(f"File not found: {value}")

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise click.BadParameter(
            f"Unsupported format: {path.suffix}. "
            f"Supported: {', '.join(sorted(SUPPORTED_FORMATS))}"
        )

    return str(path.absolute())


def validate_video_paths(ctx, param, value):
    """Validate multiple video file paths."""
    validated = []
    for v in value:
        validated.append(validate_video_path(ctx, param, v))
    return validated


@click.group()
@click.version_option(version="1.0.0", prog_name="video-transcribe")
def main():
    """
    Video Transcriber - Convert video files to markdown transcripts.

    Supports .mov, .mpeg, .mkv, .mp4, .avi, and .webm formats.
    Uses OpenAI Whisper for accurate speech-to-text transcription.

    Examples:

        # Transcribe a single video
        video-transcribe transcribe video.mov

        # Use a specific model for better accuracy
        video-transcribe transcribe video.mkv --model medium

        # Batch transcribe multiple videos
        video-transcribe batch video1.mov video2.mpeg video3.mkv

        # Get video information
        video-transcribe info video.mov
    """
    pass


@main.command()
@click.argument("video", callback=validate_video_path)
@click.option(
    "-o", "--output",
    type=click.Path(),
    help="Output markdown file path. Default: <video_name>_transcript.md"
)
@click.option(
    "-m", "--model",
    type=click.Choice(WHISPER_MODELS, case_sensitive=False),
    default="base",
    help="Whisper model to use. Larger models are more accurate but slower."
)
@click.option(
    "-s", "--style",
    type=click.Choice(MARKDOWN_STYLES, case_sensitive=False),
    default="timestamped",
    help="Markdown formatting style."
)
@click.option(
    "-l", "--language",
    type=str,
    default=None,
    help="Language code (e.g., 'en', 'es'). Auto-detects if not specified."
)
@click.option(
    "--device",
    type=click.Choice(["cuda", "cpu"]),
    default=None,
    help="Device to use for transcription. Auto-detects if not specified."
)
@click.option(
    "--keep-audio",
    is_flag=True,
    help="Keep the extracted audio file."
)
@click.option(
    "--no-metadata",
    is_flag=True,
    help="Exclude metadata from the markdown output."
)
@click.option(
    "-q", "--quiet",
    is_flag=True,
    help="Suppress progress output."
)
def transcribe(
    video: str,
    output: Optional[str],
    model: str,
    style: str,
    language: Optional[str],
    device: Optional[str],
    keep_audio: bool,
    no_metadata: bool,
    quiet: bool
):
    """
    Transcribe a video file to markdown.

    VIDEO: Path to the video file to transcribe.
    """
    if not quiet:
        print_banner()
        click.echo(f"Input: {video}")
        click.echo(f"Model: {model}")
        click.echo(f"Style: {style}")
        click.echo("")

    # Create pipeline
    pipeline = TranscriptionPipeline(
        model=model,
        style=style,
        language=language,
        device=device,
        keep_audio=keep_audio,
        include_metadata=not no_metadata
    )

    # Progress callback
    def progress_callback(progress: float, message: str):
        if not quiet:
            bar_width = 30
            filled = int(bar_width * progress)
            bar = "█" * filled + "░" * (bar_width - filled)
            click.echo(f"\r[{bar}] {progress*100:5.1f}% - {message}", nl=False)
            if progress >= 1.0:
                click.echo("")

    # Process video
    result = pipeline.process(video, output, progress_callback if not quiet else None)

    if result.success:
        if not quiet:
            click.echo("")
            click.echo(click.style("✓ Transcription complete!", fg="green", bold=True))
            click.echo(f"  Output: {result.output_path}")
            click.echo(f"  Language: {result.transcription.language}")
            click.echo(f"  Words: {result.transcription.word_count:,}")
            click.echo(f"  Segments: {result.transcription.segment_count}")
        else:
            click.echo(result.output_path)
    else:
        click.echo(click.style(f"✗ Error: {result.error}", fg="red"), err=True)
        sys.exit(1)


@main.command()
@click.argument("videos", nargs=-1, required=True, callback=validate_video_paths)
@click.option(
    "-o", "--output-dir",
    type=click.Path(file_okay=False),
    help="Output directory for transcripts. Default: same as video files."
)
@click.option(
    "-m", "--model",
    type=click.Choice(WHISPER_MODELS, case_sensitive=False),
    default="base",
    help="Whisper model to use."
)
@click.option(
    "-s", "--style",
    type=click.Choice(MARKDOWN_STYLES, case_sensitive=False),
    default="timestamped",
    help="Markdown formatting style."
)
@click.option(
    "-l", "--language",
    type=str,
    default=None,
    help="Language code. Auto-detects if not specified."
)
@click.option(
    "--device",
    type=click.Choice(["cuda", "cpu"]),
    default=None,
    help="Device to use for transcription."
)
def batch(
    videos: List[str],
    output_dir: Optional[str],
    model: str,
    style: str,
    language: Optional[str],
    device: Optional[str]
):
    """
    Batch transcribe multiple video files.

    VIDEOS: Paths to video files to transcribe.
    """
    print_banner()
    click.echo(f"Processing {len(videos)} video(s)...")
    click.echo("")

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    pipeline = TranscriptionPipeline(
        model=model,
        style=style,
        language=language,
        device=device
    )

    def batch_callback(current: int, total: int, message: str):
        click.echo(f"[{current + 1}/{total}] {message}")

    results = pipeline.process_batch(videos, output_dir, batch_callback)

    # Summary
    click.echo("")
    click.echo("=" * 50)
    click.echo("BATCH PROCESSING SUMMARY")
    click.echo("=" * 50)

    successful = [r for r in results if r.success]
    failed = [r for r in results if not r.success]

    click.echo(f"Total: {len(results)}")
    click.echo(click.style(f"Successful: {len(successful)}", fg="green"))

    if failed:
        click.echo(click.style(f"Failed: {len(failed)}", fg="red"))
        click.echo("")
        click.echo("Failed files:")
        for r in failed:
            click.echo(f"  - {Path(r.video_path).name}: {r.error}")

    if successful:
        click.echo("")
        click.echo("Output files:")
        for r in successful:
            click.echo(f"  - {r.output_path}")


@main.command()
@click.argument("video", callback=validate_video_path)
def info(video: str):
    """
    Display information about a video file.

    VIDEO: Path to the video file.
    """
    from .extractor import AudioExtractor

    print_banner()

    extractor = AudioExtractor()
    video_info = extractor.get_video_info(video)

    click.echo(f"File: {Path(video).name}")
    click.echo("")
    click.echo("Video Information:")
    click.echo(f"  Duration: {video_info.get('duration_formatted', 'Unknown')}")
    click.echo(f"  Format: {video_info.get('format', 'Unknown')}")
    click.echo(f"  Has Audio: {'Yes' if video_info.get('has_audio') else 'No'}")

    if video_info.get("has_audio"):
        click.echo("")
        click.echo("Audio Track:")
        click.echo(f"  Codec: {video_info.get('audio_codec', 'Unknown')}")
        click.echo(f"  Sample Rate: {video_info.get('sample_rate', 'Unknown')} Hz")
        click.echo(f"  Channels: {video_info.get('channels', 'Unknown')}")


@main.command()
def models():
    """List available Whisper models with descriptions."""
    print_banner()

    click.echo("Available Whisper Models:")
    click.echo("")

    model_info = [
        ("tiny", "~39M params", "Fastest, lowest accuracy", "~1GB VRAM"),
        ("base", "~74M params", "Good balance for quick transcriptions", "~1GB VRAM"),
        ("small", "~244M params", "Better accuracy, reasonable speed", "~2GB VRAM"),
        ("medium", "~769M params", "High accuracy, slower", "~5GB VRAM"),
        ("large", "~1550M params", "Best accuracy, slowest", "~10GB VRAM"),
        ("large-v2", "~1550M params", "Improved large model", "~10GB VRAM"),
        ("large-v3", "~1550M params", "Latest large model", "~10GB VRAM"),
    ]

    for name, params, desc, vram in model_info:
        click.echo(f"  {name:12} {params:15} {desc:40} {vram}")

    click.echo("")
    click.echo("Recommendation:")
    click.echo("  - Use 'base' for quick transcriptions")
    click.echo("  - Use 'small' or 'medium' for better accuracy")
    click.echo("  - Use 'large-v3' for best quality (requires GPU)")


@main.command()
def formats():
    """List supported video formats."""
    print_banner()

    click.echo("Supported Video Formats:")
    click.echo("")

    format_info = [
        (".mov", "Apple QuickTime Movie"),
        (".mpeg/.mpg", "MPEG Video"),
        (".mkv", "Matroska Video"),
        (".mp4", "MPEG-4 Video"),
        (".avi", "Audio Video Interleave"),
        (".webm", "WebM Video"),
    ]

    for ext, desc in format_info:
        click.echo(f"  {ext:15} {desc}")


if __name__ == "__main__":
    main()
