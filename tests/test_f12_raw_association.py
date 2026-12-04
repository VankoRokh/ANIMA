"""Call-local Raw reuse preserves complete sources and failure boundaries."""
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
from uuid import UUID

import pytest

from anima.memory import event_log as log_module
from anima.memory import processor as processor_module
from anima.memory import link_store as links_module
from anima.memory.event_log import EventLog, _ValidatedRawRead
from anima.memory.processor import MemoryProcessor
from labs.v02_h5_scaling_diagnostics import synthetic_event
from tests.test_event_processing import build_stack, user_event, EVENT_1, EVENT_2


class LegacySelection(MemoryProcessor):
    # Existing private extension signature remains usable under Coordinator.
    def _best_candidate(self, event, text, entity_ids):
        return super()._best_candidate(event, text, entity_ids)


def normalized_state(store):
    out = {}
    with store.transaction() as c:
        for table in ("memories", "memory_sources", "relations", "event_processing"):
            rows = [dict(r) for r in c.execute(f"SELECT * FROM {table} ORDER BY rowid")]
            if table == "event_processing":
                for row in rows:
                    row.pop("started_at", None)
                    row.pop("finished_at", None)
            out[table] = rows
    return out


@pytest.mark.parametrize("streams", [1, 8])
def test_identical_actions_content_candidates_links_and_ledger(tmp_path, monkeypatch, streams):
    outcomes = []
    for mode in ("legacy", "reuse"):
        rng = Random(131)
        new_id = lambda: UUID(int=rng.getrandbits(128), version=4)
        monkeypatch.setattr(processor_module, "uuid4", new_id)
        monkeypatch.setattr(links_module, "uuid4", new_id)
        store, log, links, proc, coordinator = build_stack(tmp_path / mode)
        if mode == "legacy":
            coordinator.memory_processor = LegacySelection(
                memory_store=store, event_log=log, link_store=links,
            )
        decisions = []
        for i in range(1, 25):
            event = synthetic_event(i, streams)
            log.write(event)
            decisions.append(coordinator.process(event))
        # Replay must preserve both rows and original attempt count.
        replay = coordinator.process(event)
        assert replay["action"] == "already_done"
        assert coordinator.get(event.event_id)["attempts"] == 1
        outcomes.append((decisions, normalized_state(store), log.log_file.read_bytes()))
    assert outcomes[0] == outcomes[1]


def test_one_guard_load_per_event_and_byte_verification_is_disclosed(tmp_path, monkeypatch):
    store, log, _, proc, coordinator = build_stack(tmp_path)
    load = log.load_events
    hash_source = log_module._hash_raw_source
    calls, hashed = [], []

    def observe_load(*args, **kwargs):
        calls.append(log.log_file.stat().st_size if log.log_file.exists() else 0)
        return load(*args, **kwargs)

    def observe_hash(path):
        hashed.append(path.stat().st_size)
        return hash_source(path)

    monkeypatch.setattr(log, "load_events", observe_load)
    monkeypatch.setattr(log_module, "_hash_raw_source", observe_hash)
    for i in range(1, 17):
        event = synthetic_event(i, 1)
        log.write(event)
        coordinator.process(event)
    assert len(calls) == 17 and calls[0] == 0
    assert len(hashed) == 15
    assert sum(hashed) == sum(calls[2:])
    assert not any("raw_view" in key for key in vars(proc) | vars(coordinator))
    assert coordinator.finalized_count() == 16


def test_guard_still_rejects_bad_unrelated_row_before_claim(tmp_path):
    store, log, _, _, coordinator = build_stack(tmp_path)
    event = user_event(EVENT_1, "sensorA: stable source")
    log.write(event)
    with log.log_file.open("ab") as f:
        f.write(b"{unrelated broken row}\n")
    before = log.log_file.read_bytes()
    with pytest.raises(ValueError, match="malformed JSON"):
        coordinator.process(event)
    assert coordinator.get(event.event_id) is None and store.count() == 0
    assert log.log_file.read_bytes() == before


