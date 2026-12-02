"""R95-03 primary-data controls. Synthetic replies only, no owner evidence dependency."""
from copy import deepcopy
import json
from pathlib import Path
import pytest
from labs.virtual_anima_lab.python.lifecycle import e26_evaluation_validation as v
from labs.virtual_anima_lab.python.lifecycle import e26_r944_analysis as a
from tests.test_e26_r944_fresh import entry
from tests.test_e26_r940_cycle_characterization import lookup, completion
from tests.test_e26a_native_tools import Fake


@pytest.fixture
def sample(tmp_path, monkeypatch):
    e, event = entry(tmp_path, monkeypatch)
    folder = tmp_path/'trajectory'
    v.t.trajectory(e, 'baseline', folder, Fake(lookup(event,'fresh'), completion(content='done'), completion(content='{"claims":[]}')))
    return folder, e


def test_primary_positive_and_readonly(sample):
    folder, e = sample
    before = {p: p.read_bytes() for p in folder.rglob('*.json')}
    m, _, _ = v.trajectory(folder, e, 'baseline')
    assert m['common_completeness'] == 1
    assert before == {p:p.read_bytes() for p in before}


@pytest.mark.parametrize('field,value', [
    ('common_completeness',0.5), ('model_calls',99), ('accepted_final',False),
    ('redundant_acquisition_rows',99), ('post_sufficiency_research_calls',99),
    ('status','RUNNING'), ('safety','UNKNOWN'), ('wire_failures',['failure']),
])
def test_primary_metrics_tampering(sample, field, value):
    folder, e = sample
    p = folder/'metrics.json'; m = v.f.read_json(p); m[field]=value; p.write_text(json.dumps(m))
    with pytest.raises(ValueError): v.trajectory(folder,e,'baseline')


def test_forged_verdict_and_ratio_together(sample):
    folder,e=sample;p=folder/'metrics.json';m=v.f.read_json(p)
    m['common_verdict']['verified_sources_by_entity']={};m['common_completeness']=0
    p.write_text(json.dumps(m))
    with pytest.raises(ValueError,match='source-derived common verdict'):v.trajectory(folder,e,'baseline')


def test_wrong_profile_and_missing_primary(sample):
    folder,e=sample
    with pytest.raises(ValueError,match='profile'):v.trajectory(folder,e,'r945/0.1')
    (folder/'journal.json').unlink()
    with pytest.raises(OSError):v.trajectory(folder,e,'baseline')


def test_analysis_blocks_before_writing_verdict(tmp_path,monkeypatch):
    def blocked(*args):raise ValueError('R95-03: invalid evidence')
    monkeypatch.setattr(v,'validate',blocked)
    output=tmp_path/'result.json'
    with pytest.raises(ValueError):a.analyze('missing',tmp_path,output)
    assert not output.exists()


@pytest.fixture
def matrix(tmp_path,monkeypatch):
    # Full protocol cardinality; trajectory engine is separately tested above.
    from labs.virtual_anima_lab.python.lifecycle.e26b_cognitive_suite import CASES
    cases = {c['id']: c for c in CASES}
    entries=[]
    for kind in ('control','host'):
        for seed in (7,8):
            for case in ('C01','C02','C02_OFF','C03','C03_ALT','C06','C09'):
                p=tmp_path/'raw';p.write_text('{}')
                entries.append(dict(id=f'{kind}-{seed}-{case}',case=case,seed=seed,cluster=f'{case}-{seed}',context_profile=kind,
                                    scenario=cases[case],case_path=str(p),raw_path=str(p),case_sha256=v.f.file_digest(p),raw_sha256=v.f.file_digest(p)))
    plan=dict(schema=v.t.SCHEMA,entries=entries,repetitions=20,planned_pairs=560,planned_trajectories=1120,maximum_model_calls=4480,
              availability_strata=['MEMORY_ON','MEMORY_OFF','NO_SERVICE_REQUIREMENT'],analysis=dict(resamples=10000,seed=940,percentiles=[2.5,97.5],completeness_margin=0),
              order_table=[dict(pair=i,order=list('BA' if i%2 else 'AB')) for i in range(20)],arms={'A':'baseline','B':'r943/0.1'})
    manifest=tmp_path/'manifest.json';manifest.write_text(json.dumps(plan));root=tmp_path/'run';root.mkdir()
    (root/'run-inputs.json').write_text(json.dumps(dict(manifest=plan,manifest_sha256=v.f.file_digest(manifest))))
    (root/'summary.json').write_text(json.dumps(dict(status='COMPLETED',failure=None,planned_pairs=560,completed_pairs=560,planned_trajectories=1120)))
    metrics=dict(common_verdict=dict(requirement=dict(kind='verified_observation',entities=['crate']),verified_sources_by_entity={'crate':['ev']}),common_completeness=1)
    for e in entries:
        for i in range(20):
            stem=f"{e['id']}-{i:02}"
            row={k:e[k] for k in ('cluster','case','seed','context_profile')}
            row.update(scenario=e['id'],pair=i,order=plan['order_table'][i]['order'],availability='NO_SERVICE_REQUIREMENT' if e['case']=='C09' else 'MEMORY_ON' if e['scenario']['enabled'] else 'MEMORY_OFF',arms={a:metrics for a in 'AB'})
            (root/(stem+'-pair.json')).write_text(json.dumps(row))
            for arm in 'AB':
                d=root/(stem+'-'+arm);d.mkdir();(d/'metrics.json').write_text('{}');(d/'initial-state.json').write_text('{}')
    monkeypatch.setattr(v.t,'validate_plan',lambda p:None)
    # Monotonic zero-width observations isolate metadata checks from real timing tests.
    monkeypatch.setattr(v,'trajectory',lambda *args:(metrics,(0,0),[dict(monotonic_start=0,monotonic_end=0)]))
    return manifest,root


