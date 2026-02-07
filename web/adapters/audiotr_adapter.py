"""Adapter wrapping audiotr's TranscriptionPipeline for web use."""

import os
from datetime import datetime
from typing import Dict, Any

from .base import BaseAdapter
from web.jobs import JobStatus
from audiotr.src.pipeline import TranscriptionPipeline, PipelineResult


class AudiotrAdapter(BaseAdapter):
    """Run audio transcription in a background thread."""

    def run(self, job, upload_path: str, output_dir: str, settings: dict) -> Dict[str, Any]:
        """Execute audio transcription. Called from ThreadPoolExecutor.

        Args:
            job: Job object for progress updates.
            upload_path: Path to uploaded audio file.
            output_dir: Directory for output markdown.
            settings: Dict with model, style, language, device, include_metadata.

        Returns:
            Result dict with success flag and data or error.
        """
        job.status = JobStatus.RUNNING
        job.started_at = datetime.now()

        pipeline = TranscriptionPipeline(
            model=settings.get("model", "base"),
            style=settings.get("style", "timestamped"),
            language=settings.get("language"),
            device=settings.get("device"),
            keep_converted=False,
            include_metadata=settings.get("include_metadata", True),
        )

        callback = self.make_progress_callback(job)

        try:
            stem = os.path.splitext(os.path.basename(upload_path))[0]
            output_path = os.path.join(output_dir, f"{stem}_transcript.md")

            with self.suppress_stdout():
                result: PipelineResult = pipeline.process(
                    upload_path, output_path, callback
                )

            if result.success:
                job.status = JobStatus.COMPLETED
                job.result = {
                    "success": True,
                    "markdown_content": result.markdown_content,
                    "output_path": result.output_path,
                    "media_info": result.audio_info,
                    "language": result.transcription.language if result.transcription else None,
                    "word_count": result.transcription.word_count if result.transcription else 0,
                    "segment_count": result.transcription.segment_count if result.transcription else 0,
                }
                return job.result
            else:
                job.status = JobStatus.FAILED
                job.error = result.error
                return {"success": False, "error": result.error}

        except Exception as e:
            job.status = JobStatus.FAILED
            job.error = str(e)
            return {"success": False, "error": str(e)}

        finally:
            pipeline.cleanup()
            job.completed_at = datetime.now()