@pytest.mark.parametrize("mode", ["legacy", "reuse"])
@pytest.mark.parametrize("change", ["middle", "append", "duplicate", "torn", "unrelated", "delete"])
def test_change_between_guard_and_association_uses_live_source(
    tmp_path, monkeypatch, mode, change,
):
    store, log, links, proc, coordinator = build_stack(tmp_path)
    if mode == "legacy":
        proc = coordinator.memory_processor = LegacySelection(
            memory_store=store, event_log=log, link_store=links,
        )
    first = user_event(EVENT_1, "sensorA: stable source")
    current = user_event(EVENT_2, "sensorA: stable source")
    log.write(first)
    coordinator.process(first)
    log.write(current)
    original = log.log_file.read_bytes()
    select = proc._candidate_memories
    used = []

    def select_then_change(text):
        candidates = select(text)
        if not used:
            used.append(True)
            stat = log.log_file.stat()
            if change == "middle":
                # Same size and restored mtime: metadata is not the authority.
                log.log_file.write_bytes(original.replace(b"sensorA", b"sensorB", 1))
                os.utime(log.log_file, ns=(stat.st_atime_ns, stat.st_mtime_ns))
            elif change == "append":
                log.write(synthetic_event(99, 1))
            elif change == "duplicate":
                with log.log_file.open("ab") as f:
                    f.write(original.splitlines(keepends=True)[0])
            elif change == "torn":
                with log.log_file.open("ab") as f:
                    f.write(b"{}")
            elif change == "unrelated":
                with log.log_file.open("ab") as f:
                    f.write(b"{bad other event}\n")
            else:
                log.log_file.unlink()
        return candidates

    monkeypatch.setattr(proc, "_candidate_memories", select_then_change)
    if change in ("middle", "append"):
        result = coordinator.process(current)
        assert result["action"] == ("create" if change == "middle" else "update")
        assert coordinator.get(current.event_id)["status"] == "done"
    else:
        error = {
            "duplicate": "duplicate event id",
            "torn": "unterminated JSONL",
            "unrelated": "malformed JSON",
            "delete": "Missing source event",
        }[change]
        with pytest.raises(ValueError, match=error):
            coordinator.process(current)
        assert store.count() == 1
        assert coordinator.get(current.event_id)["status"] == "failed"
        # Explicit repair of disposable test input, then retry with a fresh view.
        log.log_file.write_bytes(original)
        assert coordinator.process(current)["action"] == "update"
        assert coordinator.get(current.event_id)["attempts"] == 2


def test_digest_binds_exact_utf8_crlf_and_blank_lines(tmp_path):
    log = EventLog(tmp_path / "events.jsonl")
    event = user_event(EVENT_1, "Датчик: температура")
    raw = b"\r\n" + json.dumps(event.to_dict(), ensure_ascii=False).encode() + b"\r\n\n"
    log.log_file.write_bytes(raw)
    digest = sha256()
    records = log.load_events(_digest=digest)
    assert digest.digest() == sha256(raw).digest()
    view = _ValidatedRawRead(log, records, digest.digest())
    assert view.for_association(log)[event.event_id] == event.to_dict()
    assert view.for_association(EventLog(log.log_file)) is None
    # Even a semantic no-op byte change invalidates reuse, not the source data.
    log.log_file.write_bytes(raw + b"\n")
    assert view.for_association(log) is None
    assert log.load_events() == records


def test_direct_processor_keeps_legacy_read_route(tmp_path, monkeypatch):
    store, log, _, proc, _ = build_stack(tmp_path)
    for event_id in (EVENT_1, EVENT_2):
        event = user_event(event_id, "sensorA: stable source")
        log.write(event)
        if event_id == EVENT_1:
            proc.process_event(event)
    def no_reuse(_path):
        raise AssertionError("Standalone processing must not borrow a guard view")
    monkeypatch.setattr(log_module, "_hash_raw_source", no_reuse)
    assert proc.process_event(event)["action"] == "update"
