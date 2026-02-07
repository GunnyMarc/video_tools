# Verba

A Python toolkit for media transcription and summarization, built around a two-tier processing pipeline. Tier 1 converts video or audio files to markdown transcripts using OpenAI Whisper. Tier 2 summarizes those transcripts using local Ollama LLMs or Anthropic Claude cloud models.

---

## Repository Structure

```
verba/
├── videotr/                   # Video-to-transcript module (Tier 1)
│   ├── main.py                # Entry point
│   ├── setup.py               # Package installation
│   ├── requirements.txt       # Python dependencies
│   ├── src/
│   │   ├── cli.py             # Click CLI interface
│   │   ├── config.py          # Configuration management
│   │   ├── extractor.py       # FFmpeg audio extraction
│   │   ├── transcriber.py     # OpenAI Whisper integration
│   │   ├── formatter.py       # Markdown output formatting
│   │   └── pipeline.py        # Orchestration workflow
│   ├── tests/                 # Unit tests
│   ├── examples/              # Usage examples
│   ├── conf/                  # Runtime config (gitignored)
│   └── output/                # Default output directory
│
├── audiotr/                   # Audio-to-transcript module (Tier 1)
│   ├── main.py                # Entry point
│   ├── setup.py               # Package installation
│   ├── requirements.txt       # Python dependencies
│   ├── src/
│   │   ├── cli.py             # Click CLI interface
│   │   ├── config.py          # Configuration management
│   │   ├── processor.py       # Audio validation and format conversion
│   │   ├── transcriber.py     # OpenAI Whisper integration
│   │   ├── formatter.py       # Markdown output formatting
│   │   └── pipeline.py        # Orchestration workflow
│   ├── tests/                 # Unit tests
│   ├── examples/              # Usage examples
│   ├── conf/                  # Runtime config (gitignored)
│   └── output/                # Default output directory
│
├── transtr/                   # Transcript summarization module (Tier 2)
│   ├── main.py                # Entry point & orchestration
│   ├── config_manager.py      # Config file I/O & model selection
│   ├── system_checks.py       # OS detection & validation
│   ├── summarizer.py          # Ollama/Anthropic API client
│   ├── requirements.txt       # Python dependencies
│   └── conf/                  # Runtime config (gitignored)
│
└── mockups_ios/               # UI/UX prototypes (Swift/SwiftUI)
```

| Directory | Purpose | Details |
|-----------|---------|---------|
| [`videotr/`](videotr/README.md) | Extract audio from video files and transcribe to markdown using OpenAI Whisper and FFmpeg | CLI with multiple commands, batch mode, GPU support, 4 output styles |
| [`audiotr/`](audiotr/README.md) | Transcribe audio files directly to markdown using OpenAI Whisper and FFmpeg | CLI with multiple commands, batch mode, GPU support, smart format conversion |
| [`transtr/`](transtr/README.md) | Summarize transcription files using Ollama (local) or Anthropic Claude (cloud) | Config-driven, multi-format input, dual LLM backend, timestamped logging |
| `mockups_ios/` | Design exploration for iOS interface | Swift/SwiftUI Xcode project ("Jiminy") |

---

## Architecture

### System Overview

```
┌───────────────────────────────────────────────────────────────────────┐
│                              VERBA                                    │
│                                                                       │
│   ┌─────────────────────┐                                            │
│   │   videotr (Tier 1)  │                                            │
│   │                     │                                            │
│   │  Video → Audio      │  .md    ┌─────────────────────┐           │
│   │  Audio → Text       │ ─────▶  │   transtr (Tier 2)  │           │
│   │  Text  → Markdown   │ files   │                     │           │
│   └────────┬────────────┘  ┌────▶ │  Transcript → LLM   │           │
│            │               │      │  LLM → Summary      │           │
│   ┌─────────────────────┐  │      │  Summary → Markdown  │           │
│   │   audiotr (Tier 1)  │  │      └────────┬────────────┘           │
│   │                     │  │               │                         │
│   │  Audio → Validate   │ .md    ┌────────▼────────────┐            │
│   │  Convert → Text     │──┘     │  External Services  │            │
│   │  Text  → Markdown   │        │  • Ollama Server    │            │
│   └────────┬────────────┘        │    (localhost:11434) │            │
│            │                     │  • Anthropic API    │            │
│   ┌────────▼────────────┐        │    (cloud)          │            │
│   │  External Services  │        └─────────────────────┘            │
│   │  • OpenAI Whisper   │                                            │
│   │  • FFmpeg           │                                            │
│   └─────────────────────┘                                            │
└───────────────────────────────────────────────────────────────────────┘
```

