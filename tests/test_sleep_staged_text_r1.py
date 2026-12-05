"""R1-A: full history proof, canonical shortcut and unchanged strict fallback."""
import json
import sqlite3

import pytest

import anima.sleep.staged_text as staged
from anima.sleep.execution import SleepChunkExecutor
from anima.sleep.processors import ProcessorRegistry
from tests.test_sleep_staged_text import fixture, chunks, assemble


@pytest.mark.parametrize('n', [4, 16])
def test_canonical_history_decodes_batches_only_and_builds_one_seed_per_pass(tmp_path, monkeypatch, n):
    store, item, _, executor = fixture(tmp_path)
    processor = executor.processor_registry.resolve(item)
    original_json = staged._strict_json
    original_initial = processor._initial_checkpoint
    calls = dict(checkpoint=0, batch=0, initial=0)
    def counted_json(raw):
        result = original_json(raw)
        calls['checkpoint' if result.get('codec') == staged.CHECKPOINT_CODEC else 'batch'] += 1
        return result
    def counted_initial(work_item):
        calls['initial'] += 1
        return original_initial(work_item)
    monkeypatch.setattr(staged, '_strict_json', counted_json)
    monkeypatch.setattr(processor, '_initial_checkpoint', counted_initial)
    for _ in range(n):
        executor.run(item.public_id, chunks(n), interrupt_after_new_chunks=1)
    result = executor.run(item.public_id, chunks(n))
    assert result.processed_chunks == 0
    assert calls['checkpoint'] == 0
    assert calls['batch'] == n * (n + 1) // 2
    assert calls['initial'] == n + 2  # one initial run state + n+1 passes


FORMATS = ['canonical', 'pretty', 'reversed', 'escaped', 'blob-utf8', 'blob-utf16',
           'duplicate', 'malformed', 'nan', 'bool', 'float', 'extra', 'wrong-digest',
           'wrong-source', 'missing', 'unicode-damage']


def encode_checkpoint(state, kind):
    if kind == 'pretty': return json.dumps(state, indent=2)
    if kind == 'reversed': return json.dumps(dict(reversed(list(state.items()))))
    if kind == 'escaped': return json.dumps(state).replace('anima', '\\u0061nima')
    if kind == 'blob-utf8': return json.dumps(state).encode()
    if kind == 'blob-utf16': return json.dumps(state).encode('utf-16')
    if kind == 'duplicate': return json.dumps(state)[:-1] + ',"last_sequence":0}'
    if kind == 'malformed': return '{'
    if kind == 'nan': state['input_fragments'] = float('nan')
    if kind == 'bool': state['accepted_fragments'] = True
    if kind == 'float': state['last_sequence'] = 0.0
    if kind == 'extra': state['other'] = 1
    if kind == 'wrong-digest': state['batch_digest'] = '0'*64
    if kind == 'wrong-source': state['source']['id'] = 'other'
    if kind == 'missing': state.pop('batch_digest')
    if kind == 'unicode-damage': state['codec'] += '☃'
    return json.dumps(state)


@pytest.mark.parametrize('kind', FORMATS)
@pytest.mark.parametrize('phase', ['process', 'finalize'])
def test_earlier_checkpoint_text_blob_and_fallback_acceptance(tmp_path, kind, phase):
    store, item, sources, executor = fixture(tmp_path)
    data = chunks(3)
    executor.run(item.public_id, data, interrupt_after_new_chunks=2)
    rows = store.list_checkpoints(item.public_id)
    latest = rows[-1]
    raw = encode_checkpoint(rows[0]['checkpoint'], kind)
    with sqlite3.connect(store.database_file) as c:
        c.execute('UPDATE work_item_checkpoints SET checkpoint_json=? WHERE public_id=?', (raw, rows[0]['id']))
    assert store.get_latest_checkpoint(item.public_id) == latest
    executor = assemble(store, sources)
    valid = kind in {'canonical','pretty','reversed','escaped','blob-utf8','blob-utf16'}
    if valid:
        outcome = executor.run(item.public_id, data if phase == 'process' else data[:2])
        assert outcome.final_result is not None
        assert len(store.list_checkpoints(item.public_id)) == (3 if phase == 'process' else 2)
    else:
        with pytest.raises(ValueError):
            executor.run(item.public_id, data if phase == 'process' else data[:2])


