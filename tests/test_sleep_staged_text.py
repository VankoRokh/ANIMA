"""C0 semantic, recovery and fail-closed contracts; no performance assertions."""
import hashlib
import json
import sqlite3
from uuid import uuid4

import pytest

from anima.sleep.contracts import SourceRef, SourceRegistry, WorkItem
from anima.sleep.derived import DerivedResultRepository
from anima.sleep.execution import SleepChunkExecutor
from anima.sleep.processors import ProcessorRegistry
from anima.sleep.recovery import (
    CognitiveEffectStore, RecoveryOperationRepository, SleepRecoveryCoordinator,
    stable_operation_key,
)
from anima.memory.memory_store import MemoryStore
from anima.sleep.staged_text import (
    BATCH_CODEC, CHECKPOINT_CODEC, StagedTextConsolidationProcessor,
    build_staged_text_executor, canonical_bytes,
)
from anima.sleep.store import SCHEMA_VERSION, SleepStore
from anima.sleep.text_consolidation import DeterministicTextConsolidationProcessor as Text


SOURCE = SourceRef('event', 'ev_00000000-0000-4000-8000-000000000001')


def fixture(path, *, staged=True, max_items=2, max_chars=256, store_type=SleepStore):
    store = store_type(path / 'sleep.db')
    sources = SourceRegistry().register('event', lambda sid: sid == SOURCE.source_id)
    job = store.create_job()
    item = store.create_work_item(WorkItem.create(
        job_id=job['id'], source_ref=SOURCE, processor='deterministic-text', processor_version='1',
    ), source_registry=sources)
    executor = assemble(store, sources, staged=staged, max_items=max_items, max_chars=max_chars)
    return store, item, sources, executor


def assemble(store, sources, *, staged=True, max_items=2, max_chars=256):
    if staged:
        return build_staged_text_executor(sleep_store=store, source_registry=sources,
                                         max_items=max_items, max_chars=max_chars)
    return SleepChunkExecutor(sleep_store=store, source_registry=sources,
        processor_registry=ProcessorRegistry().register(Text(max_items=max_items, max_chars=max_chars)))


