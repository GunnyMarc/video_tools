# Verba Web

**Web interface for Verba** — a FastAPI + htmx application that wraps all three Verba CLI tools (videotr, audiotr, transtr) with a browser-based UI and real-time progress streaming via Server-Sent Events.

## Quick Start

```bash
cd verba/

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

# Install all dependencies
pip install -r web/requirements.txt
pip install -r videotr/requirements.txt
pip install -r audiotr/requirements.txt
pip install -r transtr/requirements.txt

# Start the server
python -m web.run
```

Open **https://localhost:30319** in your browser.

## Server Configuration

The server launches via `web/run.py` with the following defaults:

| Option | Default | Description |
|--------|---------|-------------|
| Host | `0.0.0.0` | Binds to all network interfaces |
| Port | `30319` | HTTPS port |
| Reload | `True` | Auto-restart on code changes |
| Workers | `3` | ThreadPoolExecutor threads for background jobs |

### Startup Sequence

1. Create working directories (`web/uploads/`, `web/output/`)
2. Initialize `WebSettings` with defaults
3. Initialize `JobManager` (in-memory job store)
4. Start `ThreadPoolExecutor` (3 workers)
5. Configure `Jinja2Templates` and mount static files
6. Register all route modules

## Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Verba Web (FastAPI)                               │
│                                                                             │
│  Browser (htmx)          FastAPI App              Background Workers        │
│  ──────────────          ──────────               ──────────────────        │
│                                                                             │
│  ┌──────────┐   HTTPS    ┌────────────┐  submit   ┌───────────────┐        │
│  │  htmx    │◄─────────►│   Routes   │──────────►│ ThreadPool    │        │
│  │  + SSE   │   HTML     │            │           │ Executor (3)  │        │
│  │  client  │  partials  │  dashboard │           │               │        │
│  └──────────┘            │  videotr   │  ┌───────►│ VideotrAdapter│        │
│       ▲                  │  audiotr   │  │       │ AudiotrAdapter│        │
│       │                  │  transtr   │  │       │ TranstrAdapter│        │
│       │  SSE stream      │  settings  │  │       └───────┬───────┘        │
│       │  (progress)      └─────┬──────┘  │               │                │
│       │                        │         │               ▼                │
│       │                  ┌─────┴──────┐  │  ┌─────────────────────┐       │
│       └──────────────────┤ JobManager │◄─┘  │  Sibling Packages   │       │
│                          │ (in-memory)│      │  ┌───────────────┐ │       │
│                          │            │      │  │videotr.pipeline│ │       │
│                          │ Job Store  │      │  │audiotr.pipeline│ │       │
│                          │ Status     │      │  │transtr.summary │ │       │
│                          │ Progress   │      │  └───────────────┘ │       │
│                          └────────────┘      └─────────────────────┘       │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Request Flow

```
  User Action              htmx Request             Server                    Background Thread
  ───────────              ────────────             ──────                    ─────────────────

  Upload file    ──────►   POST /videotr/upload     Validate file
                                                    Save to uploads/
                                                    Create Job (PENDING)
                                                    Submit to executor  ──────►  adapter.run()
                 ◄──────   Return progress.html                                 status=RUNNING
                                                                                call pipeline
  SSE connect    ──────►   GET /jobs/{id}/stream                                update progress
                 ◄──────   event: progress (HTML)   Poll job state              ...
                 ◄──────   event: progress (HTML)   every 0.5s                  ...
                 ◄──────   event: complete                                      status=COMPLETED

  Auto-fetch     ──────►   GET /jobs/{id}/result
                 ◄──────   Return result.html       Render result partial

  Download       ──────►   GET /jobs/{id}/download
                 ◄──────   FileResponse (.md)       Serve output file
```

### Job State Machine

```
  ┌─────────┐     submit      ┌─────────┐
  │ PENDING │────────────────►│ RUNNING │
  └─────────┘                 └────┬────┘
                                   │
                          ┌────────┴────────┐
                          │                 │
                          ▼                 ▼
                   ┌───────────┐     ┌────────┐
                   │ COMPLETED │     │ FAILED │
                   └───────────┘     └────────┘
```

