import json
from hashlib import sha256
from pathlib import Path

from anima.core.event_bus import Event


def _hash_raw_source(path):
    """Hash current physical bytes; no stat-only cache or retained file data."""
    digest = sha256()
    try:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1_048_576), b""):
                digest.update(block)
    except FileNotFoundError:
        return None
    return digest.digest()


class _ValidatedRawRead:
    """One processing call's full guard result, never a canonical/cache store."""

    def __init__(self, event_log, records, digest):
        self._event_log = event_log
        self._path = event_log.log_file
        self._digest = digest
        self._by_id = {record["id"]: record for record in records}

    def for_association(self, event_log):
        # Preserve the old second-read boundary even after a SQLite lock wait.
        # Exact byte equality permits using the already validated records.
        # A changed source must take the original full-validation route.
        if event_log is not self._event_log or event_log.log_file != self._path:
            return None
        if _hash_raw_source(self._path) != self._digest:
            return None
        return self._by_id


class EventLog:
    def __init__(self, log_file="data/events.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self._known_ids = None

    def _load_known_ids(self):
        if self._known_ids is None:
            self._known_ids = {
                record["id"]
                for record in self.load_events()
            }

        return self._known_ids

    def _require_complete_tail(self):
        """Refuse append when the existing JSONL lacks a final LF.

        A syntactically valid JSON object without LF is not committed JSONL.
        Never append to that tail and never silently truncate source bytes.
        """
        try:
            with self.log_file.open("rb") as stream:
                stream.seek(0, 2)
                if stream.tell() == 0:
                    return
                stream.seek(-1, 2)
                if stream.read(1) != b"\n":
                    raise ValueError(
                        f"Invalid event log {self.log_file}: "
                        "unterminated trailing JSONL record; append refused"
                    )
        except FileNotFoundError:
            return

    def write(self, event):
        if not isinstance(event, Event):
            raise ValueError(
                "EventLog.write() requires an Event"
            )

        record = event.to_dict()
        Event.validate_record(record)

        known_ids = self._load_known_ids()

        if record["id"] in known_ids:
            raise ValueError(
                f"Duplicate event id: {record['id']}"
            )

        # _known_ids may be cached: always inspect the physical tail.
        self._require_complete_tail()
        with self.log_file.open(
            "a",
            encoding="utf-8",
            newline="\n",
        ) as file:
            json.dump(
                record,
                file,
                ensure_ascii=False,
                allow_nan=False,
            )
            file.write("\n")

        known_ids.add(record["id"])

    def load_events(self, *, _digest=None):
        if not self.log_file.exists():
            return []

        events = []
        seen_ids = set()

        with self.log_file.open(
            "r",
            encoding="utf-8",
            newline="\n",
        ) as file:
            for line_number, line in enumerate(
                file,
                start=1,
            ):
                # Match EventRetrieval: a record ends only at a physical LF.
                # newline="\\n" disables universal newline conversion.
                if line and not line.endswith("\n"):
                    raise ValueError(
                        f"Invalid event log {self.log_file}, "
                        f"line {line_number}: unterminated JSONL record"
                    )
                if _digest is not None:
                    # UTF-8 decoding with newline="\\n" preserves exact bytes
                    # for valid input, including CRLF and blank separator lines.
                    _digest.update(line.encode("utf-8"))
                line = line.strip()

                if not line:
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(
                        f"Invalid event log {self.log_file}, "
                        f"line {line_number}: malformed JSON"
                    ) from error

                try:
                    Event.validate_record(record)
                except ValueError as error:
                    raise ValueError(
                        f"Invalid event log {self.log_file}, "
                        f"line {line_number}: {error}"
                    ) from error

                event_id = record["id"]

                if event_id in seen_ids:
                    raise ValueError(
                        f"Invalid event log {self.log_file}, "
                        f"line {line_number}: "
                        f"duplicate event id {event_id}"
                    )

                seen_ids.add(event_id)
                events.append(record)

        if self._known_ids is not None:
            self._known_ids = set(seen_ids)

        return events
