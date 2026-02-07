"""Base adapter with shared utilities for pipeline wrapping."""

import io
import sys
import contextlib


class BaseAdapter:
    """Base class for pipeline adapters.

    Provides stdout suppression (both videotr and audiotr pipelines have
    print() calls inside their update_progress() closures) and a factory
    for creating progress callbacks that feed into the Job object.
    """

    @staticmethod
    @contextlib.contextmanager
    def suppress_stdout():
        """Redirect stdout to a string buffer during pipeline execution.

        The pipeline.process() methods print progress to stdout via an
        internal update_progress() closure. The same data is also delivered
        via the progress_callback parameter, so suppressing stdout is safe.
        This runs in a dedicated background thread, not the main thread.
        """
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        try:
            yield
        finally:
            sys.stdout = old_stdout

    @staticmethod
    def make_progress_callback(job):
        """Create a progress_callback(float, str) that updates a Job."""
        def callback(progress: float, message: str):
            job.update_progress(progress, message)
        return callback
