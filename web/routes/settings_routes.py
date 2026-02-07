"""Settings routes: view and update web application settings."""

from fastapi import APIRouter, Request, Form

from web.config import WHISPER_MODELS, DEVICE_CHOICES, MARKDOWN_STYLES

router = APIRouter()


@router.get("")
async def settings_page(request: Request):
    templates = request.app.state.templates
    settings = request.app.state.settings
    keystore = request.app.state.keystore
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "active": "settings",
        "settings": settings,
        "whisper_models": WHISPER_MODELS,
        "device_choices": DEVICE_CHOICES,
        "markdown_styles": MARKDOWN_STYLES,
        "stored_vendors": keystore.stored_vendors(),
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
    api_vendor: str = Form(""),
    api_key: str = Form(""),
):
    settings = request.app.state.settings
    settings.whisper_model = whisper_model
    settings.device = device
    settings.language = language if language else "auto"
    settings.markdown_style = markdown_style
    settings.include_metadata = include_metadata == "on"
    settings.ollama_base_url = ollama_base_url

    # Save API key if vendor and key are both provided
    keystore = request.app.state.keystore
    if api_vendor and api_key:
        keystore.save_key(api_vendor, api_key)
        keystore.apply_to_env()

    templates = request.app.state.templates
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "active": "settings",
        "settings": settings,
        "whisper_models": WHISPER_MODELS,
        "device_choices": DEVICE_CHOICES,
        "markdown_styles": MARKDOWN_STYLES,
        "stored_vendors": keystore.stored_vendors(),
        "saved": True,
    })