@pytest.mark.parametrize('value', ['  α  β  ', '雪\\path"\nline', 'ß ss SS', '\t\r'])
def test_unicode_source_fragments_and_noncanonical_cp_keep_exact_output(tmp_path, value):
    data = chunks(3)
    data[0]['fragments'][0]['text'] = value
    results = []
    for legacy in (True, False):
        store, item, sources, executor = fixture(tmp_path/str(legacy), staged=not legacy)
        executor.run(item.public_id, data, interrupt_after_new_chunks=1)
        if not legacy:
            row = store.get_latest_checkpoint(item.public_id)
            with sqlite3.connect(store.database_file) as c:
                c.execute('UPDATE work_item_checkpoints SET checkpoint_json=? WHERE public_id=?',
                          (json.dumps(row['checkpoint'], ensure_ascii=True, indent=1), row['id']))
        results.append(assemble(store, sources, staged=not legacy).run(item.public_id, data).final_result.output)
    assert results[0] == results[1]


def test_overridden_envelope_validator_is_not_bypassed_by_fast_path(tmp_path):
    store, item, sources, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(3), interrupt_after_new_chunks=2)
    class Specialized(staged.StagedTextConsolidationProcessor):
        def _validate_envelope(self, work_item, state):
            super()._validate_envelope(work_item, state)
            if state['last_sequence'] == 0:
                raise ValueError('specialized envelope policy')
    specialized = Specialized(sleep_store=store, max_chars=256, max_items=2)
    new = SleepChunkExecutor(sleep_store=store, source_registry=sources,
                            processor_registry=ProcessorRegistry().register(specialized))
    with pytest.raises(ValueError, match='specialized envelope policy'):
        new.run(item.public_id, chunks(3))


@pytest.mark.parametrize('kind', ['pretty','blob-utf8','blob-utf16','duplicate','malformed','nan','bool','float','unicode-change'])
def test_every_batch_is_still_strictly_validated(tmp_path, kind):
    store, item, sources, executor = fixture(tmp_path)
    executor.run(item.public_id, chunks(3), interrupt_after_new_chunks=2)
    row = store.list_checkpoints(item.public_id)[0]
    batch = row['local_result']
    if kind == 'duplicate': raw = json.dumps(batch)[:-1] + ',"sequence":0}'
    elif kind == 'malformed': raw = '{'
    else:
        if kind == 'nan': batch['input_fragments'] = float('nan')
        if kind == 'bool': batch['sequence'] = False
        if kind == 'float': batch['accepted_fragments'] = 1.0
        if kind == 'unicode-change': batch['fragments'][0]['text'] = 'changed 雪'
        raw = json.dumps(batch, ensure_ascii=True, indent=2)
        if kind.startswith('blob-'): raw = raw.encode(kind[5:])
    with sqlite3.connect(store.database_file) as c:
        c.execute('UPDATE work_item_checkpoints SET local_result_json=? WHERE public_id=?', (raw,row['id']))
    if kind in {'pretty','blob-utf8','blob-utf16'}:
        assert assemble(store,sources).run(item.public_id,chunks(3)).status == 'completed'
    else:
        with pytest.raises(ValueError): assemble(store,sources).run(item.public_id,chunks(3))


def test_checkpoint_error_precedes_simultaneous_batch_error(tmp_path):
    store,item,sources,executor=fixture(tmp_path)
    executor.run(item.public_id,chunks(3),interrupt_after_new_chunks=2)
    row=store.list_checkpoints(item.public_id)[0]
    cp=json.dumps(row['checkpoint'])[:-1]+',"last_sequence":0}'
    with sqlite3.connect(store.database_file) as c:
        c.execute('UPDATE work_item_checkpoints SET checkpoint_json=?,local_result_json=? WHERE public_id=?',(cp,'{',row['id']))
    with pytest.raises(ValueError,match='Duplicate key'):
        assemble(store,sources).run(item.public_id,chunks(3))
