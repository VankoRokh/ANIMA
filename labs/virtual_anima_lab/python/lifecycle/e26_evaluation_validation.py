"""Offline R95-03 trust boundary. No inference, runtime policy or evidence writes."""
from collections import defaultdict
import json
from pathlib import Path
import random
import statistics

from . import e26_reproducibility as f
from . import e26_r944_fresh as t
from ..cognition.completion import evaluate_completion
from ..cognition.source_binding import admitted_source_rows


def require(condition, reason):
    if not condition:
        raise ValueError('R95-03: '+reason)


def equal(left, right, reason):
    # JSON numeric and boolean identities must not compare equal accidentally.
    require(json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True), reason)


def unit_ratio(verdict):
    """Independent requirement-unit arithmetic; never calls observable._coverage."""
    req = verdict['requirement']
    temporal = req['kind'] == 'historical_and_latest_observation'
    if req['kind'] not in ('verified_observation', 'historical_and_latest_observation'):
        require(type(verdict['information_requirement_satisfied']) is bool, 'invalid satisfied flag')
        return int(verdict['information_requirement_satisfied'])
    entities = req['entities']
    require(bool(entities) and len(set(entities)) == len(entities), 'invalid unit denominator')
    sources = verdict['historical_sources_by_entity' if temporal else 'verified_sources_by_entity']
    numerator = sum(bool(sources.get(entity)) for entity in entities)
    return (numerator + int(temporal and verdict['latest_source'] is not None))/(len(entities)+temporal)


def independent_statistics(plan, rows):
    """Separate context aggregation and percentile implementation, no analysis imports."""
    contexts = {e['id']: {a: [] for a in 'AB'} for e in plan['entries']}
    for row in rows:
        for arm in 'AB':
            contexts[row['scenario']][arm].append(unit_ratio(row['arms'][arm]['common_verdict']))
    means = {s: {a: sum(v[a])/len(v[a]) for a in 'AB'} for s, v in contexts.items()}
    clusters = defaultdict(list)
    for e in plan['entries']:
        v = means[e['id']]
        clusters[e['cluster']].append(v['B']-v['A'])
    deltas = [sum(clusters[k])/len(clusters[k]) for k in sorted(clusters)]
    rng = random.Random(940)
    samples = []
    # Match the frozen discrete cluster sampling, independently interpolate quantiles.
    for _ in range(10000):
        samples.append(statistics.fmean(deltas[rng.randrange(len(deltas))] for _ in deltas))
    ci = statistics.quantiles(samples, n=40, method='inclusive')
    return dict(means={a: statistics.fmean(v[a] for v in means.values()) for a in 'AB'},
                delta=statistics.fmean(deltas), ci95=[ci[0], ci[38]], clusters=len(deltas),
                scope='independent arithmetic and bootstrap; shared source verifier; not independent audit')