def chunks(n=4):
    entries = [('b', '  repeated  text '), ('a', 'z' * 300), ('b', 'repeated text'),
               ('A', 'ß'), ('a', 'ss'), ('a', ''), ('a', 'Z'), ('a', 'z')]
    return [{'source': SOURCE.to_dict(), 'fragments': [{'group': g, 'text': t}]}
            for g, t in (entries * ((n + 7) // 8))[:n]]


def recovery(store, path):
    operations = RecoveryOperationRepository(store)
    return SleepRecoveryCoordinator(operations=operations,
                                   effects=CognitiveEffectStore(MemoryStore(path / 'memory.db')))


@pytest.mark.parametrize('n', [0, 1, 4, 16])
@pytest.mark.parametrize('limits', [(2, 256), (0, 256), (2, 0)])
def test_exact_semantics_history_and_effect_identity(tmp_path, n, limits):
    outputs = []
    for staged in (False, True):
        store, item, sources, executor = fixture(tmp_path / str(staged), staged=staged,
                                               max_items=limits[0], max_chars=limits[1])
        data = chunks(n)
        for i in range(n):
            outcome = executor.run(item.public_id, data, interrupt_after_new_chunks=1)
            assert outcome.processed_chunks == 1
            assert outcome.resumed_from_sequence == i
            store = SleepStore(store.database_file)
            executor = assemble(store, sources, staged=staged,
                                max_items=limits[0], max_chars=limits[1])
        outcome = executor.run(item.public_id, data)
        assert outcome.processed_chunks == 0
        result = outcome.final_result
        rows = store.list_checkpoints(item.public_id)
        assert len(rows) == n
        assert [s['checkpoint_ref'] for s in result.transformation_history[:-1]] == [r['id'] for r in rows]
        assert [s['sequence'] for s in result.transformation_history[:-1]] == list(range(n))
        assert result.processor_version == '1' and result.authority == 'derived'
        assert result.source_refs == (SOURCE,)
        if staged:
            assert all(r['checkpoint']['codec'] == CHECKPOINT_CODEC and
                       r['local_result']['codec'] == BATCH_CODEC for r in rows)
            assert all('fragments' not in r['checkpoint'] for r in rows)
            assert sum(len(r['local_result']['fragments']) for r in rows) == sum(
                bool(' '.join(x['fragments'][0]['text'].split())) for x in data)
        outputs.append((result.output, stable_operation_key(result)))
        with pytest.raises(ValueError, match='Cannot begin'):
            executor.run(item.public_id, data)
    assert outputs[0] == outputs[1]


def test_legacy_continuation_obeys_persisted_format(tmp_path):
    store, item, sources, executor = fixture(tmp_path, staged=False)
    data = chunks(4)
    executor.run(item.public_id, data, interrupt_after_new_chunks=1)
    before = store.get_latest_checkpoint(item.public_id)
    result = assemble(store, sources).run(item.public_id, data).final_result
    assert all(set(r['checkpoint']) == {'fragments', 'input_fragments', 'dropped_empty'}
               for r in store.list_checkpoints(item.public_id))
    assert store.get_checkpoint(before['id']) == before
    oracle = Text(max_items=2, max_chars=256)
    state = oracle.initial_checkpoint(item)
    for chunk in data:
        state = oracle.process_chunk(item, chunk=chunk, checkpoint=state).checkpoint
    assert result.output == oracle.finalize(item, checkpoint=state).output
    assert SCHEMA_VERSION == 3


@pytest.mark.parametrize('action', ['process', 'finalize'])
def test_old_processor_refuses_new_checkpoint_before_effect(tmp_path, action):
    store, item, sources, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(1), interrupt_after_new_chunks=1)
    old = Text(max_items=2, max_chars=256)
    cp = store.get_latest_checkpoint(item.public_id)['checkpoint']
    with pytest.raises(ValueError, match='fields must be exactly'):
        if action == 'process':
            old.process_chunk(item, chunk=chunks(1)[0], checkpoint=cp)
        else:
            old.finalize(item, checkpoint=cp)
    assert DerivedResultRepository(store).get_by_work_item(item.public_id) is None


FAULTS = ['unknown', 'counter', 'counter_bool', 'digest', 'limits', 'source', 'work_item',
          'extra', 'sequence', 'batch_codec', 'batch_counter', 'batch_sequence', 'batch_source',
          'batch_missing', 'batch_extra', 'batch_text', 'batch_group', 'batch_work_item',
          'mixed', 'gap', 'duplicate_json', 'nan_json', 'malformed_json', 'missing_latest', 'ref']


@pytest.mark.parametrize('fault', FAULTS)
@pytest.mark.parametrize('phase', ['next', 'finalize'])
def test_corrupt_prefix_blocks_next_normalization_and_finalization(tmp_path, fault, phase, monkeypatch):
    store, item, sources, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(3), interrupt_after_new_chunks=2)
    rows = store.list_checkpoints(item.public_id)
    row = rows[0]
    cp, batch = row['checkpoint'], row['local_result']
    if fault == 'unknown': cp['codec'] = 'future'
    elif fault == 'counter': cp['input_fragments'] += 1
    elif fault == 'counter_bool': cp['accepted_fragments'] = True
    elif fault == 'digest': cp['batch_digest'] = '0' * 64
    elif fault == 'limits': cp['limits']['max_chars'] = 1
    elif fault == 'source': cp['source']['id'] = 'other'
    elif fault == 'work_item': cp['work_item_id'] = 'wi_' + str(uuid4())
    elif fault == 'extra': cp['extra'] = 1
    elif fault == 'sequence': cp['last_sequence'] = 99
    elif fault == 'batch_codec': batch['codec'] = 'future'
    elif fault == 'batch_counter': batch['accepted_fragments'] = 99
    elif fault == 'batch_sequence': batch['sequence'] = 1
    elif fault == 'batch_source': batch['source']['id'] = 'other'
    elif fault == 'batch_extra': batch['extra'] = 1
    elif fault == 'batch_text': batch['fragments'][0]['text'] = ' not normalized '
    elif fault == 'batch_group': batch['fragments'][0]['group'] = ' '
    elif fault == 'batch_work_item': batch['work_item_id'] = 'wi_' + str(uuid4())
    elif fault == 'mixed': cp = dict(fragments=[], input_fragments=0, dropped_empty=0)
    cp_json, batch_json = json.dumps(cp), json.dumps(batch)
    if fault == 'batch_missing': batch_json = None
    if fault == 'duplicate_json': batch_json = batch_json[:-1] + ',"sequence":0}'
    if fault == 'nan_json': batch_json = batch_json.replace('"sequence": 0', '"sequence": NaN')
    if fault == 'malformed_json': batch_json = '{'
    with sqlite3.connect(store.database_file) as connection:
        connection.execute('UPDATE work_item_checkpoints SET checkpoint_json=?, local_result_json=? WHERE public_id=?',
                           (cp_json, batch_json, row['id']))
        if fault == 'gap':
            connection.execute('DELETE FROM work_item_checkpoints WHERE public_id=?', (row['id'],))
        if fault == 'missing_latest':
            connection.execute('DELETE FROM work_item_checkpoints WHERE public_id=?', (rows[-1]['id'],))
        if fault == 'ref':
            connection.execute('UPDATE work_items SET checkpoint_ref=? WHERE public_id=?', (rows[0]['id'], item.public_id))
    processor = executor.processor_registry.resolve(item)
    calls = []
    original = processor.canonical.process_chunk
    def counted(*args, **kwargs):
        calls.append(True)
        return original(*args, **kwargs)
    monkeypatch.setattr(processor.canonical, 'process_chunk', counted)
    with pytest.raises(ValueError):
        executor.run(item.public_id, chunks(3 if phase == 'next' else 2))
    assert not calls
    assert DerivedResultRepository(store).get_by_work_item(item.public_id) is None


@pytest.mark.parametrize('stop', [1, 3, 4])
def test_reopen_after_committed_chunks_does_not_reprocess(tmp_path, stop):
    store, item, sources, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(4), interrupt_after_new_chunks=stop)
    store = SleepStore(store.database_file)
    executor = assemble(store, sources)
    result = executor.run(item.public_id, chunks(4))
    assert result.resumed_from_sequence == stop
    assert result.processed_chunks == 4 - stop
    assert len(store.list_checkpoints(item.public_id)) == 4


