"""FastAPI application: lifespan, router assembly, templates, static files."""

import os
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from web.config import WebSettings, INPUT_DIRS
from web.jobs import JobManager
from web.keystore import KeyStore

WEB_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(WEB_DIR, "templates")
STATIC_DIR = os.path.join(WEB_DIR, "static")

# Default directories for uploads and outputs (under web/)
UPLOAD_DIR = os.path.join(WEB_DIR, "uploads")
OUTPUT_DIR = os.path.join(WEB_DIR, "output")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Set up shared resources on startup, clean up on shutdown."""
    # Create working directories
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for d in INPUT_DIRS.values():
        os.makedirs(d, exist_ok=True)

    # Shared state
    app.state.settings = WebSettings()
    app.state.job_manager = JobManager()
    app.state.executor = ThreadPoolExecutor(max_workers=3)
    keystore = KeyStore(WEB_DIR)
    keystore.apply_to_env()
    app.state.keystore = keystore
    app.state.templates = Jinja2Templates(directory=TEMPLATES_DIR)
    app.state.upload_dir = UPLOAD_DIR
    app.state.output_dir = OUTPUT_DIR

    yield

    # Shutdown
    app.state.executor.shutdown(wait=False)


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application."""
    app = FastAPI(title="Verba", lifespan=lifespan)

    # Static files
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    # Register route modules
    from web.routes.dashboard import router as dashboard_router
    from web.routes.videotr_routes import router as videotr_router
    from web.routes.audiotr_routes import router as audiotr_router
    from web.routes.transtr_routes import router as transtr_router
    from web.routes.settings_routes import router as settings_router

    app.include_router(dashboard_router)
    app.include_router(videotr_router, prefix="/videotr")
    app.include_router(audiotr_router, prefix="/audiotr")
    app.include_router(transtr_router, prefix="/transtr")
    app.include_router(settings_router, prefix="/settings")

    return app
