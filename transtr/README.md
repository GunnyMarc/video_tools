# Transtr

**Video Transcription Summarizer** — a config-driven CLI application that summarizes video transcription files using LLMs via [Ollama](https://ollama.com) or [Anthropic Claude](https://www.anthropic.com). Transtr reads input files from a configured directory, applies summarization instructions through a selected model, and writes markdown summaries to an output directory.

## Features

- Config-file driven (`./conf/transtr.conf`) — no repeated prompts on subsequent runs
- Automatic OS detection
- Model verification — checks that the selected model is installed before processing
- User-configurable instructions file and directory
- Supports input formats: `.txt`, `.md`, `.csv`, `.rtf`, `.tsv`
- Verbose per-file processing output
- Datetime-stamped log files written to `log_dir`
- Batch processing with per-file error handling
- `--configure` switch for interactive reconfiguration of all settings
- Dual model provider support — local Ollama models and cloud-based Anthropic Claude models
- User-selectable log directory (`log_dir`) separate from staging

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running locally (for Ollama models)
- At least one Ollama model pulled (see [Model Installation](#model-installation))
- `ANTHROPIC_API_KEY` environment variable set (for Anthropic Claude models)

### Supported Operating Systems

| OS | Identifier |
|----|------------|
| macOS | `macos:latest` |
| Ubuntu | `Ubuntu:latest` |
| RHEL | `RHEL:latest` |
| SuSe Linux | `SuSe Linux:latest` |
| Rocky Linux | `RockOS:latest` |
| Windows Server | `Windows Server:latest` |

## Installation

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate    # macOS / Linux
# venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

### Command-Line Options

| Flag | Description |
|------|-------------|
| `--configure`, `-conf` | Enter interactive reconfiguration mode to update all settings in `conf/transtr.conf`, then exit |

```bash
# Reconfigure all settings interactively
python main.py --configure
```

### Startup Sequence

1. Check for `./conf/transtr.conf` — create `./conf/` directory and file if missing
2. Detect host OS and store in config
3. Verify Python 3.10+
4. If `--configure` flag is set, enter interactive reconfiguration mode and exit
5. If no model in config, prompt user to select from available Ollama and Anthropic models
6. Verify the selected model is installed via `ollama list` (Ollama models) or validate `ANTHROPIC_API_KEY` (Anthropic models) — exit with instructions if missing
7. Check config for `input_dir`, `stage_dir`, `output_dir`, `instructions_dir`, `log_dir` — prompt user for any missing paths, create directories as needed
8. Check config for `instructions_file` — prompt user for filename, verify it exists in `instructions_dir` with read permissions. Exit if not found.
9. Display current configuration (model, OS, all directories, instructions file)
10. Validate files in `input_dir` — warn and skip unsupported formats
11. Show file count, prompt `(Y/n)` to proceed
12. Process each file through the selected model, write `.md` output to `output_dir`
13. Print summary to console, write timestamped log to `log_dir`
14. Exit

### Example Session

```
[Transtr] Starting up ...

  Loaded config: /path/to/transtr/conf/transtr.conf
  Host OS: macos:latest
  Python version: 3.14.0 [OK]
  Model 'llama:latest' is installed [OK]

--- Current Configuration ---
  Model            : llama:latest
  OS               : macos:latest
  Python           : 3.14.0
  input_dir        : /path/to/input
  stage_dir        : /path/to/stage
  output_dir       : /path/to/output
  instructions_dir : /path/to/instructions
  log_dir          : /path/to/logs
  instructions_file: summarize_notes.md
-----------------------------

=== Transtr - Video Transcription Summarizer ===
  Files available to process: 3

Proceed? (Y/n): Y

[1/3] Processing: meeting_notes.txt
  Reading file ...
  Sending to model 'llama:latest' ...
  Output saved: /path/to/output/meeting_notes.md

[2/3] Processing: demo_transcript.md
  Reading file ...
  Sending to model 'llama:latest' ...
  Output saved: /path/to/output/demo_transcript.md

[3/3] Processing: quarterly_review.csv
  Reading file ...
  Sending to model 'llama:latest' ...
  Output saved: /path/to/output/quarterly_review.md

=== Summary of processed files ===
  Total: 3  |  Success: 3  |  Failed: 0
  [OK] meeting_notes.txt
  [OK] demo_transcript.md
  [OK] quarterly_review.csv

  Log written: /path/to/logs/transtr_log_20260131_143022.txt

Done. Exiting.
```

### Configuration File

The config file `./conf/transtr.conf` uses INI format and is created automatically on first run:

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

### Instructions File

The instructions file is a user-authored markdown document stored in `instructions_dir`. It is sent as the system prompt to the LLM and controls how summaries are generated. On first run, Transtr prompts for the filename and verifies it exists with read permissions.

Example:

```markdown
Summarize the following content as structured notes.

## Summary
A 2-3 sentence overview.

## Key Points
- Bulleted list of main topics.

## Action Items
- [ ] Tasks mentioned, with owners if stated.
```

### Supported Input Formats

| Extension | Description |
|-----------|-------------|
| `.txt` | Plain text |
| `.md` | Markdown |
| `.csv` | Comma-separated values |
| `.rtf` | Rich text format |
| `.tsv` | Tab-separated values |

Files with unsupported extensions in `input_dir` are skipped with a warning.

### Supported Models

| Provider | Model | Type |
|----------|-------|------|
| Ollama | `llama:latest` | Local |
| Ollama | `mistral:latest` | Local |
| Ollama | `gemma:latest` | Local |
| Anthropic | `claude-sonnet-4-20250514` | Cloud |
| Anthropic | `claude-opus-4-0-20250514` | Cloud |
| Anthropic | `claude-haiku-4-20250514` | Cloud |

Anthropic models require the `ANTHROPIC_API_KEY` environment variable. If not set, Transtr will prompt for it at startup and provide instructions for setting it permanently:

```bash
export ANTHROPIC_API_KEY="your-key-here"
```

## Model Installation

If the selected model is not installed, Transtr will exit and print these instructions:

```
1. Install Ollama (if not already installed):
     Visit: https://ollama.com/download

2. Start the Ollama service:
     macOS / Linux : ollama serve
     Windows       : Ollama runs automatically after installation

3. Pull the desired model:
     ollama pull llama:latest
     ollama pull mistral:latest
     ollama pull gemma:latest

4. Verify the model is available:
     ollama list

5. Re-run Transtr:
     python main.py
```

## Project Structure

```
transtr/
├── main.py              # Entry point - startup checks, orchestration, processing
├── config_manager.py    # Config file read/write, directory setup, model prompts
├── system_checks.py     # OS detection, Python version, model verification
├── summarizer.py        # Ollama API client - sends content for summarization
├── requirements.txt     # Python dependencies
├── conf/
│   └── transtr.conf     # Application configuration (created at runtime)
└── README.md            # This file
```

### File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | Application entry point. Bootstraps config, runs system checks, validates input files, processes each file through Ollama, writes output, and generates a summary log. |
| `config_manager.py` | Manages `./conf/transtr.conf`. Handles creation of the conf directory and file, reading/writing config values, model selection prompts, directory path prompts, and instructions file verification. |
| `system_checks.py` | Detects the host OS and maps it to the allowed OS list. Validates Python version. Checks whether the selected Ollama model is installed. |
| `summarizer.py` | Contains the `summarize()` function. Routes to Ollama REST API (`/api/generate`) or Anthropic Messages API depending on the selected model. Returns the generated summary. |
| `requirements.txt` | Lists Python dependencies (`requests`, `anthropic`). |

## Architecture

```
+----------------------------------------------------------------------+
|                             main.py                                   |
|                                                                       |
|  1. Bootstrap    2. System      3. Directory    4. Instructions       |
|     Config          Checks         Setup           File Check         |
|                                                                       |
|  +-----------+  +-----------+  +------------+  +------------------+   |
|  | ensure    |  | detect_os |  | ensure_dir |  | ensure           |   |
|  | conf dir  |  | check_py  |  | input_dir  |  | instructions     |   |
|  | & file    |  | check_mod |  | stage_dir  |  | _file in         |   |
|  |           |  |           |  | output_dir |  | instructions_dir |   |
|  |           |  |           |  | instr_dir  |  |                  |   |
|  +-----+-----+  +-----+-----+  +-----+------+  +--------+---------+  |
|        |              |              |                    |            |
|        v              v              v                    v            |
|  +-----------+  +-----------+  +------------+  +------------------+   |
|  | config_   |  | system_   |  | config_    |  | config_          |   |
|  | manager   |  | checks    |  | manager    |  | manager          |   |
|  +-----------+  +-----------+  +------------+  +------------------+   |
|                                                                       |
|  5. Validate Input  ──>  6. Process Files  ──>  7. Summary & Log      |
|                                                                       |
|  +------------+          +-------------+        +----------------+    |
|  | check exts |          | read file   |        | print summary  |    |
|  | warn/skip  |          | summarize() |        | write log to   |    |
|  | unsupported|          | write .md   |        | stage_dir      |    |
|  +------------+          +------+------+        +----------------+    |
|                                 |                                     |
+--------------------------------------------------------------------+--+
                                  |
                                  v
                          +-------------------+
                          |  Ollama Server    |
                          |  localhost:11434  |
                          |  POST /api/       |
                          |    generate       |
                          +-------------------+
                                  |
                    summarize() routes to
                                  |
                          +-------------------+
                          |  Anthropic API    |
                          |  Messages API     |
                          |  (cloud, requires |
                          |  ANTHROPIC_API_KEY)|
                          +-------------------+
```

### Data Flow

```
                    +------------------+
                    | transtr.conf     |
                    | (model, dirs, OS,|
                    |  instructions)   |
                    +--------+---------+
                             |
                             v
+-----------+    +-----------+-----------+    +-------------------+
| input_dir |    |       main.py         |    | instructions_dir/ |
| .txt .md  +--->+                       +<---+ instructions_file |
| .csv .rtf |    |  for each input file: |    | (user-specified)  |
| .tsv      |    |    read content       |    +-------------------+
+-----------+    |    call summarize()   |
                 |    write .md output   |
                 +-----------+-----------+
                             |
                     +-------+-------+
                     |               |
                     v               v
              +------------+  +------------+
              | output_dir |  | log_dir    |
              | *.md files |  | log file   |
              +------------+  +------------+
```

### Processing Pipeline

```
Config       Python       Model        Directory     Instructions   Validate      Process       Summary
Bootstrap -> Version   -> Installed -> Setup      -> File Check -> Input      -> Files      -> & Log
   |            |           |            |              |            |             |             |
   v            v           v            v              v            v             v             v
create       check       ollama       prompt for    prompt for   check exts   read file     print to
conf dir     3.10+       list or      missing       filename     warn on      send to       console
& file       exit if     API key      dirs incl.    verify in    unsupported  Ollama or     write log
             too old     check        log_dir       instr_dir    skip them    Anthropic     to log_dir
                                                                              write .md
```

## Error Handling

- Python < 3.10: application exits with version error
- Ollama not installed: application exits with install instructions (Ollama models only)
- Model not installed: application exits with step-by-step install instructions (Ollama models only)
- Missing `ANTHROPIC_API_KEY`: prompts user and provides instructions for setting it (Anthropic models only)
- Instructions file not found: prompts user with "Provide the processing instructions file and restart application", then exits
- Unsupported input files: warning printed, files skipped
- Per-file processing errors: logged and skipped, processing continues
- All errors reported in console output and the summary log file

## Recently Added

### Anthropic Claude Model Support
- Added three Anthropic Claude models as cloud-based alternatives to local Ollama models: `claude-sonnet-4-20250514`, `claude-opus-4-0-20250514`, `claude-haiku-4-20250514`
- Anthropic models use the official `anthropic` Python SDK via the Messages API
- API key is read from the `ANTHROPIC_API_KEY` environment variable; Transtr prompts if not set
- Local model installation checks are skipped for cloud models

### `--configure` Switch
- Added `--configure` (`-conf`) command-line flag for interactive reconfiguration
- Walks through every config setting (model, directories, instructions file), showing current values and allowing updates
- Saves updated config and exits without processing files

### User-Selectable Log Directory
- Added `log_dir` as a new configurable directory, separate from `stage_dir`
- Timestamped processing logs are now written to `log_dir` instead of `stage_dir`
- Prompted on first run alongside other directories