def test_commit_rollback_and_running_recovery(tmp_path):
    store, item, sources, executor = fixture(tmp_path)
    with sqlite3.connect(store.database_file) as c:
        c.execute("CREATE TRIGGER fail_ref BEFORE UPDATE OF checkpoint_ref ON work_items BEGIN SELECT RAISE(ABORT,'injected'); END")
    with pytest.raises(ValueError, match='injected'):
        executor.run(item.public_id, chunks(1))
    assert store.list_checkpoints(item.public_id) == []
    assert store.get_work_item(item.public_id).checkpoint_ref is None
    with sqlite3.connect(store.database_file) as c:
        c.execute('DROP TRIGGER fail_ref')
    assert recovery(store, tmp_path).recover_work_item(item.public_id).status == 'queued'
    assert executor.run(item.public_id, chunks(1)).processed_chunks == 1


def test_after_commit_before_ack_recovery_skips_chunk(tmp_path):
    class CrashStore(SleepStore):
        def commit_work_item_chunk(self, *args, **kwargs):
            super().commit_work_item_chunk(*args, **kwargs)
            raise RuntimeError('after commit')
    store, item, sources, executor = fixture(tmp_path, store_type=CrashStore)
    with pytest.raises(RuntimeError, match='after commit'):
        executor.run(item.public_id, chunks(1))
    reopened = SleepStore(store.database_file)
    assert recovery(reopened, tmp_path).recover_work_item(item.public_id).status == 'checkpointed'
    result = assemble(reopened, sources).run(item.public_id, chunks(1))
    assert result.processed_chunks == 0
    assert result.final_result.output['stats']['input_fragments'] == 1


def test_limits_missing_reader_and_wrong_store_fail_closed(tmp_path):
    store, item, sources, executor = fixture(tmp_path / 'right')
    executor.run(item.public_id, chunks(1), interrupt_after_new_chunks=1)
    with pytest.raises(ValueError, match='limits mismatch'):
        assemble(store, sources, max_chars=257).run(item.public_id, chunks(2))
    wrong = SleepStore(tmp_path / 'wrong' / 'sleep.db')
    processor = StagedTextConsolidationProcessor(sleep_store=wrong, max_items=2, max_chars=256)
    with pytest.raises(ValueError, match='missing from reader store'):
        processor.finalize(item, checkpoint=store.get_latest_checkpoint(item.public_id)['checkpoint'])
    with pytest.raises(ValueError, match='same SleepStore'):
        build_staged_text_executor(sleep_store=store, source_registry=sources,
                                  derived_results=DerivedResultRepository(wrong))
    with pytest.raises(ValueError, match='must be a SleepStore'):
        StagedTextConsolidationProcessor(sleep_store=None)


