"""B1 synthetic positive and mutation controls; no historical payloads in Git."""
from copy import deepcopy
import json

import pytest

from labs.virtual_anima_lab.python.cognition.cognitive_result import build_cognitive_result
from labs.virtual_anima_lab.python.cognition.coordinator import E25LabCognitiveCoordinator
from labs.virtual_anima_lab.python.cognition.native_lab import NativeLabAdapter
from labs.virtual_anima_lab.python.cognition.resource_budget import ResourceLimits
from labs.virtual_anima_lab.python.lifecycle import e26_r941_experiments as h
from labs.virtual_anima_lab.python.lifecycle import e26_reproducibility as f
from labs.virtual_anima_lab.python.lifecycle.e26b_cognitive_suite import CASES, information_requirement
from tests.test_e25a_cognition import memory
from tests.test_e26a_native_tools import Fake, completion


@pytest.fixture
def sample(tmp_path, monkeypatch):
    mem = memory(tmp_path / "source", monkeypatch)
    case = next(c for c in CASES if c["id"] == "C09")
    requirement = information_requirement(case, temporal_completion=True)
    adapter = NativeLabAdapter(base_url="http://127.0.0.1:8085", model="test", task=case["task"],
        trace_path=tmp_path / "calls.jsonl", transport=Fake(completion(content="4"),
            completion(content='{"answer":"4","claims":[]}')),
        temporal=True, compact_temporal=True, latest_observation=True)
    coord = E25LabCognitiveCoordinator(mem, max_steps=4, ranked=True, latest_observation=True)
    report = coord.run_turn(adapter, turn_id="suite_7_C09", completion_requirement=requirement,
        resource_limits=ResourceLimits(max_calls=4), project_result_claims=True)
    hybrid = build_cognitive_result(coord, report, requirement=requirement,
                                     research_calls=adapter.calls, claim_phase="claim_projection")
    stub = dict(case="C09", world_seed=7, result={})
    legacy = h.historical.aggregate_result(stub, coord, mem, report, adapter.calls, requirement,
        hybrid, host_profile=False, claim_phase="claim_projection", read_only_unchanged=True)
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    raw = f.export_raw(mem, bundle, 7)
    f.export_case(bundle, 7, "C09", report, coord.decision_records(report["turn_id"]),
                  adapter.calls, raw, result=legacy)
    fixture = f.read_json(bundle / "case-7-C09.json")
    # Simulate the original additive-metadata boundary without changing wire bytes.
    for call in fixture["model_calls"]:
        call.pop("termination_status")
    fixture["turn"]["claim_projection"]["call"].pop("termination_status")
    fixture["result"]["claim_projection_call"].pop("termination_status")
    return fixture, raw, hybrid, requirement, case


def replay(sample, output):
    fixture, raw, _, requirement, case = sample
    return h.recorded_trajectory(fixture, raw, output=output, task=case["task"],
        requirement=requirement, max_steps=4,
        adapter_flags=dict(temporal=True, compact_temporal=True, latest_observation=True),
        coordinator_flags=dict(ranked=True, latest_observation=True),
        project_result_claims=True, claim_phase="claim_projection")


def test_legacy_projection_metadata_and_aggregate_are_version_aware(sample, tmp_path):
    before = deepcopy(sample)
    summary = replay(sample, tmp_path / "replay")
    assert summary["status"] == "MATCHED"
    assert summary["matched_requests"] == 2 and summary["journal_equal"]
    comparison = summary["comparison"]
    assert comparison["historical_format"].startswith("R7_LEGACY")
    assert comparison["unrecorded_historical_fields"] == ["cognitive_result"]
    assert not comparison["result_bytes_equal"]
    assert all(c["archived"]["historical_status"] == "NOT_RECORDED"
               for c in comparison["terminal_metadata"])
    assert [c["generated"]["derived_status"] for c in comparison["terminal_metadata"]] == ["TEXT_COMPLETE"] * 2
    assert json.loads((tmp_path / "replay/generated-result.json").read_text())["schema"] == "anima.lab.cognitive_result/0.1"
    assert sample == before