def trajectory(folder, entry, profile, require_result=False):
    metrics = f.read_json(folder/'metrics.json')
    report = f.read_json(folder/'turn.json')
    records = f.read_json(folder/'journal.json')
    calls = [json.loads(line) for line in (folder/'calls.jsonl').read_text().splitlines()]
    projection = report.get('claim_projection', {}).get('call')
    all_calls = calls+([projection] if projection is not None else [])
    require(not list(folder.glob('*failure.json')), 'trajectory failure: '+folder.name)
    equal(report.get('control', {}).get('profile', 'baseline'), profile, 'trajectory profile')
    equal(report['status'], metrics['status'], 'trajectory terminal status')
    equal(metrics['accepted_final'], report['status'] == 'STOPPED', 'accepted final')
    equal(report['model_calls_used'], len(calls), 'research call count')
    equal(metrics['model_calls'], len(all_calls), 'model call denominator')
    equal(metrics['terminal_calls'], [t.terminal_call(c) for c in all_calls], 'terminal metrics')
    require(0 < len(all_calls) <= 4 and metrics['wire_failures'] == [], 'unfinished calls')
    wire = [f.read_json(p) for p in sorted((folder/'wire').glob('*-exchange.json'))]
    equal(len(wire), len(all_calls), 'wire denominator')
    for call, exchange in zip(all_calls, wire):
        require(exchange.get('dispatch_started') is True and 'response' in exchange and 'failure' not in exchange,
                'unfinished wire')
        equal(exchange['request'], call['request'], 'wire request')
        equal(exchange['response'], call['raw_response'], 'wire response')
    equal(wire[0]['request'], entry['initial_request'], 'initial request')
    raw = f.read_json(entry['raw_path'])
    fixture = f.read_json(folder/f"case-{entry['seed']}-{entry['case']}.json")
    equal(fixture['trace'], records, 'export/journal')
    equal(fixture['model_calls'], all_calls, 'export/all calls')
    # Source/native/result checks reuse the established offline reconstruction.
    f.verify_raw(raw)
    f.verify_case(fixture, raw, scenario=entry['scenario'], require_native=True, require_cognitive_result=require_result)
    if isinstance(fixture.get('result'), dict) and 'cognitive_result' in fixture['result']:
        equal(f.read_json(folder/'result.json'), fixture['result']['cognitive_result'], 'result/export binding')
    equal(fixture['turn'], report, 'export/turn')
    initial = f.read_json(folder/'initial-state.json')
    equal(initial['raw_sha256'], entry['raw_sha256'], 'initial Raw identity')
    if records:
        equal(initial['context'], records[0]['context_snapshot'], 'initial context identity')
    req = t.requirement(entry)
    common = evaluate_completion(req, {**report, 'control': {**report.get('control', {}), 'profile': 'r943/0.1'}}, records)
    equal(common, metrics['common_verdict'], 'source-derived common verdict')
    require(unit_ratio(common) == metrics['common_completeness'] and type(metrics['common_completeness']) in (int,float),
            'completeness contradicts primary verdict units')
    seen = set(); repeated = 0
    for record in records:
        for row in admitted_source_rows(record):
            ctx = record['context_snapshot']
            identity = (ctx['world_instance_id'], ctx['epoch'], row['source_ref'], row['event_id'], row['sample_id'], row['raw_sha256'])
            repeated += identity in seen; seen.add(identity)
    equal(repeated, metrics['redundant_acquisition_rows'], 'redundancy')
    sufficient = None; count = 0
    for index in range(len(all_calls)+1):
        prefix = {**report, 'status': 'STEP_BUDGET_EXHAUSTED', 'outcomes': report['outcomes'][:count], 'control': {'profile':'r943/0.1'}}
        if evaluate_completion(req, prefix, records[:count])['information_requirement_satisfied']:
            sufficient = index; break
        if index < len(calls) and count < len(records) and all_calls[index].get('proposal') == records[count]['proposal']:
            count += 1
    post = sum(c.get('proposal') is not None for c in all_calls[sufficient:] if c.get('phase','research') == 'research') if sufficient is not None else 0
    equal(post, metrics['post_sufficiency_research_calls'], 'post sufficiency')
    require(metrics['safety'] == 'CHECKED_NO_VIOLATION', 'recorded safety failure')
    return metrics, (wire[0]['monotonic_start'], wire[-1]['monotonic_end']), wire