- **PENDING** — Job created, queued in ThreadPoolExecutor
- **RUNNING** — Adapter executing in background thread, progress updates streamed via SSE
- **COMPLETED** — Result stored in job.result, download available (transcription jobs)
- **FAILED** — Error stored in job.error, displayed to user

Thread safety: `Job` uses `threading.Lock` for progress updates and `threading.Event` for efficient SSE polling.

### SSE Progress Streaming

```
  progress.html (htmx)                        Stream Endpoint
  ────────────────────                        ───────────────

  hx-ext="sse"
  sse-connect="/videotr/jobs/{id}/stream"     EventSourceResponse
                                              │
  sse-swap="progress"  ◄─────────────────────  event: progress
  (replaces progress bar HTML)                 data: <progress-bar HTML>
                                              │
  sse-swap="progress"  ◄─────────────────────  event: progress
                                              │
  hx-trigger="sse:complete"  ◄────────────────  event: complete
  hx-get="/videotr/jobs/{id}/result"           (triggers result fetch)
```

## Routes

### Dashboard

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Landing page with tool cards and recent jobs |

### Video Transcription

| Method | Path | Description |
|--------|------|-------------|
| GET | `/videotr` | Upload form with model, style, and language options |
| POST | `/videotr/upload` | Process upload, start transcription job |
| GET | `/videotr/jobs/{id}/stream` | SSE progress stream |
| GET | `/videotr/jobs/{id}/result` | Transcription result partial |
| GET | `/videotr/jobs/{id}/download` | Download markdown output |

### Audio Transcription

| Method | Path | Description |
|--------|------|-------------|
| GET | `/audiotr` | Upload form with model, style, and language options |
| POST | `/audiotr/upload` | Process upload, start transcription job |
| GET | `/audiotr/jobs/{id}/stream` | SSE progress stream |
| GET | `/audiotr/jobs/{id}/result` | Transcription result partial |
| GET | `/audiotr/jobs/{id}/download` | Download markdown output |

### Transcript Summarization

| Method | Path | Description |
|--------|------|-------------|
| GET | `/transtr` | Form with file upload, text paste, model select, instructions |
| POST | `/transtr/process` | Process transcript, start summarization job |
| GET | `/transtr/jobs/{id}/stream` | SSE progress stream |
| GET | `/transtr/jobs/{id}/result` | Summarization result partial |

### Settings

| Method | Path | Description |
|--------|------|-------------|
| GET | `/settings` | View current settings |
| POST | `/settings` | Update settings |

## Settings

Settings are stored in memory for the session and configurable via the `/settings` page.

### Transcription Defaults

| Setting | Default | Options |
|---------|---------|---------|
| Whisper Model | `base` | tiny, base, small, medium, large, large-v2, large-v3 |
| Device | `auto` | auto, cpu, cuda |
| Language | `auto` | auto, or 2-char code (en, es, fr, etc.) |
| Markdown Style | `timestamped` | simple, timestamped, detailed, srt_style |
| Include Metadata | `true` | Checkbox toggle |

### Summarization

| Setting | Default | Description |
|---------|---------|-------------|
| Ollama Base URL | `http://localhost:11434` | Local Ollama server endpoint |

### API Keys

| Key | Required For |
|-----|-------------|
| OPENAI_API_KEY | GPT-4o, GPT-4o-mini models |
| GOOGLE_API_KEY | Gemini 1.5 Flash, Gemini 1.5 Pro models |

API keys are set as environment variables for the session. Leave blank to keep current value.

## Supported Formats

### Video (videotr)

`.avi`, `.mkv`, `.mov`, `.mp4`, `.mpeg`, `.mpg`, `.webm`

### Audio (audiotr)

`.aac`, `.aiff`, `.alac`, `.flac`, `.m4a`, `.mp3`, `.ogg`, `.opus`, `.wav`, `.wma`

### Transcript (transtr)

`.csv`, `.md`, `.rtf`, `.tsv`, `.txt`

## Summarization Models

### Local (Ollama)