def test_hybrid_aggregate_has_no_legacy_downgrade(sample, tmp_path):
    fixture, _, hybrid, _, _ = sample
    fixture["result"]["cognitive_result"] = hybrid
    summary = replay(sample, tmp_path / "hybrid")
    assert summary["status"] == "MATCHED"
    assert summary["comparison"]["historical_format"] == "HYBRID_AGGREGATE/0.1"
    assert summary["comparison"]["unrecorded_historical_fields"] == []


@pytest.mark.parametrize("field,value", [
    ("final_text", "different answer"), ("operation_gate_pass", False),
    ("claim_objective_pass", False), ("verified_entities", ["invented"]),
    ("input_tokens", [999]), ("completed_search_queries", ["invented"]),
    ("host_claim_probes", [{"status":"VERIFIED"}]),
    ("world_unchanged", False), ("canonical_baseline_unchanged", False),
    ("continued", True), ("unexpected_field", True), ("transport_successes", True),
])
def test_legacy_semantic_mutations_rejected(sample, tmp_path, field, value):
    fixture = sample[0]
    assert fixture["result"].get(field) != value or type(fixture["result"].get(field)) is not type(value)
    fixture["result"][field] = value
    result = replay(sample, tmp_path / "mutation")
    assert result["status"] == "DIVERGED"
    assert result["first_divergence"]["kind"] == "COGNITIVE_RESULT_MISMATCH"
    assert (tmp_path / "mutation/generated-result.json").is_file()


def test_missing_legacy_field_rejected(sample, tmp_path):
    del sample[0]["result"]["model_claims"]
    assert replay(sample, tmp_path / "missing")["status"] == "DIVERGED"


def test_current_hybrid_semantic_mutation_rejected(sample, tmp_path, monkeypatch):
    sample[0]["result"]["cognitive_result"] = sample[2]
    original = h.build_cognitive_result
    def altered(*args, **kwargs):
        result = original(*args, **kwargs)
        result["presentation"]["whole_answer_verified"] = True
        return result
    monkeypatch.setattr(h, "build_cognitive_result", altered)
    summary = replay(sample, tmp_path / "forged-hybrid")
    assert summary["first_divergence"]["kind"] == "COGNITIVE_RESULT_MISMATCH"


@pytest.mark.parametrize("change", ["schema", "claim", "request", "wire", "budget"])
def test_corrupt_or_incompatible_history_rejected(sample, tmp_path, change):
    fixture = sample[0]
    if change == "schema":
        fixture["result"]["cognitive_result"] = {**sample[2], "schema":"future/999"}
    elif change == "claim":
        fixture["result"]["cognitive_result"] = deepcopy(sample[2])
        fixture["result"]["cognitive_result"]["evidence"]["knowledge_write"] = True
    elif change == "request":
        fixture["model_calls"][0]["request"]["model"] = "corrupted"
    elif change == "wire":
        fixture["model_calls"][0]["raw_response"]["choices"][0]["finish_reason"] = "length"
    else:
        fixture["turn"]["resource_budget"]["reserved_calls"] += 1
    with pytest.raises(ValueError):
        replay(sample, tmp_path / "corrupted")


@pytest.mark.parametrize("reason,status", [("stop","TEXT_COMPLETE"), ("tool_calls","TOOL_CALL_COMPLETE"),
    ("length","INCOMPLETE"), ("content_filter","INCOMPLETE"), ("future","UNKNOWN"), (None,"UNKNOWN")])
def test_terminal_derivation_retains_unknown_and_rejects_false_metadata(reason, status):
    call = dict(finish_reason=reason, raw_response={"choices":[{"finish_reason":reason}]})
    normalized, metadata = h.historical.terminal_call(call)
    assert normalized["termination_status"] == status
    assert metadata["historical_status"] == "NOT_RECORDED" and "termination_status" not in call
    with pytest.raises(ValueError, match="missing"):
        h.historical.terminal_call(call, generated=True)
    with pytest.raises(ValueError, match="differs"):
        h.historical.terminal_call({**call, "termination_status":"FORGED"})
    with pytest.raises(ValueError, match="wire"):
        h.historical.terminal_call({**call, "finish_reason":"forged"})


