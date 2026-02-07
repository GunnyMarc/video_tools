# Transtr

**Video Transcription Summarizer** — a config-driven CLI application that summarizes video transcription files using LLMs via [Ollama](https://ollama.com) (local), [Anthropic](https://www.anthropic.com), [OpenAI](https://openai.com), or [Google Gemini](https://ai.google.dev) (cloud). Transtr reads input files from a configured directory, applies summarization instructions through a selected model, and writes markdown summaries to an output directory.

## Features

- **Multi-Provider LLM Backend**: Local Ollama models and cloud-based Anthropic, OpenAI, and Google Gemini models
- **Config-File Driven**: Persistent `./conf/transtr.conf` — no repeated prompts on subsequent runs
- **Automatic OS Detection**: Identifies macOS, Ubuntu, RHEL, SuSe Linux, Rocky Linux, and Windows Server
- **Model Verification**: Checks that Ollama models are installed or that the required API key is set before processing
- **User-Configurable Instructions**: Markdown instructions file serves as the LLM system prompt
- **Multi-Format Input**: Supports `.txt`, `.md`, `.csv`, `.rtf`, `.tsv`
- **Batch Processing**: Processes all supported files in the input directory with per-file error handling
- **Timestamped Logging**: Datetime-stamped log files written to a configurable `log_dir`
- **Interactive Reconfiguration**: `--configure` flag to update all settings interactively

## Prerequisites

- **Python 3.10+**
- **Ollama** installed and running locally (for Ollama models only)
  - At least one Ollama model pulled (see [Model Installation](#model-installation))
- **ANTHROPIC_API_KEY** environment variable set (for Anthropic models only)
- **OPENAI_API_KEY** environment variable set (for OpenAI models only)
- **GOOGLE_API_KEY** environment variable set (for Google Gemini models only)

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

### API Key Setup (Commercial Models)

Commercial/cloud models require an API key set in the environment. Transtr will prompt for the key at startup if it is not set, and configure it for the current session.

```bash
# Anthropic models
export ANTHROPIC_API_KEY="your-key-here"

# OpenAI models
export OPENAI_API_KEY="your-key-here"

# Google Gemini models
export GOOGLE_API_KEY="your-key-here"
```

To set permanently, add the appropriate `export` line to your shell profile (`~/.bashrc`, `~/.zshrc`, or equivalent).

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
5. **Model selection** — if no model in config or the configured model is not in the supported list, prompt user to select from available models
6. **Model verification** — check Ollama installation via `ollama list` (local models) or validate the required API key (cloud models); exit with instructions if missing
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

### Open-Source / Local (Ollama)

| Model ID | Display Name | Type |
|----------|-------------|------|
| `llama:latest` | llama:latest | Local |
| `mistral:7b` | Mistral 7B | Local |
| `mixtral:8x7b` | Mixtral 8x7B | Local |
| `mixtral:8x22b` | Mixtral 8x22B | Local |
| `qwen2.5:latest` | Qwen 2.5 | Local |
| `gemma2:latest` | Gemma 2 | Local |
| `gemma3:latest` | Gemma 3 | Local |

### Commercial / Cloud (Commercial/$$$)

| Model ID | Display Name | Provider | Required Environment Variable |
|----------|-------------|----------|-------------------------------|
| `claude-sonnet-4-20250514` | Anthropic Sonnet 4 (Commercial/$$$) | Anthropic | `ANTHROPIC_API_KEY` |
| `claude-opus-4-0-20250514` | Anthropic Opus 4 (Commercial/$$$) | Anthropic | `ANTHROPIC_API_KEY` |
| `claude-haiku-4-20250514` | Anthropic Haiku 4 (Commercial/$$$) | Anthropic | `ANTHROPIC_API_KEY` |
| `gpt-4o` | OpenAI GPT-4o (Commercial/$$$) | OpenAI | `OPENAI_API_KEY` |
| `gpt-4o-mini` | OpenAI GPT-4o-mini (Commercial/$$$) | OpenAI | `OPENAI_API_KEY` |
| `gemini-1.5-flash` | Google Gemini 1.5 Flash (Commercial/$$$) | Google | `GOOGLE_API_KEY` |
| `gemini-1.5-pro` | Google Gemini 1.5 Pro (Commercial/$$$) | Google | `GOOGLE_API_KEY` |

### Model Descriptions

#### Ollama Models (Local)

**llama:latest** is Meta's LLaMA model served locally through Ollama. It provides strong general-purpose language understanding and generation with no data leaving your machine. As a local model it requires sufficient RAM and CPU (or GPU) resources on the host, but avoids any API costs or network latency. It is a solid default choice for summarization tasks where privacy and offline capability are priorities.

**Mistral 7B** (`mistral:7b`) is Mistral AI's 7-billion parameter open-weight model, known for punching above its weight class in reasoning and instruction-following benchmarks relative to its parameter count. It tends to produce concise, well-structured output and handles technical content effectively. It runs entirely on the local machine through Ollama with no external API calls.

**Mixtral 8x7B** (`mixtral:8x7b`) is Mistral AI's mixture-of-experts model combining eight 7B parameter experts. It achieves performance competitive with much larger dense models while remaining efficient at inference time. It handles complex multi-topic transcripts well and produces detailed, well-organized summaries. Requires more RAM than Mistral 7B.

**Mixtral 8x22B** (`mixtral:8x22b`) is Mistral AI's largest open mixture-of-experts model, combining eight 22B parameter experts. It delivers the highest quality output among the Mistral family of models, with strong reasoning and nuanced summarization capabilities. It requires substantial RAM and GPU resources for local inference.

**Qwen 2.5** (`qwen2.5:latest`) is Alibaba's open-weight model from the Qwen family. It provides strong multilingual support and solid performance on summarization and instruction-following tasks. It is a good choice when working with transcripts that contain multilingual content or technical terminology across languages.

**Gemma 2** (`gemma2:latest`) is Google's second-generation lightweight open model designed for efficient local inference. It excels at shorter-form generation tasks and produces clean, readable summaries. Its smaller resource footprint makes it a good option for machines with limited RAM or when processing large batches where speed matters more than maximum depth.

**Gemma 3** (`gemma3:latest`) is Google's third-generation open model, offering improved reasoning and instruction adherence over Gemma 2. It provides stronger performance on complex summarization tasks while maintaining efficient local inference characteristics.

#### Anthropic Models (Commercial/$$$)

**Anthropic Sonnet 4** (`claude-sonnet-4-20250514`) is Anthropic's balanced cloud model, offering strong reasoning and writing quality at moderate cost and latency. It handles long transcripts well, follows complex instructions reliably, and produces well-organized summaries. Sonnet is the recommended starting point for cloud-based summarization when cost and quality both matter. Requires `ANTHROPIC_API_KEY`.

**Anthropic Opus 4** (`claude-opus-4-0-20250514`) is Anthropic's most capable model, delivering the highest quality output across reasoning, nuance, and instruction adherence. It excels at complex summarization tasks that require understanding subtle context, technical terminology, or multi-layered content. It is slower and more expensive per token than Sonnet, making it best suited for high-value content where output quality is the top priority. Requires `ANTHROPIC_API_KEY`.

**Anthropic Haiku 4** (`claude-haiku-4-20250514`) is Anthropic's fastest and most cost-effective cloud model. It provides good summarization quality at significantly lower latency and cost compared to Sonnet and Opus. It is well-suited for high-volume batch processing or situations where turnaround speed matters more than capturing every nuance in the source material. Requires `ANTHROPIC_API_KEY`.

#### OpenAI Models (Commercial/$$$)

**OpenAI GPT-4o** (`gpt-4o`) is OpenAI's flagship multimodal model, offering strong reasoning, instruction following, and high-quality text generation. It handles long transcripts effectively and produces well-structured summaries. Requires `OPENAI_API_KEY`.

**OpenAI GPT-4o-mini** (`gpt-4o-mini`) is OpenAI's smaller, faster, and more cost-effective variant of GPT-4o. It provides good summarization quality at lower cost and latency, making it suitable for high-volume batch processing. Requires `OPENAI_API_KEY`.

#### Google Gemini Models (Commercial/$$$)

**Google Gemini 1.5 Flash** (`gemini-1.5-flash`) is Google's fast and cost-efficient model with a large context window. It handles very long transcripts well and produces summaries quickly. It is a good choice for batch processing large volumes of transcription files. Requires `GOOGLE_API_KEY`.

**Google Gemini 1.5 Pro** (`gemini-1.5-pro`) is Google's most capable Gemini model, offering strong reasoning, long-context understanding, and high-quality output. It excels at complex summarization tasks with lengthy or multi-topic transcripts. Requires `GOOGLE_API_KEY`.

### LLM Routing

Transtr automatically routes requests based on the selected model:

- **Ollama path**: POST to `http://localhost:11434/api/generate` with `{model, system, prompt, stream: false}` and a 600-second timeout. The instructions file content is sent as the `system` field and the input file content as the `prompt`.
- **Anthropic path**: Uses the `anthropic` Python SDK to call `messages.create()` with `max_tokens=4096`. The instructions file content is sent as the `system` parameter and the input file content as a `user` message. Requires `ANTHROPIC_API_KEY` in the environment.
- **OpenAI path**: Uses the `openai` Python SDK to call `chat.completions.create()` with `max_tokens=4096`. The instructions file content is sent as the `system` message and the input file content as the `user` message. Requires `OPENAI_API_KEY` in the environment.
- **Google path**: Uses the `google-generativeai` Python SDK to call `GenerativeModel.generate_content()`. The instructions file content is sent as the `system_instruction` and the input file content as the prompt. Requires `GOOGLE_API_KEY` in the environment.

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
     ollama pull mistral:7b
     ollama pull mixtral:8x7b
     ollama pull mixtral:8x22b
     ollama pull qwen2.5:latest
     ollama pull gemma2:latest
     ollama pull gemma3:latest

4. Verify the model is available:
     ollama list

5. Re-run Transtr:
     python main.py
```

### Commercial / Cloud Models

Commercial models are cloud-based and require no local installation. Set the appropriate API key for your selected provider:

```bash
# Anthropic models
export ANTHROPIC_API_KEY="your-key-here"

# OpenAI models
export OPENAI_API_KEY="your-key-here"

# Google Gemini models
export GOOGLE_API_KEY="your-key-here"
```

If the required key is not set, Transtr will prompt for it at startup and provide instructions for permanent configuration.

## Project Structure

```
transtr/
├── main.py              # Entry point - startup checks, orchestration, processing
├── config_manager.py    # Config file read/write, directory setup, model prompts
├── system_checks.py     # OS detection, Python version, model verification
├── summarizer.py        # LLM API client - routes to Ollama, Anthropic, OpenAI, or Google
├── requirements.txt     # Python dependencies (requests, anthropic, openai, google-generativeai)
├── README.md            # This file
└── conf/
    └── transtr.conf     # Application configuration (created at runtime)
```

### File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | Application entry point. Parses CLI args, bootstraps config, runs system checks, validates input files, processes each file through the selected LLM, writes output, and generates a summary log. |
| `config_manager.py` | Manages `./conf/transtr.conf`. Handles creation of the conf directory and file, reading/writing config values, model selection prompts (Ollama, Anthropic, OpenAI, and Google), directory path prompts, instructions file verification, API key retrieval for all commercial providers, and interactive reconfiguration. |
| `system_checks.py` | Detects the host OS and maps it to the allowed OS list. Validates Python version (3.10+). Checks whether the selected Ollama model is installed via `ollama list`. Skips local checks for cloud models. |
| `summarizer.py` | Contains the `summarize()` function. Routes to Ollama REST API (`/api/generate`), Anthropic Messages API, OpenAI Chat Completions API, or Google Generative AI API depending on the selected model. Returns the generated summary as a string. |
| `requirements.txt` | Lists Python dependencies: `requests` (Ollama HTTP client), `anthropic` (Anthropic SDK), `openai` (OpenAI SDK), and `google-generativeai` (Google Gemini SDK). |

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
                 +----------+----------+----------+
                 |          |          |          |
                 v          v          v          v
          +-----------+ +---------+ +--------+ +----------+
          | Ollama    | | Anthropic| | OpenAI | | Google   |
          | Server    | | API     | | API    | | Gemini   |
          | localhost | | (needs  | | (needs | | API      |
          | :11434    | | ANTHROPIC| | OPENAI | | (needs   |
          | POST /api | | _API_KEY)| | _API   | | GOOGLE   |
          | /generate | |         | | _KEY)  | | _API_KEY)|
          +-----------+ +---------+ +--------+ +----------+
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
& file       exit if     API key      dirs incl.    verify in    unsupported  Ollama,       write log
             too old     check        log_dir       instr_dir    skip them    Anthropic,    to log_dir
                                                                              OpenAI, or
                                                                              Google
                                                                              write .md
```

## Error Handling

| Condition | Behavior |
|-----------|----------|
| Python < 3.10 | Exit with version error |
| Ollama not installed | Exit with install instructions (Ollama models only) |
| Ollama model not pulled | Exit with step-by-step install instructions (Ollama models only) |
| `ANTHROPIC_API_KEY` not set | Prompt for key, provide permanent setup instructions (Anthropic models only) |
| `OPENAI_API_KEY` not set | Prompt for key, provide permanent setup instructions (OpenAI models only) |
| `GOOGLE_API_KEY` not set | Prompt for key, provide permanent setup instructions (Google Gemini models only) |
| Empty API key entered | Exit with error |
| Configured model not in supported list | Prompt user to select a new model from the supported list |
| Unsupported OS on Linux | Exit with list of supported distributions |
| Instructions file not found | Prompt user, exit if still not found |
| Unsupported input file extension | Warning printed, file skipped |
| Per-file processing error | Error logged, file skipped, processing continues |
| No supported files in input_dir | Exit with message |

All errors are reported in console output and recorded in the summary log file.

## License

MIT License
