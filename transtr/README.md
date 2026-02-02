# Transtr

**Video Transcription Summarizer** — a config-driven CLI application that summarizes video transcription files using LLMs via [Ollama](https://ollama.com) (local) or [Anthropic Claude](https://www.anthropic.com) (cloud). Transtr reads input files from a configured directory, applies summarization instructions through a selected model, and writes markdown summaries to an output directory.

## Features

- **Dual LLM Backend**: Local Ollama models and cloud-based Anthropic Claude models
- **Config-File Driven**: Persistent `./conf/transtr.conf` — no repeated prompts on subsequent runs
- **Automatic OS Detection**: Identifies macOS, Ubuntu, RHEL, SuSe Linux, Rocky Linux, and Windows Server
- **Model Verification**: Checks that Ollama models are installed or that the Anthropic API key is set before processing
- **User-Configurable Instructions**: Markdown instructions file serves as the LLM system prompt
- **Multi-Format Input**: Supports `.txt`, `.md`, `.csv`, `.rtf`, `.tsv`
- **Batch Processing**: Processes all supported files in the input directory with per-file error handling
- **Timestamped Logging**: Datetime-stamped log files written to a configurable `log_dir`
- **Interactive Reconfiguration**: `--configure` flag to update all settings interactively

## Prerequisites

- **Python 3.10+**
- **Ollama** installed and running locally (for Ollama models only)
  - At least one Ollama model pulled (see [Model Installation](#model-installation))
- **ANTHROPIC_API_KEY** environment variable set (for Anthropic Claude models only)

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
cd transtr

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate    # macOS / Linux
# venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Anthropic Setup

For cloud-based Claude models, set the API key in your environment:

```bash
# Set for current session
export ANTHROPIC_API_KEY="your-key-here"

# Set permanently (add to ~/.bashrc, ~/.zshrc, or equivalent)
echo 'export ANTHROPIC_API_KEY="your-key-here"' >> ~/.zshrc
```

If the key is not set when running with an Anthropic model, Transtr will prompt for it and set it for the current session.

## Usage

```bash
# Standard operation (interactive startup, then batch processing)
python main.py

# Reconfigure all settings interactively
python main.py --configure
```

### CLI Flags and Switches

| Flag | Short | Description |
|------|-------|-------------|
| `--configure` | `-conf` | Enter interactive reconfiguration mode. Walks through every setting (model, directories, instructions file), allows changes, saves, and exits without processing. |
| `--help` | `-h` | Show help message and exit. |

### Startup Sequence

1. **Config bootstrap** — check for `./conf/transtr.conf`, create `./conf/` directory and file if missing
2. **`--configure` check** — if flag is set, enter interactive reconfiguration mode and exit
3. **OS detection** — identify host OS and store in config
4. **Python version check** — verify 3.10+, exit if too old
5. **Model selection** — if no model in config, prompt user to select from available Ollama and Anthropic models
6. **Model verification** — check Ollama installation via `ollama list` (local models) or validate `ANTHROPIC_API_KEY` (cloud models); exit with instructions if missing
7. **Directory setup** — check config for `input_dir`, `stage_dir`, `output_dir`, `instructions_dir`, `log_dir`; prompt for any missing paths, create directories as needed
8. **Instructions file check** — verify the instructions file exists in `instructions_dir` with read permissions; exit if not found
9. **Display config** — print model, OS, Python version, all directories, and instructions file
10. **Validate input files** — list supported files, warn and skip unsupported formats
11. **Confirm** — show file count, prompt `(Y/n)` to proceed
12. **Process files** — for each input file: read content, send to LLM with instructions, write `.md` output
13. **Summary and log** — print results to console, write timestamped log to `log_dir`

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

## Supported Models

| Provider | Model | Type |
|----------|-------|------|
| Ollama | `llama:latest` | Local |
| Ollama | `mistral:latest` | Local |
| Ollama | `gemma:latest` | Local |
| Anthropic | `claude-sonnet-4-20250514` | Cloud |
| Anthropic | `claude-opus-4-0-20250514` | Cloud |
| Anthropic | `claude-haiku-4-20250514` | Cloud |

### Model Descriptions

#### Ollama Models (Local)

**llama:latest** is Meta's LLaMA model served locally through Ollama. It provides strong general-purpose language understanding and generation with no data leaving your machine. As a local model it requires sufficient RAM and CPU (or GPU) resources on the host, but avoids any API costs or network latency. It is a solid default choice for summarization tasks where privacy and offline capability are priorities.

**mistral:latest** is Mistral AI's open-weight model, known for punching above its weight class in reasoning and instruction-following benchmarks relative to its parameter count. It tends to produce concise, well-structured output and handles technical content effectively. Like llama, it runs entirely on the local machine through Ollama with no external API calls.

**gemma:latest** is Google's lightweight open model designed for efficient local inference. It excels at shorter-form generation tasks and produces clean, readable summaries. Its smaller resource footprint compared to llama and mistral makes it a good option for machines with limited RAM or when processing large batches where speed matters more than maximum depth.

#### Anthropic Models (Cloud)

**claude-sonnet-4-20250514** is Anthropic's balanced cloud model, offering strong reasoning and writing quality at moderate cost and latency. It handles long transcripts well, follows complex instructions reliably, and produces well-organized summaries. Sonnet is the recommended starting point for cloud-based summarization when cost and quality both matter.

**claude-opus-4-0-20250514** is Anthropic's most capable model, delivering the highest quality output across reasoning, nuance, and instruction adherence. It excels at complex summarization tasks that require understanding subtle context, technical terminology, or multi-layered content. It is slower and more expensive per token than Sonnet, making it best suited for high-value content where output quality is the top priority.

**claude-haiku-4-20250514** is Anthropic's fastest and most cost-effective cloud model. It provides good summarization quality at significantly lower latency and cost compared to Sonnet and Opus. It is well-suited for high-volume batch processing or situations where turnaround speed matters more than capturing every nuance in the source material.

### LLM Routing

Transtr automatically routes requests based on the selected model:

- **Ollama path**: POST to `http://localhost:11434/api/generate` with `{model, system, prompt, stream: false}` and a 600-second timeout. The instructions file content is sent as the `system` field and the input file content as the `prompt`.
- **Anthropic path**: Uses the `anthropic` Python SDK to call `messages.create()` with `max_tokens=4096`. The instructions file content is sent as the `system` parameter and the input file content as a `user` message. Requires `ANTHROPIC_API_KEY` in the environment.

## Configuration File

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

| Section | Key | Description |
|---------|-----|-------------|
| `[system]` | `os` | Auto-detected host OS identifier |
| `[system]` | `python_version` | Auto-detected Python version |
| `[model]` | `name` | Selected LLM model name |
| `[directories]` | `input_dir` | Source files to process |
| `[directories]` | `stage_dir` | Temporary/staging files |
| `[directories]` | `output_dir` | Generated summary output |
| `[directories]` | `instructions_dir` | Location of the instructions file |
| `[directories]` | `log_dir` | Timestamped processing logs |
| `[instructions]` | `instructions_file` | Filename of the instructions document |

To reconfigure at any time:

```bash
python main.py --configure
```

The `--configure` flag walks through every setting, showing the current value and allowing changes. Press Enter to keep a value, or type a new one. Updated config is saved and the application exits without processing.

## Instructions File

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

The instructions file gives you full control over the output format. You can request bullet points, tables, specific sections, tone adjustments, or any other formatting the LLM supports.

## Supported Input Formats

| Extension | Description |
|-----------|-------------|
| `.txt` | Plain text |
| `.md` | Markdown |
| `.csv` | Comma-separated values |
| `.rtf` | Rich text format |
| `.tsv` | Tab-separated values |

Files with unsupported extensions in `input_dir` are skipped with a warning. All output files are written as `.md` regardless of input format.

## Model Installation

### Ollama Models

If the selected Ollama model is not installed, Transtr will exit and print these instructions:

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

### Anthropic Models

Anthropic models are cloud-based and require no local installation. Set the API key:

```bash
export ANTHROPIC_API_KEY="your-key-here"
```

If the key is not set, Transtr will prompt for it at startup and provide instructions for permanent configuration.

## Project Structure

```
transtr/
├── main.py              # Entry point - startup checks, orchestration, processing
├── config_manager.py    # Config file read/write, directory setup, model prompts
├── system_checks.py     # OS detection, Python version, model verification
├── summarizer.py        # LLM API client - routes to Ollama or Anthropic
├── requirements.txt     # Python dependencies (requests, anthropic)
├── README.md            # This file
└── conf/
    └── transtr.conf     # Application configuration (created at runtime)
```

### File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | Application entry point. Parses CLI args, bootstraps config, runs system checks, validates input files, processes each file through the selected LLM, writes output, and generates a summary log. |
| `config_manager.py` | Manages `./conf/transtr.conf`. Handles creation of the conf directory and file, reading/writing config values, model selection prompts (Ollama and Anthropic), directory path prompts, instructions file verification, Anthropic API key retrieval, and interactive reconfiguration. |
| `system_checks.py` | Detects the host OS and maps it to the allowed OS list. Validates Python version (3.10+). Checks whether the selected Ollama model is installed via `ollama list`. Skips local checks for cloud models. |
| `summarizer.py` | Contains the `summarize()` function. Routes to Ollama REST API (`/api/generate`) or Anthropic Messages API (`messages.create`) depending on the selected model. Returns the generated summary as a string. |
| `requirements.txt` | Lists Python dependencies: `requests` (Ollama HTTP client) and `anthropic` (Claude SDK). |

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
|  |           |  |           |  | log_dir    |  |                  |   |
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
|  | unsupported|          | write .md   |        | log_dir        |    |
|  +------------+          +------+------+        +----------------+    |
|                                 |                                     |
+--------------------------------------------------------------------+--+
                                  |
                        +---------+---------+
                        |                   |
                        v                   v
                +-------------------+ +-------------------+
                |  Ollama Server    | |  Anthropic API    |
                |  localhost:11434  | |  Messages API     |
                |  POST /api/      | |  (cloud, requires |
                |    generate      | |  ANTHROPIC_API_KEY)|
                +-------------------+ +-------------------+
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

| Condition | Behavior |
|-----------|----------|
| Python < 3.10 | Exit with version error |
| Ollama not installed | Exit with install instructions (Ollama models only) |
| Ollama model not pulled | Exit with step-by-step install instructions (Ollama models only) |
| `ANTHROPIC_API_KEY` not set | Prompt for key, provide permanent setup instructions (Anthropic models only) |
| Empty API key entered | Exit with error |
| Unsupported OS on Linux | Exit with list of supported distributions |
| Instructions file not found | Prompt user, exit if still not found |
| Unsupported input file extension | Warning printed, file skipped |
| Per-file processing error | Error logged, file skipped, processing continues |
| No supported files in input_dir | Exit with message |

All errors are reported in console output and recorded in the summary log file.

## License

MIT License