def test_timing_exclusion_does_not_remove_nested_semantics():
    assert h._stable({"resource_budget":{"elapsed_ms":1, "reserved_calls":2}}) == {"resource_budget":{"reserved_calls":2}}
    for key in ("raw_response", "request", "evidence", "outcomes", "unknown"):
        payload = {key:{"latency_ms":42, "elapsed_ms":43, "termination_status":"UNKNOWN"}}
        assert h._stable(payload) == payload


@pytest.fixture(params=['baseline', 'compact'])
def modern_aggregate(request, tmp_path, monkeypatch):
    from tests import test_e26_r942_policy as r942, test_e26_r945_profile as r945
    from labs.virtual_anima_lab.python.lifecycle.e26b_cognitive_suite import assess
    helper = r942 if request.param == 'baseline' else r945
    mem = helper.memory(tmp_path/'source', monkeypatch)
    case = next(c for c in CASES if c['id'] == 'C01')
    req = helper.OBS
    replies = [helper.lookup(helper.crate_event(mem), 'raw')]
    coord, report, trace, adapter, _ = helper.execute(tmp_path, mem, replies, task=case['task'])
    phase = None if request.param == 'baseline' else 'claim_projection'
    hybrid = build_cognitive_result(coord, report, requirement=req, research_calls=adapter.calls, claim_phase=phase)
    aggregate = dict(case='C01', seed=7, task=case['task'], memory_enabled=True,
                     variant='baseline' if phase is None else 'temporal_completion',
                     cognitive_result=hybrid, information_completion=hybrid['information']['completion'])
    if phase is None:
        aggregate.update(assess(case, report, trace, adapter.calls))
    else:
        aggregate.update(model_calls=len(adapter.calls), total_model_calls=len(adapter.calls),
                         turn_status=report['status'], model_claims=hybrid['evidence']['model_claims']['evaluation'])
    out = tmp_path/'bundle'; out.mkdir(); raw = f.export_raw(mem, out, 7)
    f.export_case(out, 7, 'C01', report, trace, adapter.calls, raw, result=aggregate)
    fixture = f.read_json(out/'case-7-C01.json')
    def run(destination):
        return h.recorded_trajectory(fixture, raw, output=destination, task=case['task'], requirement=req,
            max_steps=4, adapter_flags=dict(temporal=True, compact_temporal=True, latest_observation=True, canonical_sets=True),
            coordinator_flags=dict(ranked=True, latest_observation=True), claim_phase=phase,
            policy_profile='r942/0.1' if phase is None else 'r945/0.1')
    return fixture, raw, run


def test_explicit_modern_layout_replay_is_readonly(modern_aggregate, tmp_path):
    fixture, raw, run = modern_aggregate
    before = deepcopy((fixture, raw))
    result = run(tmp_path/'modern')
    assert result['status'] == 'MATCHED' and result['journal_equal'] and result['matched_requests'] == 1
    assert result['comparison']['historical_format'] == 'HYBRID_AGGREGATE/0.1'
    assert (fixture, raw) == before


@pytest.mark.parametrize('mutation', ['model_calls', 'identity', 'unknown', 'missing', 'hybrid', 'boolean', 'units'])
def test_explicit_modern_layout_never_accepts_forged_fields(modern_aggregate, tmp_path, mutation):
    fixture, _, run = modern_aggregate
    aggregate = fixture['result']
    if mutation == 'model_calls':aggregate['model_calls'] += 1
    elif mutation == 'identity':aggregate['seed'] = 8
    elif mutation == 'unknown':aggregate['unregistered_field'] = True
    elif mutation == 'missing':aggregate.pop('model_calls')
    elif mutation == 'hybrid':aggregate['cognitive_result']['presentation']['whole_answer_verified'] = True
    elif mutation == 'boolean':aggregate['model_calls'] = True
    else:aggregate['information_completion']['information_requirement_satisfied'] = False
    try:
        result = run(tmp_path/'forged')
    except ValueError:
        return  # Source/export verifier may reject corruption before any replay comparison.
    assert result['status'] == 'DIVERGED' and not result['result_equal']
