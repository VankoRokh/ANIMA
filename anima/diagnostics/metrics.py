from collections import deque
import resource
import time


class DiagnosticMetrics:
    """Collect lightweight timing and process resource metrics."""

    def __init__(self):
        self._timings = deque(maxlen=512)
        self._total_registered = 0
        self._epoch = 0

    def measure(self, name, operation):
        if not isinstance(name, str):
            raise ValueError(
                "Metric name must be a string"
            )

        if not name.strip():
            raise ValueError(
                "Metric name must not be empty"
            )

        if not callable(operation):
            raise ValueError(
                "Measured operation must be callable"
            )

        started = time.perf_counter()

        result = operation()

        duration = time.perf_counter() - started

        self._timings.append(
            {
                "name": name,
                "duration_seconds": duration,
            }
        )

        self._total_registered += 1
        return result

    def timings(self):
        return [
            timing.copy()
            for timing in self._timings
        ]

    def resources(self):
        usage = resource.getrusage(
            resource.RUSAGE_SELF
        )

        return {
            "cpu_user_seconds": usage.ru_utime,
            "cpu_system_seconds": usage.ru_stime,
            "max_rss_kb": usage.ru_maxrss,
        }

    def snapshot(self):
        return {
            "timings": self.timings(),
            "resources": self.resources(),
            "retention": (
                self.retention()
                if getattr(self.timings, "__func__", None) is _BASE_TIMINGS
                else None
            ),
        }

    def retention(self):
        """Describe this collection's window in the current clear epoch.

        Sequence bounds are one-based accepted-record ordinals, not timestamps.
        Count retention does not bound message/name byte sizes or process RSS.
        """
        retained = len(self._timings)
        total = self._total_registered
        return {
            "limit": self._timings.maxlen,
            "epoch": self._epoch,
            "total_registered": total,
            "retained": retained,
            "evicted": total - retained,
            "first_sequence": total - retained + 1 if retained else None,
            "last_sequence": total if retained else None,
            "scope": "since_clear",
            "sample_scope": "retained_window",
        }

    def clear(self):
        self._timings.clear()
        self._total_registered = 0
        self._epoch += 1


_BASE_TIMINGS = DiagnosticMetrics.timings