def test_codec_digest_has_independent_canonical_oracle(tmp_path):
    store, item, _, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(2), interrupt_after_new_chunks=2)
    rows = store.list_checkpoints(item.public_id)
    binding = dict(work_item_id=item.public_id, source=SOURCE.to_dict(),
                   limits=dict(max_items=2, max_chars=256))
    def frame(x):
        data = json.dumps(x, ensure_ascii=False, sort_keys=True, allow_nan=False,
                          separators=(',', ':')).encode('utf-8')
        return len(data).to_bytes(8, 'big') + data
    digest = hashlib.sha256(b'ANIMA-SLEEP-TEXT-C0\x00\x02' + frame(binding)).digest()
    for row in rows:
        digest = hashlib.sha256(b'ANIMA-SLEEP-TEXT-BATCH\x00\x02' + digest + frame(row['local_result'])).digest()
        assert row['checkpoint']['batch_digest'] == digest.hex()
    with store.checkpoint_read_snapshot(item.public_id) as (_, cursor):
        assert len(list(cursor)) == 2
        with pytest.raises(sqlite3.OperationalError, match='readonly'):
            cursor.connection.execute('DELETE FROM work_item_checkpoints')


def test_keyed_effect_repeat_and_crash_recovery_across_formats(tmp_path):
    store, item, sources, executor = fixture(tmp_path, staged=False)
    first = executor.run(item.public_id, chunks(4)).final_result
    recover = recovery(store, tmp_path)
    operation = recover.prepare_result(first)
    receipt = recover.effects.apply_once(operation)  # crash before ledger ack
    assert recover.recover_pending() == [receipt]
    assert recover.effects.count() == 1
    job = store.create_job()
    new = store.create_work_item(WorkItem.create(job_id=job['id'], source_ref=SOURCE,
        processor='deterministic-text', processor_version='1'), source_registry=sources)
    second = assemble(store, sources).run(new.public_id, chunks(4)).final_result
    assert second.output == first.output
    assert stable_operation_key(second) == operation.operation_key
    second_op, second_receipt = recover.publish_result(second)
    assert second_op.canonical_result_id == first.public_id
    assert second_receipt == receipt
    assert recover.effects.count() == 1
    job = store.create_job()
    changed = store.create_work_item(WorkItem.create(job_id=job['id'], source_ref=SOURCE,
        processor='deterministic-text', processor_version='1'), source_registry=sources)
    altered = [{'source': SOURCE.to_dict(), 'fragments': [{'group': 'new', 'text': 'changed'}]}]
    result = assemble(store, sources).run(changed.public_id, altered).final_result
    with pytest.raises(ValueError, match='different payload'):
        recover.prepare_result(result)
    assert recover.effects.count() == 1


def test_reader_metadata_and_rows_share_one_sqlite_snapshot(tmp_path):
    store, item, sources, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(2), interrupt_after_new_chunks=1)
    with sqlite3.connect(store.database_file) as c:
        c.execute('PRAGMA journal_mode=WAL')
    running = store.begin_work_item(item.public_id)
    previous = store.get_latest_checkpoint(item.public_id)
    next_result = executor.processor_registry.resolve(running).process_chunk(
        running, chunk=chunks(2)[1], checkpoint=previous['checkpoint'])
    with store.checkpoint_read_snapshot(item.public_id) as (observed, rows):
        store.commit_work_item_chunk(item.public_id, sequence=1,
                                     checkpoint=next_result.checkpoint, local_result=next_result.local_result)
        assert observed.checkpoint_ref == previous['id']
        assert [row['public_id'] for row in rows] == [previous['id']]
    assert store.get_latest_checkpoint(item.public_id)['sequence'] == 1


def test_explicit_runtime_integration_and_observability_without_llm(tmp_path):
    from anima.runtime import Runtime
    from anima.sleep.runtime_integration import SleepRuntimeIntegration
    from tests.harness import AnimaTestHarness
    store, item, sources, executor = fixture(tmp_path / 'sleep')
    harness = AnimaTestHarness(tmp_path / 'core')
    integration = SleepRuntimeIntegration(sleep_store=store, executor=executor)
    runtime = Runtime(anima=harness.state, identity=harness.identity,
        event_bus=harness.event_bus, event_log=harness.event_log, memory=harness.memory,
        memory_processor=harness.memory_processor, event_processing=harness.event_processing,
        trace=harness.trace, metrics=harness.metrics, internal_state=harness.internal_state,
        sleep_runtime=integration)
    integration.activate_job(item.job_id)
    runtime.wake()
    runtime.sleep()
    outcome = runtime.process_sleep_work(item.public_id, chunks(4), max_new_chunks=1)
    assert outcome.processed_chunks == 1
    assert store.get_latest_checkpoint(item.public_id)['checkpoint']['codec'] == CHECKPOINT_CODEC
    assert integration.snapshot()['active_job_id'] == item.job_id
    runtime.wake()
    assert store.get_work_item(item.public_id).status == 'checkpointed'
