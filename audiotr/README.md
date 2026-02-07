# Audio Transcriber

A Python tool to transcribe audio files and output the transcript to markdown format using OpenAI Whisper and FFmpeg.

## Features

- **Multiple Audio Formats**: Supports `.mp3`, `.wav`, `.aac`, `.flac`, `.m4a`, `.ogg`, `.wma`, `.opus`, `.aiff`, and `.alac`
- **Accurate Transcription**: Uses OpenAI Whisper for state-of-the-art speech recognition
- **Multiple Output Styles**: Simple, timestamped, detailed, or SRT-style markdown
- **Batch Processing**: Transcribe multiple audio files at once
- **Language Detection**: Automatically detects spoken language or accepts a language code
- **GPU Acceleration**: CUDA support for faster transcription
- **Smart Conversion**: Skips format conversion when audio is already 16kHz mono WAV
- **Persistent Configuration**: INI-based config file (`audiotr.conf`) with interactive setup on first run
- **Interactive Config Editor**: Reconfigure settings at any time with `--configure`
- **Cache Cleanup**: Remove `__pycache__` directories with `--clear-cache`

## Prerequisites

### System Requirements

1. **Python 3.8+**
2. **FFmpeg** - Required for audio format conversion

   ```bash
   # macOS
   brew install ffmpeg

   # Ubuntu/Debian
   sudo apt update && sudo apt install ffmpeg

   # Fedora/RHEL
   sudo dnf install ffmpeg

   # Arch Linux
   sudo pacman -S ffmpeg

   # Windows (using Chocolatey)
   choco install ffmpeg
   ```

3. **CUDA** (optional) - For GPU acceleration with NVIDIA GPUs

## Installation

1. Clone or navigate to the repository:

   ```bash
   cd audiotr
   ```

2. Create a virtual environment (recommended):

   ```bash
   python -m venv audiotr
   source audiotr/bin/activate  # Linux/macOS
   # or
   audiotr\Scripts\activate     # Windows
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. (Optional) Install as a package:

   ```bash
   pip install -e .
   ```

## Usage

### Interactive Mode (Default)

Running `python main.py` launches an interactive session that walks through configuration on first run, then prompts for transcription mode (single or batch), source files, and processing options.

```bash
# Interactive mode with defaults from audiotr.conf
python main.py

# Override model and device via flags
python main.py --model medium --device cuda

# Override language and style
python main.py -l en --style detailed

# Keep converted audio files
python main.py --keep-converted

# Suppress progress output
python main.py -q
```

### CLI Flags and Switches

| Flag | Short | Description |
|------|-------|-------------|
| `--model MODEL` | `-m` | Whisper model to use. Overrides `audiotr.conf`. Choices: `tiny`, `base`, `small`, `medium`, `large`, `large-v2`, `large-v3` |
| `--device DEVICE` | | Processing device. Choices: `cuda`, `cpu`. Overrides `audiotr.conf`. |
| `--language CODE` | `-l` | Language code (e.g., `en`, `es`, `fr`). Overrides `audiotr.conf`. |
| `--style STYLE` | `-s` | Markdown formatting style. Choices: `simple`, `timestamped` (default), `detailed`, `srt_style`. |
| `--keep-converted` | | Retain the converted WAV file after transcription (only applies when format conversion occurs). |
| `--no-metadata` | | Exclude metadata header from the markdown output. |
| `--quiet` | `-q` | Suppress the banner, progress bar, and summary output. Prints only the output file path. |
| `--configure` | | Open the interactive config editor to review and update `audiotr.conf`, then exit. |
| `--clear-cache` | | Remove all `__pycache__` directories recursively and exit. |
| `--version` | | Show the version and exit. |
| `--help` | | Show help message and exit. |

### Subcommands

Subcommands are available for quick lookups without entering interactive mode:

```bash
# Display audio file metadata (duration, codec, channels, sample rate, bitrate)
python main.py info recording.mp3

# List available Whisper models with specs
python main.py models

# List supported audio formats
python main.py formats
```

### Configuration

On first run, audiotr creates `conf/audiotr.conf` and prompts for:

- **Input directory** — where source audio files are located
- **Stage directory** — temporary files during processing
- **Output directory** — where transcripts are saved
- **Logs directory** — processing logs
- **Whisper model** — default model for transcription
- **Language** — default language or `auto` for detection
- **Device** — `auto`, `cuda`, or `cpu`
- **Source location** — working directory for file lookups

CLI flags override config file values for the current run without modifying the config file.

```ini
[Model]
model = base

[Directories]
input_dir = /path/to/audio
stage_dir = /path/to/temp
output_dir = /path/to/transcripts
logs_dir = /path/to/logs

[Language]
language = auto

[Processing]
device = auto

[Location]
source = /path/to/working/dir
```

To reconfigure at any time:

```bash
python main.py --configure
```

### Python API

```python
from src import TranscriptionPipeline

# Create pipeline
pipeline = TranscriptionPipeline(
    model="base",           # Whisper model
    style="timestamped",    # Markdown style
    language=None           # Auto-detect language
)

# Transcribe an audio file
result = pipeline.process("recording.mp3")

if result.success:
    print(f"Saved to: {result.output_path}")
    print(f"Words: {result.transcription.word_count}")
else:
    print(f"Error: {result.error}")
```

#### Using Individual Components

```python
from src import AudioProcessor, Transcriber, MarkdownFormatter

# Validate and prepare audio
processor = AudioProcessor()
whisper_path, was_converted = processor.prepare_audio("recording.mp3")

