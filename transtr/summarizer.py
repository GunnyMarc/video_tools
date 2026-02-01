"""Summarize video transcription using Ollama or Anthropic Claude."""

import requests

from config_manager import is_anthropic_model


def summarize(transcript_text: str, instructions: str, model: str, base_url: str = "http://localhost:11434") -> str:
    """Send transcript for summarization using the provided instructions.

    Args:
        transcript_text: The markdown transcript content to summarize.
        instructions: Markdown instructions defining the desired summary format.
        model: Model name to use (Ollama or Anthropic).
        base_url: Ollama API base URL (ignored for Anthropic models).

    Returns:
        The generated summary as a string.
    """
    if is_anthropic_model(model):
        return _summarize_anthropic(transcript_text, instructions, model)
    return _summarize_ollama(transcript_text, instructions, model, base_url)


def _summarize_ollama(transcript_text: str, instructions: str, model: str, base_url: str) -> str:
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


def _summarize_anthropic(transcript_text: str, instructions: str, model: str) -> str:
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
    message = client.messages.create(
        model=model,
        max_tokens=4096,
        system=instructions,
        messages=[
            {"role": "user", "content": transcript_text},
        ],
    )
    return message.content[0].text