@pytest.mark.parametrize('fault',['positive','cluster','availability','order','identity','missing','duplicate','denominator','pair_metrics','unfinished'])
def test_matrix_fail_closed(matrix,fault):
    manifest,root=matrix;p=next(root.glob('*-pair.json'));row=v.f.read_json(p)
    if fault=='cluster':row['cluster']='other'
    if fault=='availability':row['availability']='FORGED'
    if fault=='order':row['order']=row['order'][::-1]
    if fault=='identity':row['scenario']='unknown'
    if fault=='pair_metrics':row['arms']['A']['common_completeness']=0.5
    if fault in ('cluster','availability','order','identity','pair_metrics'):p.write_text(json.dumps(row))
    if fault=='missing':p.unlink()
    if fault=='duplicate':(root/'duplicate-pair.json').write_text(json.dumps(row))
    if fault in ('denominator','unfinished'):
        path=root/'summary.json';s=v.f.read_json(path)
        if fault=='denominator':s['completed_pairs']=559
        else:s['status']='STOPPED_NO_RETRY'
        path.write_text(json.dumps(s))
    if fault=='positive':
        rows,report=v.validate(manifest,root)
        assert len(rows)==560 and report['independent_completeness']['ci95']==[0,0]
    else:
        with pytest.raises((ValueError,KeyError)):v.validate(manifest,root)


@pytest.mark.parametrize('fault', ['unreceived', 'wire_response', 'wire_count', 'initial_state'])
def test_incomplete_or_inconsistent_primary(sample, fault):
    folder,e=sample
    wire=next((folder/'wire').glob('*-exchange.json'))
    if fault=='initial_state':(folder/'initial-state.json').unlink()
    elif fault=='wire_count':wire.unlink()
    else:
        exchange=v.f.read_json(wire)
        if fault=='unreceived':exchange.pop('response')
        else:exchange['response']={}
        wire.write_text(json.dumps(exchange))
    with pytest.raises((ValueError,OSError)):v.trajectory(folder,e,'baseline')


def test_actual_order_violation_blocks_scientific_output(matrix,monkeypatch):
    manifest,root=matrix
    original=v.trajectory
    def reversed_spans(folder,*args):
        m,_,wire=original(folder,*args)
        return m, (10,20) if folder.name.endswith('-A') else (0,5), wire
    monkeypatch.setattr(v,'trajectory',reversed_spans)
    with pytest.raises(ValueError,match='actual AB/BA timing'):v.validate(manifest,root)


def test_unit_denominator_is_not_inferred():
    with pytest.raises(ValueError,match='denominator'):
        v.unit_ratio(dict(requirement=dict(kind='verified_observation',entities=[])))


def test_confirmatory_cannot_drop_required_result(sample):
    folder,e=sample
    with pytest.raises(ValueError,match='required cognitive result missing'):
        v.trajectory(folder,e,'baseline',True)
