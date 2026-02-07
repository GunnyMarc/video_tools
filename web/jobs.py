"""Job manager: in-memory job tracking with thread-safe progress updates."""

import uuid
import threading
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
from dataclasses import dataclass, field


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Job:
    """Represents a single processing job (transcription or summarization)."""

    id: str
    job_type: str  # "videotr", "audiotr", or "transtr"
    status: JobStatus
    progress: float = 0.0
    message: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    input_filename: str = ""
    settings: Dict[str, Any] = field(default_factory=dict)
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)
    _event: threading.Event = field(default_factory=threading.Event, repr=False)

    def update_progress(self, progress: float, message: str):
        """Thread-safe progress update. Called from background worker."""
        with self._lock:
            self.progress = progress
            self.message = message
            self._event.set()

    def wait_for_update(self, timeout: float = 1.0) -> bool:
        """Wait for a progress update. Returns True if event was set."""
        result = self._event.wait(timeout=timeout)
        self._event.clear()
        return result

    def to_dict(self) -> dict:
        """Serializable representation (excludes threading primitives)."""
        return {
            "id": self.id,
            "job_type": self.job_type,
            "status": self.status.value,
            "progress": self.progress,
            "message": self.message,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "input_filename": self.input_filename,
            "settings": self.settings,
            "result": self.result,
            "error": self.error,
        }


class JobManager:
    """Thread-safe in-memory job store."""

    def __init__(self):
        self._jobs: Dict[str, Job] = {}
        self._lock = threading.Lock()

    def create_job(self, job_type: str, input_filename: str, settings: dict) -> Job:
        job_id = str(uuid.uuid4())[:8]
        job = Job(
            id=job_id,
            job_type=job_type,
            status=JobStatus.PENDING,
            input_filename=input_filename,
            settings=settings,
        )
        with self._lock:
            self._jobs[job_id] = job
        return job

    def get_job(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    def list_jobs(self) -> list:
        with self._lock:
            return sorted(
                self._jobs.values(), key=lambda j: j.created_at, reverse=True
            )

    def delete_job(self, job_id: str) -> bool:
        with self._lock:
            if job_id in self._jobs:
                del self._jobs[job_id]
                return True
            return False
