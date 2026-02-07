"""Transcript summarization routes: form, process, progress stream, result."""

import os
import asyncio

from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from sse_starlette.sse import EventSourceResponse

from web.config import SUMMARIZER_MODELS, MODEL_DISPLAY_LABELS, TRANSCRIPT_FORMATS, INPUT_DIRS
from web.jobs import JobStatus
from web.adapters.transtr_adapter import TranstrAdapter

router = APIRouter()
adapter = TranstrAdapter()


@router.get("")
async def transtr_page(request: Request):
    templates = request.app.state.templates
    settings = request.app.state.settings
    return templates.TemplateResponse("transtr.html", {
        "request": request,
        "active": "transtr",
        "models": SUMMARIZER_MODELS,
        "model_labels": MODEL_DISPLAY_LABELS,
        "transcript_formats": ", ".join(sorted(TRANSCRIPT_FORMATS)),
        "ollama_base_url": settings.ollama_base_url,
    })


@router.post("/process")
async def process_transcript(
    request: Request,
    transcript_text: str = Form(""),
    instructions: str = Form("Summarize the following transcript."),
    model: str = Form("llama:latest"),
    file: UploadFile = File(None),
    batch_process: str = Form(""),
):
    templates = request.app.state.templates
    settings = request.app.state.settings
    job_settings = {
        "model": model,
        "ollama_base_url": settings.ollama_base_url,
    }

    # --- Batch mode ---
    if batch_process == "on":
        input_dir = INPUT_DIRS["transtr"]
        file_entries = []
        for f in sorted(os.listdir(input_dir)):
            fpath = os.path.join(input_dir, f)
            if os.path.isfile(fpath) and os.path.splitext(f)[1].lower() in TRANSCRIPT_FORMATS:
                try:
                    with open(fpath, "r", encoding="utf-8", errors="replace") as fh:
                        file_entries.append((f, fh.read()))
                except Exception:
                    pass
        if not file_entries:
            return templates.TemplateResponse("partials/error.html", {
                "request": request,
                "error": "No supported transcript files found in transtr/input/",
            })

        label = f"Batch ({len(file_entries)} files)"
        job = request.app.state.job_manager.create_job(
            job_type="transtr", input_filename=label, settings=job_settings,
        )
        request.app.state.executor.submit(
            adapter.run_batch, job, file_entries, instructions, job_settings
        )
        return templates.TemplateResponse("partials/progress.html", {
            "request": request, "job_id": job.id, "filename": label, "tool": "transtr",
        })

    # --- Single file / text mode ---
    text = transcript_text.strip()
    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in TRANSCRIPT_FORMATS:
            return templates.TemplateResponse("partials/error.html", {
                "request": request,
                "error": f"Unsupported format: {ext}. Supported: {', '.join(sorted(TRANSCRIPT_FORMATS))}",
            })
        content = await file.read()
        text = content.decode("utf-8", errors="replace")

    if not text:
        return templates.TemplateResponse("partials/error.html", {
            "request": request,
            "error": "No transcript provided. Paste text or upload a file.",
        })

    filename = file.filename if file and file.filename else "pasted text"
    job = request.app.state.job_manager.create_job(
        job_type="transtr",
        input_filename=filename,
        settings=job_settings,
    )

    request.app.state.executor.submit(
        adapter.run, job, text, instructions, job_settings
    )

    return templates.TemplateResponse("partials/progress.html", {
        "request": request,
        "job_id": job.id,
        "filename": filename,
        "tool": "transtr",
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
        "job_type": "transtr",
    })
