"""Dashboard route: landing page."""

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()


@router.get("/")
async def dashboard(request: Request):
    templates: Jinja2Templates = request.app.state.templates
    jobs = request.app.state.job_manager.list_jobs()[:10]
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "active": "dashboard",
        "recent_jobs": jobs,
    })
