# Video Tools

A Python toolkit for video transcription and summarization, built around a two-tier processing pipeline. Tier 1 converts video files to markdown transcripts using OpenAI Whisper. Tier 2 summarizes those transcripts using local Ollama LLMs.

---

## Repository Structure

```
video_tools/
├── videotr/          # Video-to-transcript module (Tier 1)
├── transtr/          # Transcript summarization module (Tier 2)
└── mockups/          # UI/UX prototypes (web + iOS)
```

| Directory | Purpose | Details |
|-----------|---------|---------|
| [`videotr/`](videotr/README.md) | Extract audio from video files and transcribe to markdown using OpenAI Whisper and FFmpeg | CLI with 5 commands, batch mode, GPU support, 4 output styles |
| [`transtr/`](transtr/README.md) | Summarize transcription files using local Ollama LLM models | Config-driven, multi-format input, timestamped logging |
| `mockups/` | Design exploration for web and iOS interfaces | HTML mockup + Swift/SwiftUI Xcode project ("Jiminy") |

---

## Architecture

### System Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                         VIDEO_TOOLS                              │
│                                                                  │
│   ┌─────────────────────┐         ┌─────────────────────┐        │
│   │   videotr (Tier 1)  │         │   transtr (Tier 2)  │        │
│   │                     │         │                     │        │
│   │  Video → Audio      │  .md    │  Transcript → LLM   │        │
│   │  Audio → Text       │ ─────▶  │  LLM → Summary      │        │
│   │  Text  → Markdown   │ files   │  Summary → Markdown  │       │
│   └────────┬────────────┘         └────────┬────────────┘        │
│            │                               │                     │
│   ┌────────▼────────────┐         ┌────────▼────────────┐        │
│   │  External Services  │         │  External Services  │        │
│   │  • OpenAI Whisper   │         │  • Ollama Server    │        │
│   │  • FFmpeg           │         │    (localhost:11434) │       │
│   └─────────────────────┘         └─────────────────────┘        │
└──────────────────────────────────────────────────────────────────┘
```

### End-to-End Data Flow

```
                    TIER 1 (videotr)                        TIER 2 (transtr)
                    ────────────────                        ────────────────

  Video File        AudioExtractor        Transcriber       MarkdownFormatter
  (.mov/.mp4/       (FFmpeg)              (Whisper)         (4 styles)
   .mkv/etc.)                                                     │
      │                  │                     │                  │
      ▼                  ▼                     ▼                  ▼
  ┌────────┐       ┌──────────┐         ┌───────────┐      ┌───────────┐
  │ Input  │──────▶│ Temp WAV │────────▶│ Segments  │─────▶│ .md File  │
  │ Video  │       │ Audio    │         │ + Timing  │      │ Transcript│
  └────────┘       └──────────┘         └───────────┘      └─────┬─────┘
                                                                 │
                                                                 ▼
                                                     ┌─────────────────────┐
                                                     │  transtr            │
                                                     │  ┌───────────────┐  │
                                                     │  │ Instructions  │  │
                                                     │  │ + Transcript  │  │
                                                     │  └───────┬───────┘  │
                                                     │          ▼          │
                                                     │  ┌───────────────┐  │
                                                     │  │ Ollama LLM    │  │
                                                     │  │ (API call)    │  │
                                                     │  └───────┬───────┘  │
                                                     │          ▼          │
                                                     │  ┌───────────────┐  │
                                                     │  │ Summary .md   │  │
                                                     │  └───────────────┘  │
                                                     └─────────────────────┘
```

---

## videotr — Internal Architecture

```
main.py
  └─▶ cli.py (Click CLI)
        ├── transcribe   ── single video transcription
        ├── batch        ── multiple video transcription
        ├── info         ── display video metadata
        ├── models       ── list Whisper models
        └── formats      ── list supported formats
              │
              ▼
        pipeline.py (TranscriptionPipeline)
              ├─▶ extractor.py   ── FFmpeg audio extraction
              ├─▶ transcriber.py ── Whisper speech-to-text
              └─▶ formatter.py   ── Markdown output (4 styles)
```

**Supported input**: `.mov`, `.mpeg`, `.mkv`, `.mp4`, `.avi`, `.webm`

**Whisper models**: `tiny`, `base`, `small`, `medium`, `large`, `large-v2`, `large-v3`

See [`videotr/README.md`](videotr/README.md) for full CLI reference, API usage, and installation.

---

## transtr — Internal Architecture

```
main.py (orchestration)
  ├─▶ config_manager.py ── load/create transtr.conf (INI)
  ├─▶ system_checks.py  ── OS detection, Python version, Ollama model verification
  └─▶ summarizer.py     ── POST to Ollama /api/generate
```

**Startup sequence**: Config bootstrap → OS detection → Python check → Model verification → Directory setup → Instructions validation → Batch processing → Log generation

**Supported input**: `.txt`, `.md`, `.csv`, `.rtf`, `.tsv`

**Ollama models**: `llama:latest`, `mistral:latest`, `gemma:latest`

See [`transtr/README.md`](transtr/README.md) for configuration reference, startup sequence, and error handling.

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Language | Python 3.8+ (videotr), 3.10+ (transtr) | Core runtime |
| Speech-to-text | OpenAI Whisper | Audio transcription |
| Audio processing | FFmpeg | Video demuxing, audio extraction |
| LLM inference | Ollama | Local summarization |
| CLI framework | Click | Command-line interface (videotr) |
| HTTP client | Requests | Ollama API calls (transtr) |
| Testing | Pytest | Unit tests with mocking |
| Packaging | setuptools | Installation and entry points |

### System Dependencies

- **FFmpeg** — required by videotr for audio extraction
- **Ollama** — required by transtr, running on `localhost:11434`
- **CUDA toolkit** — optional, enables GPU acceleration for Whisper

---

## Quick Start

### Transcribe a video (videotr)

```bash
cd videotr
pip install -e .
video-transcribe transcribe input.mov --output-dir ./output
```

### Summarize transcripts (transtr)

```bash
cd transtr
pip install -r requirements.txt
python main.py
```

transtr runs an interactive startup sequence and then batch-processes all files in the configured input directory.

---

## Module Documentation

- **[videotr/README.md](videotr/README.md)** — Installation, CLI commands, API reference, Whisper model details, markdown output styles, troubleshooting
- **[transtr/README.md](transtr/README.md)** — Configuration file format, startup sequence, architecture diagrams, data flow, error handling
