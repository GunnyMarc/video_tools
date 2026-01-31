# Video Transcriber

A Python tool to transcribe video files (.mov, .mpeg, .mkv) and output the transcript to markdown format.

## Features

- **Multiple Video Formats**: Supports `.mov`, `.mpeg`, `.mpg`, `.mkv`, `.mp4`, `.avi`, and `.webm`
- **Accurate Transcription**: Uses OpenAI Whisper for state-of-the-art speech recognition
- **Multiple Output Styles**: Simple, timestamped, detailed, or SRT-style markdown
- **Batch Processing**: Transcribe multiple videos at once
- **Language Detection**: Automatically detects spoken language
- **GPU Acceleration**: CUDA support for faster transcription

## Prerequisites

### System Requirements

1. **Python 3.8+**
2. **FFmpeg** - Required for audio extraction

   ```bash
   # macOS
   brew install ffmpeg

   # Ubuntu/Debian
   sudo apt update && sudo apt install ffmpeg

   # Windows (using Chocolatey)
   choco install ffmpeg
   ```

3. **CUDA** (optional) - For GPU acceleration

## Installation

1. Clone or navigate to the repository:

   ```bash
   cd video_transcriber
   ```

2. Create a virtual environment (recommended):

   ```bash
   python -m venv videotr
   source videotr/bin/activate  # Linux/macOS
   # or
   videotr\Scripts\activate     # Windows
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

### Command Line Interface

#### Transcribe a Single Video

```bash
# Basic usage
python main.py transcribe video.mov

# Specify output file
python main.py transcribe video.mkv -o transcript.md

# Use a larger model for better accuracy
python main.py transcribe video.mpeg --model medium

# Use detailed markdown style
python main.py transcribe video.mov --style detailed

# Specify language
python main.py transcribe video.mkv --language en

# Enable GPU acceleration (CUDA)
python main.py transcribe video.mov --device cuda

# Force CPU (useful if GPU has issues)
python main.py transcribe video.mov --device cpu
```

#### Batch Processing

```bash
# Transcribe multiple videos
python main.py batch video1.mov video2.mpeg video3.mkv

# Specify output directory
python main.py batch *.mov --output-dir ./transcripts
```

#### Get Video Information

```bash
python main.py info video.mov
```

#### List Available Models

```bash
python main.py models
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

# Transcribe a video
result = pipeline.process("video.mov")

if result.success:
    print(f"Saved to: {result.output_path}")
    print(f"Words: {result.transcription.word_count}")
else:
    print(f"Error: {result.error}")
```

#### Using Individual Components

```python
from src import AudioExtractor, Transcriber, MarkdownFormatter

# Extract audio
extractor = AudioExtractor()
audio_path = extractor.extract_audio("video.mov")

# Transcribe
transcriber = Transcriber(model_name="base")
result = transcriber.transcribe(audio_path)

# Format as markdown
formatter = MarkdownFormatter(style="timestamped")
markdown = formatter.format(result, video_path="video.mov")

# Save
formatter.save(markdown, "transcript.md")
```

## Whisper Models

| Model     | Parameters | Speed    | Accuracy | VRAM Required |
|-----------|------------|----------|----------|---------------|
| tiny      | 39M        | Fastest  | Lower    | ~1 GB         |
| base      | 74M        | Fast     | Good     | ~1 GB         |
| small     | 244M       | Medium   | Better   | ~2 GB         |
| medium    | 769M       | Slower   | High     | ~5 GB         |
| large     | 1550M      | Slowest  | Highest  | ~10 GB        |
| large-v2  | 1550M      | Slowest  | Highest  | ~10 GB        |
| large-v3  | 1550M      | Slowest  | Highest  | ~10 GB        |

**Recommendations:**
- Use `base` for quick transcriptions
- Use `small` or `medium` for better accuracy
- Use `large-v3` for production quality (requires GPU)

## Markdown Output Styles

### Simple
Plain text without timestamps.

### Timestamped (Default)
```markdown
**[00:00.000]** Hello and welcome to this video.
**[00:03.500]** Today we'll be discussing...
```

### Detailed
Includes metadata table, segment information, and statistics.

### SRT Style
Subtitle format embedded in markdown code block.

## Output Example

```markdown
# Transcript: my_video

## Metadata

- **Source File:** `my_video.mov`
- **Duration:** 05:32
- **Language:** en
- **Model Used:** Whisper base
- **Word Count:** 847
- **Segments:** 42

## Transcript

**[00:00.000]** Welcome to this tutorial on Python programming.
**[00:04.250]** In this video, we'll cover the basics of...
```

## Project Structure

```
video_transcriber/
├── main.py              # Entry point
├── requirements.txt     # Dependencies
├── setup.py            # Package configuration
├── README.md           # This file
├── src/
│   ├── __init__.py     # Package exports
│   ├── extractor.py    # Audio extraction (FFmpeg)
│   ├── transcriber.py  # Speech-to-text (Whisper)
│   ├── formatter.py    # Markdown formatting
│   ├── pipeline.py     # Full workflow orchestration
│   └── cli.py          # Command-line interface
├── output/             # Default output directory
└── tests/              # Test files
```

## Device Selection (CPU/GPU)

The transcriber supports both CPU and GPU (CUDA) processing:

| Option | Command | Description |
|--------|---------|-------------|
| Auto-detect | *(no flag)* | Automatically uses CUDA if available, otherwise CPU |
| Force GPU | `--device cuda` | Explicitly use NVIDIA GPU with CUDA |
| Force CPU | `--device cpu` | Explicitly use CPU only |

### Enable GPU Acceleration

```bash
# Single video
python main.py transcribe video.mov --device cuda

# Batch processing
python main.py batch *.mov --device cuda --model large-v3
```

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
python main.py transcribe video.mov --device cpu --model small
```

### Slow Transcription
- Use a smaller model (`tiny` or `base`)
- Enable GPU acceleration with CUDA
- Ensure no other GPU-intensive tasks are running

## License

MIT License
