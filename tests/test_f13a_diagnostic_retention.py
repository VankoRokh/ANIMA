"""Independent oracles for bounded diagnostic samples and clear epochs."""
from types import SimpleNamespace

import pytest

from anima.diagnostics.trace import DiagnosticTrace
from anima.diagnostics.metrics import DiagnosticMetrics
from anima.diagnostics import metrics as metrics_module
from anima.diagnostics.unified_trace import UnifiedTrace, UnifiedTraceStore
from tests.harness import AnimaTestHarness


@pytest.mark.parametrize('count', [0, 1, 128, 511, 512, 513, 2048, 5120, 51200])
@pytest.mark.parametrize('kind', ['trace', 'metrics'])
def test_exact_tail_counters_coverage_copies_clear_and_refill(count, kind, monkeypatch):
    value = DiagnosticTrace() if kind == 'trace' else DiagnosticMetrics()
    # Deterministic timing oracle; do not patch the shared process time module.
    clock = iter(range(count * 2 + 100))
    monkeypatch.setattr(metrics_module, 'time', SimpleNamespace(perf_counter=lambda: next(clock)))

    def add(i):
        if kind == 'trace':
            value.record(f'record-{i}')
        else:
            assert value.measure(f'record-{i}', lambda: i) == i

    def entries():
        return value.entries() if kind == 'trace' else value.timings()

    field = 'message' if kind == 'trace' else 'name'
    for i in range(count):
        add(i)
    expected = [f'record-{i}' for i in range(max(0, count-512), count)]
    assert [r[field] for r in entries()] == expected
    info = value.retention()
    assert info == dict(limit=512, epoch=0, total_registered=count,
                        retained=min(512, count), evicted=max(0, count-512),
                        first_sequence=max(1, count-511) if count else None,
                        last_sequence=count if count else None,
                        scope='since_clear', sample_scope='retained_window')
    if kind == 'metrics':
        assert all(r['duration_seconds'] == 1 for r in entries())
        snapshot = value.snapshot()
        snapshot['retention']['total_registered'] = -1
        snapshot['timings'].clear()
        assert value.retention() == info and len(entries()) == min(count, 512)
    copy = entries()
    if copy:
        copy[0][field] = 'mutated'
        copy.clear()
    info['retained'] = -1
    assert [r[field] for r in entries()] == expected
    value.clear()
    assert entries() == []
    assert value.retention() == dict(limit=512, epoch=1, total_registered=0,
                                    retained=0, evicted=0, first_sequence=None,
                                    last_sequence=None, scope='since_clear', sample_scope='retained_window')
    for i in range(3):
        add(i)
    assert [r[field] for r in entries()] == ['record-0', 'record-1', 'record-2']
    assert value.retention()['total_registered'] == 3
    value.clear()
    assert value.retention()['epoch'] == 2


def test_rejections_and_operation_errors_do_not_count_as_successful_timings():
    trace, metrics = DiagnosticTrace(), DiagnosticMetrics()
    for bad in [None, 123, '', '  ']:
        with pytest.raises(ValueError):
            trace.record(bad)
        with pytest.raises(ValueError):
            metrics.measure(bad, lambda: None)
    with pytest.raises(ValueError):
        metrics.measure('valid', None)
    error = RuntimeError('measured failure')

    def fail():
        raise error

    with pytest.raises(RuntimeError) as caught:
        metrics.measure('failed', fail)
    assert caught.value is error
    assert metrics.retention()['total_registered'] == 0 and metrics.timings() == []
    assert trace.retention()['total_registered'] == 0
    # A completed operation is registered in the epoch at append time.
    metrics.measure('clear-inside', metrics.clear)
    assert metrics.retention()['epoch'] == 1
    assert metrics.retention()['total_registered'] == 1


def test_large_messages_names_not_truncated_and_no_byte_cap_claim():
    trace, metrics = DiagnosticTrace(), DiagnosticMetrics()
    text = 'Ж' * 1024 * 1024
    trace.record(text)
    metrics.measure(text, lambda: None)
    assert trace.entries()[0]['message'] == text
    assert metrics.timings()[0]['name'] == text
    assert trace.retention()['retained'] == metrics.retention()['retained'] == 1


def test_runtime_metadata_and_legacy_overrides_without_new_arguments(tmp_path):
    harness = AnimaTestHarness(tmp_path)
    harness.runtime.wake()
    for i in range(600):
        harness.trace.record(str(i))
    snap = harness.runtime.snapshot()['diagnostics']
    assert len(snap['trace']) == 512
    assert snap['trace_retention']['evicted'] > 0
    snap['trace'][0]['message'] = 'mutated'
    assert harness.trace.entries()[0]['message'] != 'mutated'

    class LegacyTrace(DiagnosticTrace):
        def record(self, message):
            super().record(message)

        def entries(self):
            return [{'timestamp': 'legacy', 'message': 'custom view'}]

    class LegacyMetrics(DiagnosticMetrics):
        def measure(self, name, operation):
            return super().measure(name, operation)

        def timings(self):
            return [{'name': 'legacy sample', 'duration_seconds': 2}]

    harness.runtime.trace = LegacyTrace()
    harness.runtime.metrics = LegacyMetrics()
    assert harness.runtime.snapshot()['diagnostics']['trace_retention'] is None
    assert harness.runtime.snapshot()['diagnostics']['metrics']['retention'] is None
    assert harness.runtime.metrics.measure('x', lambda: 7) == 7
    harness.runtime.trace.entries = lambda: []
    assert harness.runtime.snapshot()['diagnostics']['trace_retention'] is None


def test_unified_trace_retention_clear_does_not_remove_persistent_events(tmp_path):
    store = UnifiedTraceStore(tmp_path/'trace.db')
    trace = UnifiedTrace(store)
    from uuid import uuid4
    task_id = 'task_' + str(uuid4())
    trace_id = trace.resume_or_begin(task_id=task_id)
    with trace.bind(trace_id):
        trace.record('first: persistent source')
    for i in range(600):
        trace.record(f'RAM only: {i}')
    assert trace.retention()['evicted'] == 89
    assert store.list_events(trace_id)[0].message == 'first: persistent source'
    trace.clear()
    assert len(store.list_events(trace_id)) == 1
    with trace.bind(trace_id):
        trace.record('second: retained')
    assert len(store.list_events(trace_id)) == 2
    # Preserve established append-before-persistent-validation ordering.
    with pytest.raises(RuntimeError, match='requires a bound trace'):
        trace.record_event(component='x', event='x', message='unbound RAM append')
    assert trace.retention()['total_registered'] == 2
    assert len(store.list_events(trace_id)) == 2


def test_existing_benchmark_export_reports_trace_coverage(monkeypatch):
    from tests.test_stage5_benchmark_v2 import run
    rows = run(monkeypatch)
    assert len(rows) == 8
    for row in rows:
        info = row['trace_retention']
        assert info['total_registered'] == info['retained'] == len(row['trace'])
        assert info['evicted'] == 0 and info['epoch'] == 0
        assert info['limit'] == 512
