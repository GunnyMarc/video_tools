"""Audio transcription routes: upload, process, progress stream, result, download."""

import os
import json
import asyncio
import uuid

from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from sse_starlette.sse import EventSourceResponse

from web.config import WHISPER_MODELS, MARKDOWN_STYLES, AUDIO_FORMATS, INPUT_DIRS
from web.jobs import JobStatus
from web.adapters.audiotr_adapter import AudiotrAdapter

router = APIRouter()
adapter = AudiotrAdapter()


@router.get("")
async def audiotr_page(request: Request):
    templates = request.app.state.templates
    settings = request.app.state.settings
    return templates.TemplateResponse("audiotr.html", {
        "request": request,
        "active": "audiotr",
        "whisper_models": WHISPER_MODELS,
        "markdown_styles": MARKDOWN_STYLES,
        "audio_formats": ", ".join(sorted(AUDIO_FORMATS)),
        "audio_accept": ",".join(sorted(AUDIO_FORMATS)),
        "default_model": settings.whisper_model,
        "default_style": settings.markdown_style,
    })


@router.post("/upload")
async def upload_audio(
    request: Request,
    file: UploadFile = File(None),
    model: str = Form("base"),
    style: str = Form("timestamped"),
    language: str = Form(""),
    batch_process: str = Form(""),
):
    templates = request.app.state.templates
    settings = request.app.state.settings
    job_settings = {
        "model": model,
        "style": style,
        "language": language if language else settings.get_effective_language(),
        "device": settings.get_effective_device(),
        "include_metadata": settings.include_metadata,
    }

    # --- Batch mode ---
    if batch_process == "on":
        input_dir = INPUT_DIRS["audiotr"]
        file_paths = sorted(
            os.path.join(input_dir, f)
            for f in os.listdir(input_dir)
            if os.path.isfile(os.path.join(input_dir, f))
            and os.path.splitext(f)[1].lower() in AUDIO_FORMATS
        )
        if not file_paths:
            return templates.TemplateResponse("partials/error.html", {
                "request": request,
                "error": f"No supported audio files found in audiotr/input/",
            })

        label = f"Batch ({len(file_paths)} files)"
        job = request.app.state.job_manager.create_job(
            job_type="audiotr", input_filename=label, settings=job_settings,
        )
        output_dir = request.app.state.output_dir
        request.app.state.executor.submit(
            adapter.run_batch, job, file_paths, output_dir, job_settings
        )
        return templates.TemplateResponse("partials/progress.html", {
            "request": request, "job_id": job.id, "filename": label, "tool": "audiotr",
        })

    # --- Single file mode ---
    if not file or not file.filename:
        return templates.TemplateResponse("partials/error.html", {
            "request": request, "error": "No file selected.",
        })

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in AUDIO_FORMATS:
        return templates.TemplateResponse("partials/error.html", {
            "request": request,
            "error": f"Unsupported format: {ext}. Supported: {', '.join(sorted(AUDIO_FORMATS))}",
        })

    upload_dir = request.app.state.upload_dir
    safe_name = f"{uuid.uuid4().hex[:8]}_{file.filename}"
    upload_path = os.path.join(upload_dir, safe_name)
    with open(upload_path, "wb") as f:
        content = await file.read()
        f.write(content)

    job = request.app.state.job_manager.create_job(
        job_type="audiotr", input_filename=file.filename, settings=job_settings,
    )
    output_dir = request.app.state.output_dir
    request.app.state.executor.submit(
        adapter.run, job, upload_path, output_dir, job_settings
    )
    return templates.TemplateResponse("partials/progress.html", {
        "request": request, "job_id": job.id, "filename": file.filename, "tool": "audiotr",
    })


@router.get("/jobs/{job_id}/stream")
async def stream_progress(job_id: str, request: Request):
    job = request.app.state.job_manager.get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    async def event_generator():
        last_progress = -1.0
        while True:
            if await request.is_disconnected():
                break

            current = job.progress
            status = job.status

            if current != last_progress:
                last_progress = current
                pct = int(current * 100)
                html = (
                    f'<div class="progress-bar">'
                    f'<div class="progress-fill" style="width: {pct}%"></div>'
                    f'</div>'
                    f'<p class="progress-message">{job.message}</p>'
                )
                yield {"event": "progress", "data": html}

            if status == JobStatus.COMPLETED:
                yield {"event": "complete", "data": ""}
                break
            elif status == JobStatus.FAILED:
                error_html = (
                    f'<div class="error-card">'
                    f'<h3>Error</h3>'
                    f'<p>{job.error}</p>'
                    f'</div>'
                )
                yield {"event": "error", "data": error_html}
                break

            await asyncio.sleep(0.5)

    return EventSourceResponse(event_generator())


@router.get("/jobs/{job_id}/result")
async def get_result(job_id: str, request: Request):
    job = request.app.state.job_manager.get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    templates = request.app.state.templates

    if job.status == JobStatus.FAILED:
        return templates.TemplateResponse("partials/error.html", {
            "request": request,
            "error": job.error,
        })

    return templates.TemplateResponse("partials/result.html", {
        "request": request,
        "job": job,
        "result": job.result or {},
        "job_type": "audiotr",
    })


@router.get("/jobs/{job_id}/download")
async def download_result(job_id: str, request: Request):
    job = request.app.state.job_manager.get_job(job_id)
    if not job or not job.result or not job.result.get("output_path"):
        raise HTTPException(404, "Result not found")

    output_path = job.result["output_path"]
    if not os.path.exists(output_path):
        raise HTTPException(404, "Output file not found")

    return FileResponse(
        output_path,
        media_type="text/markdown",
        filename=os.path.basename(output_path),
    )