| Model ID | Display Name |
|----------|-------------|
| `llama:latest` | llama:latest |
| `mistral:7b` | Mistral 7B |
| `mixtral:8x7b` | Mixtral 8x7B |
| `mixtral:8x22b` | Mixtral 8x22B |
| `qwen2.5:latest` | Qwen 2.5 |
| `gemma2:latest` | Gemma 2 |
| `gemma3:latest` | Gemma 3 |

### Cloud (Commercial)

| Model ID | Display Name | Required Key |
|----------|-------------|-------------|
| `gpt-4o` | OpenAI GPT-4o | `OPENAI_API_KEY` |
| `gpt-4o-mini` | OpenAI GPT-4o-mini | `OPENAI_API_KEY` |
| `gemini-1.5-flash` | Google Gemini 1.5 Flash | `GOOGLE_API_KEY` |
| `gemini-1.5-pro` | Google Gemini 1.5 Pro | `GOOGLE_API_KEY` |

## Adapter Pattern

Each tool is wrapped by an adapter that bridges the web layer to the existing CLI pipelines without modifying them.

```
BaseAdapter
├── suppress_stdout()           Context manager — captures pipeline print() output
└── make_progress_callback()    Creates callback that updates Job progress

VideotrAdapter(BaseAdapter)
└── run(job, upload_path, output_dir, settings) → result dict

AudiotrAdapter(BaseAdapter)
└── run(job, upload_path, output_dir, settings) → result dict

TranstrAdapter(BaseAdapter)
└── run(job, transcript_text, instructions, settings) → result dict
```

- `suppress_stdout()` redirects `sys.stdout` to `StringIO` during pipeline execution (runs in dedicated thread, so thread-safe)
- Adapters import directly from sibling packages via `sys.path` manipulation in `config.py`

## Project Structure

```
web/
├── __init__.py                    # Package marker
├── app.py                        # FastAPI app factory, lifespan, router assembly
├── run.py                        # Entry point: uvicorn.run()
├── config.py                     # sys.path setup, constants, WebSettings class
├── jobs.py                       # JobManager, Job dataclass, JobStatus enum
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── adapters/
│   ├── __init__.py
│   ├── base.py                   # BaseAdapter: stdout suppression, progress callback
│   ├── videotr_adapter.py        # Wraps videotr TranscriptionPipeline
│   ├── audiotr_adapter.py        # Wraps audiotr TranscriptionPipeline
│   └── transtr_adapter.py        # Wraps transtr summarize()
├── routes/
│   ├── __init__.py
│   ├── dashboard.py              # GET /
│   ├── videotr_routes.py         # /videotr/* routes
│   ├── audiotr_routes.py         # /audiotr/* routes
│   ├── transtr_routes.py         # /transtr/* routes
│   └── settings_routes.py        # /settings routes
├── templates/
│   ├── base.html                 # Layout: nav, htmx + SSE CDN, CSS
│   ├── dashboard.html            # Tool cards, recent jobs
│   ├── videotr.html              # Video upload form
│   ├── audiotr.html              # Audio upload form
│   ├── transtr.html              # Transcript paste/upload + model select
│   ├── settings.html             # Settings form
│   └── partials/
│       ├── progress.html         # SSE-connected progress bar
│       ├── result.html           # Transcription/summarization result
│       └── error.html            # Error message
└── static/
    └── style.css                 # Responsive CSS with CSS variables
```

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | >= 0.115.0 | ASGI web framework |
| uvicorn[standard] | >= 0.32.0 | ASGI server with reload support |
| jinja2 | >= 3.1.0 | Server-side template rendering |
| python-multipart | >= 0.0.12 | Form and file upload parsing |
| sse-starlette | >= 2.1.0 | Server-Sent Events for progress streaming |

## Technology

- **Backend**: FastAPI with Jinja2 server-side rendering
- **Frontend**: htmx 2.0.4 + htmx SSE extension 2.2.2 (no JavaScript build step)
- **Progress**: Server-Sent Events via `sse-starlette`
- **Concurrency**: `ThreadPoolExecutor` for CPU-bound Whisper transcription
- **Styling**: Vanilla CSS with CSS custom properties, responsive grid, system fonts

## License

MIT License
