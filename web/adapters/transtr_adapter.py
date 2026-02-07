"""Adapter wrapping transtr's summarize() function for web use."""

import os
from datetime import datetime
from typing import Dict, Any, List, Tuple

from .base import BaseAdapter
from web.jobs import JobStatus
from web.config import is_openai_model, is_google_model
from transtr.summarizer import summarize


class TranstrAdapter(BaseAdapter):
    """Run transcript summarization in a background thread."""

    def run(self, job, transcript_text: str, instructions: str, settings: dict) -> Dict[str, Any]:
        """Execute transcript summarization. Called from ThreadPoolExecutor.

        The summarize() function is clean (no print/sys.exit/input), so no
        stdout suppression is needed. It makes HTTP/API calls that may block
        for up to 600 seconds (Ollama timeout).

        Args:
            job: Job object for progress updates.
            transcript_text: Transcript content to summarize.
            instructions: Summarization instructions (system prompt).
            settings: Dict with model, ollama_base_url.

        Returns:
            Result dict with success flag and data or error.
        """
        job.status = JobStatus.RUNNING
        job.started_at = datetime.now()

        model = settings.get("model", "llama:latest")
        base_url = settings.get("ollama_base_url", "http://localhost:11434")

        # Pre-flight: check API keys for cloud models
        if is_openai_model(model) and not os.environ.get("OPENAI_API_KEY"):
            job.status = JobStatus.FAILED
            job.error = "OPENAI_API_KEY not set. Configure it in Settings or set it as an environment variable."
            job.completed_at = datetime.now()
            return {"success": False, "error": job.error}

        if is_google_model(model) and not os.environ.get("GOOGLE_API_KEY"):
            job.status = JobStatus.FAILED
            job.error = "GOOGLE_API_KEY not set. Configure it in Settings or set it as an environment variable."
            job.completed_at = datetime.now()
            return {"success": False, "error": job.error}

        try:
            job.update_progress(0.1, f"Sending to model '{model}'...")

            summary = summarize(transcript_text, instructions, model, base_url)

            job.update_progress(1.0, "Summarization complete.")
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.now()
            job.result = {
                "success": True,
                "summary": summary,
                "model_used": model,
                "input_length": len(transcript_text),
                "output_length": len(summary),
            }
            return job.result

        except Exception as e:
            job.status = JobStatus.FAILED
            job.error = str(e)
            job.completed_at = datetime.now()
            return {"success": False, "error": str(e)}

    def run_batch(self, job, file_texts: List[Tuple[str, str]], instructions: str, settings: dict) -> Dict[str, Any]:
        """Summarize multiple transcript files sequentially."""
        job.status = JobStatus.RUNNING
        job.started_at = datetime.now()

        model = settings.get("model", "llama:latest")
        base_url = settings.get("ollama_base_url", "http://localhost:11434")

        results = []
        total = len(file_texts)

        for i, (filename, text) in enumerate(file_texts):
            job.update_progress(i / total, f"Summarizing {i + 1}/{total}: {filename}")
            try:
                summary = summarize(text, instructions, model, base_url)
                results.append({"file": filename, "success": True, "output_length": len(summary)})
            except Exception as e:
                results.append({"file": filename, "success": False, "error": str(e)})

        job.update_progress(1.0, "Batch summarization complete.")
        success_count = sum(1 for r in results if r["success"])
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now()
        job.result = {
            "success": True,
            "batch": True,
            "total": total,
            "success_count": success_count,
            "failed_count": total - success_count,
            "results": results,
        }
        return job.result
