from collections import deque
from datetime import datetime


class DiagnosticTrace:
    """Collect human-readable diagnostic runtime messages."""

    def __init__(self):
        self._entries = deque(maxlen=512)
        self._total_registered = 0
        self._epoch = 0

    def _now(self):
        return datetime.now().isoformat(
            timespec="milliseconds"
        )

    def record(self, message):
        if not isinstance(message, str):
            raise ValueError(
                "Trace message must be a string"
            )

        if not message.strip():
            raise ValueError(
                "Trace message must not be empty"
            )

        self._entries.append(
            {
                "timestamp": self._now(),
                "message": message,
            }
        )
        self._total_registered += 1

    def entries(self):
        return [
            entry.copy()
            for entry in self._entries
        ]

    def lines(self):
        return [
            (
                f"[{entry['timestamp']}] "
                f"{entry['message']}"
            )
            for entry in self._entries
        ]

    def retention(self):
        """Describe this collection's window in the current clear epoch.

        Sequence bounds are one-based accepted-record ordinals, not timestamps.
        Count retention does not bound message/name byte sizes or process RSS.
        """
        retained = len(self._entries)
        total = self._total_registered
        return {
            "limit": self._entries.maxlen,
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
        self._entries.clear()
        self._total_registered = 0
        self._epoch += 1