---

## End-to-End Data Flow

```
  TIER 1a (videotr)                                         TIER 2 (transtr)
  ─────────────────                                         ────────────────

  Video File        AudioExtractor        Transcriber       MarkdownFormatter
  (.mov/.mp4/       (FFmpeg)              (Whisper)         (4 styles)
   .mkv/etc.)                                                     │
      │                  │                     │                  │
      ▼                  ▼                     ▼                  ▼
  ┌────────┐       ┌──────────┐         ┌───────────┐      ┌───────────┐
  │ Input  │──────▶│ Temp WAV │────────▶│ Segments  │─────▶│ .md File  │──┐
  │ Video  │       │ 16kHz    │         │ + Timing  │      │ Transcript│  │
  └────────┘       │ Mono     │         └───────────┘      └───────────┘  │
                   └──────────┘                                           │
                                                                          │
  TIER 1b (audiotr)                                                       │
  ─────────────────                                                       │
                                                                          ▼
  Audio File        AudioProcessor        Transcriber       ┌────────────────────┐
  (.mp3/.wav/       (FFmpeg)              (Whisper)         │  transtr           │
   .flac/etc.)                                              │  ┌──────────────┐  │
      │                  │                     │            │  │ Instructions │  │
      ▼                  ▼                     ▼            │  │ + Transcript │  │
  ┌────────┐       ┌──────────┐         ┌───────────┐      │  └──────┬───────┘  │
  │ Input  │──────▶│ WAV      │────────▶│ Segments  │──┐   │         │          │
  │ Audio  │       │ 16kHz    │         │ + Timing  │  │   │   ┌─────┴─────┐   │
  └────────┘       │ Mono     │         └───────────┘  │   │   ▼           ▼   │
                   └──────────┘                        │   │ ┌───────┐ ┌──────┐│
                   (skipped if already                 │   │ │Ollama │ │Claude││
                    in correct format)                 │   │ │(local)│ │(API) ││
                                                       │   │ └───┬───┘ └──┬───┘│
                                                       ▼   │     └────┬───┘    │
                                                 ┌──────────┐        ▼        │
                                                 │ .md File │ ┌─────────────┐ │
                                                 │Transcript│ │ Summary .md │ │
                                                 └─────┬────┘ └─────────────┘ │
                                                       └──▶ └─────────────────┘
```

---

## Videotr Internal Architecture

```
main.py
  └─▶ cli.py (Click CLI)
        ├── [default]   ── interactive mode (single or batch)
        ├── info VIDEO  ── display video metadata
        ├── models      ── list Whisper models
        ├── formats     ── list supported formats
        └── --configure ── interactive config editor
              │
              ▼
        pipeline.py (TranscriptionPipeline)
              ├─▶ extractor.py   ── FFmpeg audio extraction
              ├─▶ transcriber.py ── Whisper speech-to-text
              └─▶ formatter.py   ── Markdown output (4 styles)
```

### Key Components

| Module | Class | Responsibility |
|--------|-------|---------------|
| `extractor.py` | `AudioExtractor` | Extract audio from video via FFmpeg, convert to 16kHz mono WAV |
| `transcriber.py` | `Transcriber` | Load Whisper model, transcribe audio to timed segments |
| `formatter.py` | `MarkdownFormatter` | Format transcription results into markdown (simple, timestamped, detailed, srt_style) |
| `pipeline.py` | `TranscriptionPipeline` | Orchestrate extraction → transcription → formatting workflow |
| `cli.py` | — | Click-based CLI with interactive prompts, progress bars, batch mode |
| `config.py` | — | Load/save `videotr.conf`, manage directories and model settings |

### Supported Input Formats (videotr)