# Transcribe
transcriber = Transcriber(model_name="base")
result = transcriber.transcribe(whisper_path)

# Format as markdown
formatter = MarkdownFormatter(style="timestamped")
markdown = formatter.format(result, audio_path="recording.mp3")

# Save
formatter.save(markdown, "transcript.md")
```

## Whisper Models

| Model | Parameters | Speed | Accuracy | VRAM Required |
|-------|-----------|-------|----------|---------------|
| tiny | 39M | Fastest | Lower | ~1 GB |
| base | 74M | Fast | Good | ~1 GB |
| small | 244M | Medium | Better | ~2 GB |
| medium | 769M | Slower | High | ~5 GB |
| large | 1550M | Slowest | Highest | ~10 GB |
| large-v2 | 1550M | Slowest | Highest | ~10 GB |
| large-v3 | 1550M | Slowest | Highest | ~10 GB |

### Model Descriptions

**tiny** is the smallest and fastest Whisper model at 39 million parameters. It is suited for quick drafts or real-time previews where speed matters more than precision. Expect noticeable word errors, missed phrases, and weaker performance on accented or low-quality audio compared to larger models.

**base** doubles the parameter count to 74 million and delivers a meaningful jump in accuracy while remaining fast enough for everyday use. It handles clear speech well and is the default model in audiotr, making it a practical starting point for most transcription tasks before deciding whether a larger model is needed.

**small** scales to 244 million parameters and noticeably reduces word error rates across a wider range of accents, background noise levels, and speaking speeds. It strikes a middle ground between quality and resource usage, running comfortably on most modern hardware without a dedicated GPU.

**medium** reaches 769 million parameters and produces high-accuracy transcripts that approach the quality ceiling of the Whisper family. It handles multilingual content, technical vocabulary, and overlapping speakers better than the smaller models, though it requires roughly 5 GB of VRAM and runs considerably slower on CPU.

**large** is the original full-size Whisper model at 1.55 billion parameters. It was the first model to reach Whisper's top-tier accuracy and remains a reliable choice when maximum quality is needed. It requires approximately 10 GB of VRAM, making a dedicated GPU strongly recommended.

**large-v2** shares the same 1.55 billion parameter architecture as large but was trained on additional data and with improved training procedures. It reduces hallucinations, improves timestamp accuracy, and performs better on long-form audio and less common languages compared to the original large model.

**large-v3** is the latest iteration of the full-size model. It incorporates further training refinements, better handling of punctuation and capitalization, and improved robustness to background music and environmental noise. For production-quality transcription where accuracy is the priority, large-v3 is the recommended choice.

### Recommendations

- Use `base` for quick transcriptions and everyday use
- Use `small` or `medium` for better accuracy on varied audio
- Use `large-v3` for production quality (GPU strongly recommended)

## Markdown Output Styles

### Simple
Plain text without timestamps.

### Timestamped (Default)
```markdown
**[00:00.000]** Hello and welcome to this recording.
**[00:03.500]** Today we'll be discussing...
```

### Detailed
Includes metadata table, segment information with duration, and statistics.

### SRT Style
Subtitle format embedded in a markdown code block.

## Output Example

```markdown
# Audio Transcript: my_recording

## Metadata

- **Source File:** `my_recording.mp3`
- **Duration:** 05:32
- **Language:** en
- **Model Used:** Whisper base
- **Word Count:** 847
- **Segments:** 42

## Transcript

**[00:00.000]** Welcome to this tutorial on Python programming.
**[00:04.250]** In this session, we'll cover the basics of...
```

## Project Structure

```
audiotr/
├── main.py              # Entry point
├── requirements.txt     # Dependencies
├── setup.py             # Package configuration
├── README.md            # This file
├── src/
│   ├── __init__.py      # Package exports
│   ├── cli.py           # Command-line interface (Click)
│   ├── config.py        # Configuration management
│   ├── processor.py     # Audio validation and conversion (FFmpeg)
│   ├── transcriber.py   # Speech-to-text (Whisper)
│   ├── formatter.py     # Markdown formatting
│   └── pipeline.py      # Full workflow orchestration
├── conf/                # Runtime config (gitignored)
│   └── audiotr.conf     # Generated on first run
├── tests/               # Unit tests
├── examples/            # Usage examples
└── output/              # Default output directory
```

## Device Selection (CPU/GPU)

The transcriber supports both CPU and GPU (CUDA) processing:

| Option | Flag | Description |
|--------|------|-------------|
| Auto-detect | *(no flag)* | Automatically uses CUDA if available, otherwise CPU |
| Force GPU | `--device cuda` | Explicitly use NVIDIA GPU with CUDA |
| Force CPU | `--device cpu` | Explicitly use CPU only |

### GPU Requirements

- NVIDIA GPU with CUDA support
- CUDA toolkit installed on your system
- Sufficient VRAM for your chosen model (see [Whisper Models](#whisper-models) table)

**Tip:** For best results with GPU, use larger models (`medium`, `large-v3`) which benefit most from GPU acceleration.

## Troubleshooting

### FFmpeg Not Found
Ensure FFmpeg is installed and in your PATH:
```bash
ffmpeg -version
```

### CUDA Out of Memory
Use a smaller model or force CPU:
```bash
python main.py --model small --device cpu
```

### Slow Transcription
- Use a smaller model (`tiny` or `base`)
- Enable GPU acceleration with CUDA
- Ensure no other GPU-intensive tasks are running

## License

MIT License
