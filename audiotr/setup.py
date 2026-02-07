"""Setup configuration for audio_transcriber package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="audio-transcriber",
    version="1.0.0",
    author="Audio Transcriber Team",
    description="Transcribe .mp3, .wav, .aac, .flac, .m4a, .ogg, .wma, .opus, .aiff, and .alac audio files to markdown",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "openai-whisper>=20231117",
        "ffmpeg-python>=0.2.0",
        "tqdm>=4.66.0",
        "pydub>=0.25.1",
        "click>=8.1.0",
        "python-dateutil>=2.8.2",
    ],
    entry_points={
        "console_scripts": [
            "audio-transcribe=src.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
