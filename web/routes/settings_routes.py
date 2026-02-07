"""Settings routes: view and update web application settings."""

import os

from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse

from web.config import WHISPER_MODELS, DEVICE_CHOICES, MARKDOWN_STYLES, SUMMARIZER_MODELS

router = APIRouter()


@router.get("")
async def settings_page(request: Request):
    templates = request.app.state.templates
    settings = request.app.state.settings
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "active": "settings",
        "settings": settings,
        "whisper_models": WHISPER_MODELS,
        "device_choices": DEVICE_CHOICES,
        "markdown_styles": MARKDOWN_STYLES,
        "saved": False,
    })


@router.post("")
async def update_settings(
    request: Request,
    whisper_model: str = Form("base"),
    device: str = Form("auto"),
    language: str = Form("auto"),
    markdown_style: str = Form("timestamped"),
    include_metadata: str = Form("on"),
    ollama_base_url: str = Form("http://localhost:11434"),
    anthropic_api_key: str = Form(""),
    openai_api_key: str = Form(""),
    google_api_key: str = Form(""),
):
    settings = request.app.state.settings
    settings.whisper_model = whisper_model
    settings.device = device
    settings.language = language if language else "auto"
    settings.markdown_style = markdown_style
    settings.include_metadata = include_metadata == "on"
    settings.ollama_base_url = ollama_base_url

    # Set API keys as environment variables if provided
    if anthropic_api_key:
        os.environ["ANTHROPIC_API_KEY"] = anthropic_api_key
    if openai_api_key:
        os.environ["OPENAI_API_KEY"] = openai_api_key
    if google_api_key:
        os.environ["GOOGLE_API_KEY"] = google_api_key

    templates = request.app.state.templates
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "active": "settings",
        "settings": settings,
        "whisper_models": WHISPER_MODELS,
        "device_choices": DEVICE_CHOICES,
        "markdown_styles": MARKDOWN_STYLES,
        "saved": True,
    })
