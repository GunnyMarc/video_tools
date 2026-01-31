"""Summarize video transcription markdown using Ollama."""

import requests


def summarize(transcript_text: str, instructions: str, model: str, base_url: str = "http://localhost:11434") -> str:
    """Send transcript to Ollama for summarization using the provided instructions.

    Args:
        transcript_text: The markdown transcript content to summarize.
        instructions: Markdown instructions defining the desired summary format.
        model: Ollama model name to use.
        base_url: Ollama API base URL.

    Returns:
        The generated summary as a string.
    """
    response = requests.post(
        f"{base_url}/api/generate",
        json={
            "model": model,
            "system": instructions,
            "prompt": transcript_text,
            "stream": False,
        },
        timeout=600,
    )
    response.raise_for_status()
    return response.json()["response"]