`.mov`, `.mpeg`, `.mpg`, `.mkv`, `.mp4`, `.avi`, `.webm`

### Whisper Models

| Model | Parameters | Speed | Accuracy | VRAM |
|-------|-----------|-------|----------|------|
| tiny | 39M | Fastest | Lower | ~1 GB |
| base | 74M | Fast | Good | ~1 GB |
| small | 244M | Medium | Better | ~2 GB |
| medium | 769M | Slower | High | ~5 GB |
| large | 1550M | Slowest | Highest | ~10 GB |
| large-v2 | 1550M | Slowest | Highest | ~10 GB |
| large-v3 | 1550M | Slowest | Highest | ~10 GB |

### Markdown Output Styles

| Style | Description |
|-------|-------------|
| `simple` | Plain text, no timestamps |
| `timestamped` | Inline timestamps `**[HH:MM:SS.mmm]** text` (default) |
| `detailed` | Full metadata, segment tables with duration and statistics |
| `srt_style` | Subtitle format in markdown code block |

### Configuration (videotr.conf)

```ini
[Model]
model = base

[Directories]
input_dir = /path/to/videos
stage_dir = /path/to/temp
output_dir = /path/to/transcripts
logs_dir = /path/to/logs

[Language]
language = auto

[Processing]
device = auto
```

---

## Audiotr Internal Architecture

```
main.py
  └─▶ cli.py (Click CLI)
        ├── [default]   ── interactive mode (single or batch)
        ├── info AUDIO  ── display audio metadata
        ├── models      ── list Whisper models
        ├── formats     ── list supported formats
        └── --configure ── interactive config editor
              │
              ▼
        pipeline.py (TranscriptionPipeline)
              ├─▶ processor.py  ── Audio validation and format conversion
              ├─▶ transcriber.py ── Whisper speech-to-text
              └─▶ formatter.py   ── Markdown output (4 styles)
```

### Key Components

| Module | Class | Responsibility |
|--------|-------|---------------|
| `processor.py` | `AudioProcessor` | Validate audio format, convert to 16kHz mono WAV via FFmpeg (skips if already compatible) |
| `transcriber.py` | `Transcriber` | Load Whisper model, transcribe audio to timed segments |
| `formatter.py` | `MarkdownFormatter` | Format transcription results into markdown (simple, timestamped, detailed, srt_style) |
| `pipeline.py` | `TranscriptionPipeline` | Orchestrate validation → conversion → transcription → formatting workflow |
| `cli.py` | — | Click-based CLI with interactive prompts, progress bars, batch mode |
| `config.py` | — | Load/save `audiotr.conf`, manage directories and model settings |

### Supported Input Formats (audiotr)

`.mp3`, `.wav`, `.aac`, `.flac`, `.m4a`, `.ogg`, `.wma`, `.opus`, `.aiff`, `.alac`

### Configuration (audiotr.conf)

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
```

---

## Transtr Internal Architecture

```
main.py (orchestration — 13-step startup sequence)
  ├─▶ config_manager.py ── load/create transtr.conf, model selection, directory setup
  ├─▶ system_checks.py  ── OS detection, Python version, model verification
  └─▶ summarizer.py     ── route to Ollama API or Anthropic Messages API
```

### Startup Sequence

1. Config bootstrap — create `./conf/transtr.conf` if missing
2. OS detection — identify host (macOS, Ubuntu, RHEL, etc.)
3. Python version check — require 3.10+
4. Model selection — prompt for Ollama or Anthropic model
5. Model verification — check Ollama installation or Anthropic API key
6. Directory setup — ensure input, stage, output, instructions, and log directories exist
7. Instructions file — verify user-authored instructions file exists
8. Display config — show current settings
9. Validate input files — list supported files, warn on unsupported
10. Confirm — prompt Y/n before processing
11. Process files — read each file → summarize via LLM → write output .md
12. Summary — print success/failed counts
13. Log — write timestamped log to log directory

### Supported Input Formats

`.txt`, `.md`, `.csv`, `.rtf`, `.tsv`

### Available Models

| Provider | Model | Type |
|----------|-------|------|
| Ollama | `llama:latest` | Local LLM |
| Ollama | `mistral:latest` | Local LLM |
| Ollama | `gemma:latest` | Local LLM |
| Anthropic | `claude-sonnet-4-20250514` | Cloud LLM |
| Anthropic | `claude-opus-4-0-20250514` | Cloud LLM |
| Anthropic | `claude-haiku-4-20250514` | Cloud LLM |

### LLM Routing

- **Ollama path**: POST to `http://localhost:11434/api/generate` with `{model, system, prompt, stream: false}` (600s timeout)
- **Anthropic path**: `anthropic.Anthropic().messages.create()` with `max_tokens=4096`, requires `ANTHROPIC_API_KEY` environment variable

