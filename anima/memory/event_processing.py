from datetime import datetime, timezone
from hashlib import sha256

from anima.core.event_bus import Event
from anima.memory.event_log import _ValidatedRawRead
from anima.memory.processor import MemoryProcessor


PROCESSOR_NAME = "memory_processor"
PROCESSOR_VERSION = "1.0"
FINAL_STATUSES = {"done", "skipped"}

# Only this known implementation accepts the private, call-local Raw view.
# Overrides and wrappers retain the original processor interface.
_RAW_VIEW_PROCESS_EVENT = MemoryProcessor.process_event


class EventProcessingCoordinator:
    """SQLite-serialized processing for one shared event-processing key.

    Concurrent coordinators sharing a SQLite database serialize read/claim,
    Memory effects and commit using BEGIN IMMEDIATE. Terminal status cannot
    be overwritten by a late failure. This does not cover concurrent
    writers to the separate raw EventLog.
    """

    def __init__(
        self,
        *,
        memory_store,
        memory_processor,
        event_log,
        trace=None,
        fault_hook=None,
        processor_name=PROCESSOR_NAME,
        processor_version=PROCESSOR_VERSION,
    ):
        self.memory_store = memory_store
        self.memory_processor = memory_processor
        self.event_log = event_log
        self.trace = trace
        self.fault_hook = fault_hook
        self.processor_name = processor_name
        self.processor_version = processor_version

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    @staticmethod
    def _event_from_record(record):
        return Event(
            record["type"],
            record["payload"],
            source=record["source"],
            session_id=record["session_id"],
            references=record["references"],
            event_id=record["id"],
            timestamp=record["timestamp"],
        )

    @staticmethod
    def _row_to_record(row):
        if row is None:
            return None
        return {
            "event_id": row["event_id"],
            "processor": row["processor"],
            "processor_version": row["processor_version"],
            "status": row["status"],
            "attempts": row["attempts"],
            "started_at": row["started_at"],
            "finished_at": row["finished_at"],
            "last_error": row["last_error"],
        }

    def get(self, event_id):
        with self.memory_store.transaction() as connection:
            row = connection.execute(
                """
                SELECT * FROM event_processing
                WHERE event_id = ? AND processor = ? AND processor_version = ?
                """,
                (event_id, self.processor_name, self.processor_version),
            ).fetchone()
        return self._row_to_record(row)

    def list_records(self):
        with self.memory_store.transaction() as connection:
            rows = connection.execute(
                """
                SELECT * FROM event_processing
                WHERE processor = ? AND processor_version = ?
                ORDER BY rowid
                """,
                (self.processor_name, self.processor_version),
            ).fetchall()
        return [self._row_to_record(row) for row in rows]

    def finalized_count(self):
        with self.memory_store.transaction() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM event_processing
                WHERE processor = ? AND processor_version = ?
                  AND status IN ('done', 'skipped')
                """,
                (self.processor_name, self.processor_version),
            ).fetchone()
        return row["count"]

    def process(self, event):
        if not isinstance(event, Event):
            raise ValueError("EventProcessingCoordinator requires an Event")
        raw_view = self._require_raw_event(event)

        # Claim, inspect status, apply Memory effects and finalize under one
        # SQLite write lock. Competing coordinator instances serialize here.
        attempt = None
        started_at = None
        replay_status = None
        result = None
        try:
            with self.memory_store.transaction(immediate=True) as connection:
                previous = connection.execute(
                    """
                    SELECT status, attempts FROM event_processing
                    WHERE event_id = ? AND processor = ? AND processor_version = ?
                    """,
                    (event.event_id, self.processor_name, self.processor_version),
                ).fetchone()
                if previous is not None and previous["status"] in FINAL_STATUSES:
                    replay_status = previous["status"]
                else:
                    attempt = 1 if previous is None else previous["attempts"] + 1
                    started_at = self._now()
                    connection.execute(
                        """
                        INSERT INTO event_processing(
                            event_id, processor, processor_version, status,
                            attempts, started_at, finished_at, last_error
                        ) VALUES (?, ?, ?, 'processing', ?, ?, NULL, NULL)
                        ON CONFLICT(event_id, processor, processor_version)
                        DO UPDATE SET
                            status = 'processing',
                            attempts = excluded.attempts,
                            started_at = excluded.started_at,
                            finished_at = NULL,
                            last_error = NULL
                        """,
                        (
                            event.event_id, self.processor_name,
                            self.processor_version, attempt, started_at,
                        ),
                    )

                    process_event = self.memory_processor.process_event
                    options = {"connection": connection, "trace_result": False}
                    if getattr(process_event, "__func__", None) is _RAW_VIEW_PROCESS_EVENT:
                        options["_raw_view"] = raw_view
                    result = process_event(event, **options)
                    if self.fault_hook is not None:
                        self.fault_hook(event, result, connection)
                    final_status = (
                        "skipped" if result["action"] == "skip" else "done"
                    )
                    connection.execute(
                        """
                        UPDATE event_processing
                        SET status = ?, finished_at = ?, last_error = NULL
                        WHERE event_id = ? AND processor = ? AND processor_version = ?
                        """,
                        (
                            final_status, self._now(), event.event_id,
                            self.processor_name, self.processor_version,
                        ),
                    )
        except Exception as error:
            # Lock acquisition failure did not start a processing attempt.
            if attempt is not None:
                self._record_failure(event.event_id, attempt, started_at, error)
            self._trace(
                "event_processing: failed "
                f"event={event.event_id} attempt={attempt} error={error}"
            )
            raise

        if replay_status is not None:
            return self._replay_result(event, replay_status)
        self.memory_processor._trace_result(result)
        return result

    def recover(self):
        """Adopt legacy Events, retry unfinished work and surface missing raw Events."""
        records = self.event_log.load_events()
        events = {
            record["id"]: self._event_from_record(record)
            for record in records
        }
        # Fail closed before adopting or replaying any work. A finalized
        # SQLite ledger entry must not silently outlive its raw evidence.
        self._require_finalized_raw_events(set(events))
        # F-03: an old/corrupted database may already have lost a Memory
        # projection while retaining done. Never reinterpret that state as
        # successful recovery or silently replay finalized side effects.
        self._require_finalized_memory_sources()
        adopted = self._bootstrap_missing(events)

        with self.memory_store.transaction() as connection:
            rows = connection.execute(
                """
                SELECT * FROM event_processing
                WHERE processor = ? AND processor_version = ?
                  AND status IN ('pending', 'processing', 'failed')
                ORDER BY rowid
                """,
                (self.processor_name, self.processor_version),
            ).fetchall()

        recovered = []
        for row in rows:
            event_id = row["event_id"]
            event = events.get(event_id)
            if event is None:
                error = ValueError(
                    f"Missing raw event {event_id} for event_processing recovery"
                )
                self._record_failure(
                    event_id,
                    row["attempts"] + 1,
                    self._now(),
                    error,
                )
                raise error
            recovered.append(self.process(event))

        if adopted or recovered:
            self._trace(
                "event_processing: recovery "
                f"adopted={adopted} retried={len(recovered)} "
                f"finalized={self.finalized_count()}"
            )

        return {
            "adopted": adopted,
            "retried": len(recovered),
            "finalized": self.finalized_count(),
        }

    def _require_finalized_raw_events(self, raw_event_ids):
        """Detect lost sources for previously finalized processing.

        This checks the current processor/version ledger. Recovery has already
        read and validated the complete Raw EventLog. Do not mutate SQLite or
        the source file on mismatch: the operator must investigate the loss.
        """
        with self.memory_store.transaction() as connection:
            rows = connection.execute(
                """
                SELECT event_id FROM event_processing
                WHERE processor = ? AND processor_version = ?
                  AND status IN ('done', 'skipped')
                ORDER BY event_id
                """,
                (self.processor_name, self.processor_version),
            ).fetchall()

        missing = [
            row["event_id"]
            for row in rows
            if row["event_id"] not in raw_event_ids
        ]
        if missing:
            sample = ", ".join(missing[:3])
            remainder = (
                f" (+{len(missing) - 3} more)" if len(missing) > 3 else ""
            )
            raise ValueError(
                "Missing finalized raw event(s) for "
                f"{self.processor_name} {self.processor_version}: "
                f"{sample}{remainder}; recovery refused"
            )

    @staticmethod
    def _durable_memory_sources(connection, event_id):
        """Resolve an Event's *existing* Memory owners, never orphan IDs.

        A historically damaged database may retain memory_sources rows after
        its Memory owner was deleted with SQLite foreign keys disabled. A
        dangling mapping is not a recoverable projection. Refuse even when
        another valid owner exists, rather than silently hiding corruption.
        """
        rows = connection.execute(
            """
            SELECT ms.memory_id, m.public_id AS owner_id
            FROM memory_sources AS ms
            LEFT JOIN memories AS m ON m.public_id = ms.memory_id
            WHERE ms.event_id = ?
            ORDER BY ms.rowid
            """,
            (event_id,),
        ).fetchall()
        orphaned = [row["memory_id"] for row in rows if row["owner_id"] is None]
        if orphaned:
            raise ValueError(
                "Memory source owner missing for Event "
                f"{event_id}: {', '.join(orphaned[:3])}; recovery/replay refused"
            )
        return [row["memory_id"] for row in rows]

    def _require_finalized_memory_sources(self):
        """Reject finalized done Events without existing Memory owners.

        This is a read-only recovery preflight. Both absent mapping rows
        and present-but-orphaned mappings are corruption. Skipped Events
        intentionally need no Memory. No replay, repair or ledger changes.
        """
        with self.memory_store.transaction() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT ep.event_id
                FROM event_processing AS ep
                LEFT JOIN memory_sources AS ms ON ms.event_id = ep.event_id
                LEFT JOIN memories AS m ON m.public_id = ms.memory_id
                WHERE ep.processor = ? AND ep.processor_version = ?
                  AND ep.status = 'done'
                  AND (
                    ms.memory_id IS NULL OR m.public_id IS NULL
                  )
                ORDER BY ep.event_id
                """,
                (self.processor_name, self.processor_version),
            ).fetchall()
        if rows:
            ids = [row["event_id"] for row in rows]
            sample = ", ".join(ids[:3])
            remainder = (
                f" (+{len(ids) - 3} more)" if len(ids) > 3 else ""
            )
            raise ValueError(
                "Finalized Event processing missing Memory source owner(s) for "
                f"{self.processor_name} {self.processor_version}: "
                f"{sample}{remainder}; recovery refused"
            )

    def _require_raw_event(self, event):
        expected = event.to_dict()
        digest = sha256()
        records = self.event_log.load_events(_digest=digest)
        for record in records:
            if record["id"] != event.event_id:
                continue
            if record != expected:
                raise ValueError(
                    f"Raw event {event.event_id} does not match processing Event"
                )
            return _ValidatedRawRead(self.event_log, records, digest.digest())
        raise ValueError(
            f"Raw event {event.event_id} must be written before processing"
        )

    def _bootstrap_missing(self, events):
        adopted = 0
        now = self._now()

        with self.memory_store.transaction(immediate=True) as connection:
            existing = {
                row["event_id"]
                for row in connection.execute(
                    """
                    SELECT event_id FROM event_processing
                    WHERE processor = ? AND processor_version = ?
                    """,
                    (self.processor_name, self.processor_version),
                ).fetchall()
            }

            for event_id, event in events.items():
                if event_id in existing:
                    continue

                # R6.4: legacy adoption is finalization, not a license
                # to adopt an orphan mapping after a damaged SQL deletion.
                sources = self._durable_memory_sources(connection, event_id)
                selected, _, _ = self.memory_processor._select(event)

                if sources:
                    status = "done"
                    finished_at = now
                elif not selected:
                    status = "skipped"
                    finished_at = now
                else:
                    status = "pending"
                    finished_at = None

                connection.execute(
                    """
                    INSERT INTO event_processing(
                        event_id, processor, processor_version, status,
                        attempts, started_at, finished_at, last_error
                    ) VALUES (?, ?, ?, ?, 0, NULL, ?, NULL)
                    """,
                    (
                        event_id,
                        self.processor_name,
                        self.processor_version,
                        status,
                        finished_at,
                    ),
                )
                adopted += 1

        return adopted

    def _record_failure(self, event_id, attempt, started_at, error):
        with self.memory_store.transaction(immediate=True) as connection:
            connection.execute(
                """
                INSERT INTO event_processing(
                    event_id, processor, processor_version, status,
                    attempts, started_at, finished_at, last_error
                ) VALUES (?, ?, ?, 'failed', ?, ?, ?, ?)
                ON CONFLICT(event_id, processor, processor_version)
                DO UPDATE SET
                    status = 'failed',
                    attempts = excluded.attempts,
                    started_at = excluded.started_at,
                    finished_at = excluded.finished_at,
                    last_error = excluded.last_error
                WHERE event_processing.status NOT IN ('done', 'skipped')
                  AND event_processing.attempts <= excluded.attempts
                """,
                (
                    event_id,
                    self.processor_name,
                    self.processor_version,
                    attempt,
                    started_at,
                    self._now(),
                    str(error),
                ),
            )

    def _replay_result(self, event, status):
        if status == "skipped":
            return self.memory_processor._result(
                event,
                action="skip",
                reasons=["event_processing:already_skipped"],
            )

        with self.memory_store.transaction() as connection:
            sources = self._durable_memory_sources(
                connection, event.event_id,
            )

        if not sources:
            raise ValueError(
                "Finalized Event processing missing Memory source for "
                f"{event.event_id}; replay refused"
            )
        return self.memory_processor._result(
            event,
            action="already_done",
            memory_id=sources[0],
            reasons=["event_processing:already_done"],
        )

    def _trace(self, message):
        if self.trace is not None:
            self.trace.record(message)