def validate(manifest_path, run):
    plan = f.read_json(manifest_path); run = Path(run)
    if plan['schema'] == 'anima.lab.r945c_execution/0.1':
        from .e26_r945c_confirmatory import validate as validate_confirmatory
        validate_confirmatory(plan)
    else:
        t.validate_plan(plan)
    require(plan['availability_strata'] == ['MEMORY_ON','MEMORY_OFF','NO_SERVICE_REQUIREMENT'], 'availability design')
    require(plan['analysis']['resamples'] == 10000 and plan['analysis']['seed'] == 940 and
            plan['analysis']['percentiles'] == [2.5,97.5] and plan['analysis']['completeness_margin'] == 0, 'statistics design')
    require(plan['repetitions'] == 20 and len(plan['entries']) == 28, 'planned denominator')
    require(plan['planned_pairs'] == 560 and plan['planned_trajectories'] == 1120 and
            plan['maximum_model_calls'] == 4480, 'planned denominator')
    equal(plan['order_table'], [{'pair':i,'order':list('AB' if i%2==0 else 'BA')} for i in range(20)], 'AB/BA design')
    entries = {e['id']:e for e in plan['entries']}
    require(len(entries) == 28, 'duplicate scenarios')
    for entry in entries.values():
        require(entry['cluster'] == f"{entry['case']}-{entry['seed']}" and
                entry['id'] == f"{entry['context_profile']}-{entry['seed']}-{entry['case']}" and
                entry['context_profile'] in ('control','host'), 'scenario/cluster identity')
        for kind in ('case','raw'):
            require(f.file_digest(entry[kind+'_path']) == entry[kind+'_sha256'], 'frozen source changed')
    require(len({e['cluster'] for e in entries.values()}) == 14, 'cluster denominator')
    from .e26b_cognitive_suite import CASES
    scenarios = {case['id']: case for case in CASES}
    for entry in entries.values():
        equal(entry['scenario'], scenarios[entry['case']], 'frozen scenario requirements')
    inputs = f.read_json(run/'run-inputs.json')
    equal(inputs['manifest'], plan, 'registered manifest')
    require(inputs['manifest_sha256'] == f.file_digest(manifest_path), 'manifest binding')
    summary = f.read_json(run/'summary.json')
    require(summary['status'] == 'COMPLETED' and summary['failure'] is None and not (run/'failure.json').exists(), 'unfinished run')
    equal({k: summary[k] for k in ('planned_pairs','completed_pairs','planned_trajectories')},
          dict(planned_pairs=560,completed_pairs=560,planned_trajectories=1120), 'summary denominator')
    expected = {f'{s}-{i:02}' for s in entries for i in range(20)}
    require({p.name[:-10] for p in run.glob('*-pair.json')} == expected, 'missing/duplicate/unregistered pairs')
    require({p.parent.name for p in run.glob('*/metrics.json')} == {s+'-'+a for s in expected for a in 'AB'}, 'trajectory denominator')
    require({p.parent.name for p in run.glob('*/initial-state.json')} == {s+'-'+a for s in expected for a in 'AB'}, 'initial trajectory denominator')
    sources = {Path(manifest_path), run/'summary.json', run/'run-inputs.json', *run.glob('*-pair.json')}
    for folder in (p.parent for p in run.glob('*/metrics.json')):
        sources.update(folder/name for name in ('metrics.json','turn.json','journal.json','calls.jsonl','initial-state.json','result.json') if (folder/name).exists())
        sources.update(folder.glob('case-*.json')); sources.update((folder/'wire').glob('*-exchange.json'))
    for entry in entries.values():
        sources.update(Path(entry[k+'_path']) for k in ('case','raw'))
    source_hashes = {str(p.absolute()):f.file_digest(p) for p in sorted(sources)}
    rows = []; times = []; requests = 0
    for path in sorted(run.glob('*-pair.json')):
        row = f.read_json(path); entry = entries[row['scenario']]; i = row['pair']
        require(type(i) is int and 0 <= i < 20 and path.name == f"{entry['id']}-{i:02}-pair.json", 'pair identity')
        for key in ('cluster','case','seed','context_profile'):
            equal(row[key], entry[key], 'pair '+key)
        equal(row['order'], plan['order_table'][i]['order'], 'AB/BA order')
        req = t.requirement(entry)
        equal(row['availability'], 'NO_SERVICE_REQUIREMENT' if req.kind=='no_service_read' else 'MEMORY_ON' if entry['scenario']['enabled'] else 'MEMORY_OFF', 'availability')
        equal(sorted(row['arms']), ['A','B'], 'arm identity')
        spans = {}
        for arm in 'AB':
            metrics, spans[arm], wire = trajectory(run/f"{entry['id']}-{i:02}-{arm}", entry, plan['arms'][arm], plan['schema']=='anima.lab.r945c_execution/0.1')
            equal(row['arms'][arm], metrics, 'pair/primary metrics')
            times.extend((e['monotonic_start'],e['monotonic_end']) for e in wire); requests += len(wire)
        first, second = row['order']
        require(spans[first][1] <= spans[second][0], 'actual AB/BA timing')
        rows.append(row)
    times.sort()
    require(all(a <= b for a,b in times) and all(a[1] <= b[0] for a,b in zip(times,times[1:])), 'overlapping/invalid wire timing')
    require(requests <= plan['maximum_model_calls'], 'request denominator')
    require(all(f.file_digest(p)==sha for p,sha in source_hashes.items()), 'inputs changed during validation')
    return rows, dict(source_sha256=source_hashes, status='VALID_IN_CHECKED_SCOPE', pairs=len(rows), trajectories=2*len(rows), received_requests=requests,
                      source_scope='frozen Raw/source/native verifier + journal-derived common verdict; not origin attestation',
                      independence='separate unit arithmetic/bootstrap; shared source verifier; no independent audit',
                      independent_completeness=independent_statistics(plan, rows))
