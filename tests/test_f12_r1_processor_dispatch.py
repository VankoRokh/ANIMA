"""Preserve polymorphic processors without leaking private Raw context."""
import pytest

from anima.memory.processor import MemoryProcessor
from labs.v02_h5_scaling_diagnostics import synthetic_event
from tests.test_event_processing import build_stack, user_event, EVENT_1


class LegacyProcessor(MemoryProcessor):
    def process_event(self, event, *, connection=None, trace_result=True):
        return super().process_event(
            event, connection=connection, trace_result=trace_result,
        )


def test_legacy_override_keeps_memory_and_finalized_replay(tmp_path):
    store, log, links, _, coordinator = build_stack(tmp_path)
    coordinator.memory_processor = LegacyProcessor(
        memory_store=store, event_log=log, link_store=links,
    )
    event = user_event(EVENT_1, "sensorA: stable source")
    log.write(event)
    assert coordinator.process(event)["action"] == "create"
    assert coordinator.process(event)["action"] == "already_done"
    assert store.count() == 1
    assert coordinator.get(event.event_id)["attempts"] == 1


@pytest.mark.parametrize("location", ["instance", "class"])
def test_legacy_wrapper_called_once_without_private_keyword(tmp_path, monkeypatch, location):
    store, log, _, processor, coordinator = build_stack(tmp_path)
    original = MemoryProcessor.process_event
    calls = []

    def legacy(self, event, *, connection=None, trace_result=True):
        calls.append((event.event_id, trace_result))
        return original(self, event, connection=connection, trace_result=trace_result)

    if location == "class":
        monkeypatch.setattr(MemoryProcessor, "process_event", legacy)
    else:
        monkeypatch.setattr(processor, "process_event", legacy.__get__(processor))
    event = user_event(EVENT_1, "sensorA: stable source")
    log.write(event)
    assert coordinator.process(event)["action"] == "create"
    assert calls == [(event.event_id, False)]
    assert store.count() == 1


def test_inherited_base_keeps_raw_materialization_bound(tmp_path, monkeypatch):
    class Inherited(MemoryProcessor):
        pass

    store, log, links, _, coordinator = build_stack(tmp_path)
    coordinator.memory_processor = Inherited(
        memory_store=store, event_log=log, link_store=links,
    )
    original, calls = log.load_events, []

    def observe(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(log, "load_events", observe)
    for i in range(1, 17):
        event = synthetic_event(i, 1)
        log.write(event)
        coordinator.process(event)
    assert len(calls) == 17
    assert coordinator.finalized_count() == 16


def test_handler_typeerror_after_effect_is_not_retried_and_rolls_back(tmp_path, monkeypatch):
    store, log, _, processor, coordinator = build_stack(tmp_path)
    original, calls = processor.process_event, []

    def fail_after_effect(event, *, connection=None, trace_result=True):
        calls.append(event.event_id)
        original(event, connection=connection, trace_result=trace_result)
        assert connection.execute("SELECT COUNT(*) FROM memories").fetchone()[0] == 1
        raise TypeError("processor failure after effect")

    monkeypatch.setattr(processor, "process_event", fail_after_effect)
    event = user_event(EVENT_1, "sensorA: stable source")
    log.write(event)
    with pytest.raises(TypeError, match="processor failure after effect"):
        coordinator.process(event)
    assert calls == [event.event_id]
    assert store.count() == 0
    assert coordinator.get(event.event_id)["status"] == "failed"
    monkeypatch.setattr(processor, "process_event", original)
    assert coordinator.process(event)["action"] == "create"
    assert coordinator.get(event.event_id)["attempts"] == 2


def test_unrelated_corruption_blocks_specialized_dispatch_before_claim(tmp_path, monkeypatch):
    store, log, _, processor, coordinator = build_stack(tmp_path)
    calls = []

    def unexpected(event, *, connection=None, trace_result=True):
        calls.append(event)
        raise AssertionError("guard must reject before processor dispatch")

    monkeypatch.setattr(processor, "process_event", unexpected)
    event = user_event(EVENT_1, "sensorA: stable source")
    log.write(event)
    with log.log_file.open("ab") as f:
        f.write(b"{bad unrelated row}\n")
    with pytest.raises(ValueError, match="malformed JSON"):
        coordinator.process(event)
    assert calls == []
    assert store.count() == 0
    assert coordinator.get(event.event_id) is None