### Instructions File

A user-authored markdown document placed in the instructions directory that serves as the system prompt for the LLM. It defines the desired summary format, structure, and style.

### Configuration (transtr.conf)

```ini
[system]
os = macos:latest
python_version = 3.14.0

[model]
name = llama:latest

[directories]
input_dir = /path/to/input
stage_dir = /path/to/stage
output_dir = /path/to/output
instructions_dir = /path/to/instructions
log_dir = /path/to/logs

[instructions]
instructions_file = summarize_notes.md
```

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Language | Python 3.8+ (videotr), 3.10+ (transtr) | Core runtime |
| Speech-to-text | OpenAI Whisper | Audio transcription |
| Audio processing | FFmpeg | Video demuxing, audio extraction |
| LLM inference (local) | Ollama | Local summarization via llama, mistral, gemma |
| LLM inference (cloud) | Anthropic Claude | Cloud summarization via Claude Sonnet/Opus/Haiku |
| CLI framework | Click | Command-line interface (videotr) |
| HTTP client | Requests | Ollama API calls (transtr) |
| Anthropic SDK | anthropic | Claude API integration (transtr) |
| Config format | INI (configparser) | Configuration files (both) |
| Testing | Pytest | Unit tests with mocking |
| Packaging | setuptools | Installation and entry points |

### System Dependencies

- **FFmpeg** — required by videotr for audio extraction
- **Ollama** — required by transtr when using local models, running on `localhost:11434`
- **ANTHROPIC_API_KEY** — required by transtr when using Anthropic Claude models (environment variable)
- **CUDA toolkit** — optional, enables GPU acceleration for Whisper

### Platform Support

| Platform | videotr | transtr |
|----------|---------|---------|
| macOS | Yes | Yes |
| Ubuntu/Debian | Yes | Yes |
| RHEL/Rocky Linux | Yes | Yes |
| SuSe Linux | Yes | Yes |
| Windows | Yes | Yes |

---

## Quick Start

### Transcribe a video (videotr)

```bash
cd videotr
pip install -e .
# or: pip install -r requirements.txt

# Interactive mode (prompts for config on first run)
python main.py

# With CLI overrides
python main.py --model medium --device cuda --style detailed

# Subcommands
python main.py info video.mov
python main.py models
python main.py formats

# Reconfigure settings
python main.py --configure
```

### Transcribe audio (audiotr)

```bash
cd audiotr
pip install -e .
# or: pip install -r requirements.txt

# Interactive mode (prompts for config on first run)
python main.py

# With CLI overrides
python main.py --model medium --device cuda --style detailed

# Subcommands
python main.py info recording.mp3
python main.py models
python main.py formats

# Reconfigure settings
python main.py --configure
```

### Summarize transcripts (transtr)

```bash
cd transtr
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows
pip install -r requirements.txt

# For Anthropic Claude models, set API key:
export ANTHROPIC_API_KEY="sk-ant-..."

# Interactive mode (prompts for config on first run)
python main.py

# Reconfigure settings
python main.py --configure
```

Transtr runs an interactive startup sequence, validates the environment, and then batch-processes all supported files in the configured input directory.

---

## Module Documentation

- **[videotr/README.md](videotr/README.md)** — Installation, CLI commands, API reference, Whisper model details, markdown output styles, troubleshooting
- **[audiotr/README.md](audiotr/README.md)** — Installation, CLI commands, API reference, supported audio formats, smart conversion, troubleshooting
- **[transtr/README.md](transtr/README.md)** — Configuration file format, startup sequence, architecture diagrams, data flow, error handling
