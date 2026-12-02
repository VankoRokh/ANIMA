"""Deterministic C-min integration through real admission/Raw verification."""
from copy import deepcopy
import json

import pytest

from tests.test_e26_r940_cycle_characterization import memory, crate_event, lookup, search, CRATE, OBS, TEMPORAL
from tests.test_e26a_native_tools import Fake, completion
from labs.virtual_anima_lab.python.cognition.coordinator import E25LabCognitiveCoordinator
from labs.virtual_anima_lab.python.cognition.native_lab import NativeLabAdapter, lab_registry
from labs.virtual_anima_lab.python.cognition.resource_budget import ResourceLimits
from labs.virtual_anima_lab.python.cognition.completion import CompletionRequirement
from labs.virtual_anima_lab.python.cognition.cognitive_result import build_cognitive_result
from labs.virtual_anima_lab.python.cognition.cmin import verify_continuation, digest, decision_digest, select_read, SCHEMA


def stop(kind="UNCERTAIN", answer="The required information is not established."):
    return completion(content=json.dumps({"stop": kind, "answer": answer}))


def run(tmp_path, mem, replies, *, req=OBS, enabled=True, active=lambda: True,
        limits=None, latest=True, registry=None, cmin=True, sets=False, task="Check captured observations"):
    wire=Fake(*replies)
    a=NativeLabAdapter(base_url="http://127.0.0.1:8085",model="test",trace_path=tmp_path/"calls.jsonl",
        task=task,transport=wire,temporal=True,compact_temporal=True,latest_observation=latest,
        registry=registry,uncertainty_stop=cmin,canonical_sets=sets)
    c=E25LabCognitiveCoordinator(mem,latest_observation=latest,cmin=cmin)
    r=c.run_turn(a,turn_id="cmin-test",memory_enabled=enabled,completion_requirement=req,
        resource_limits=limits or ResourceLimits(),**({"task_is_active":active} if cmin else {}))
    records=c.decision_records(r["turn_id"])
    assert len(wire.requests)==len(a.calls)==r["model_calls_used"]
    assert len(mem._core.event_log.load_events())==3
    assert mem._core.memory_store.count()==0 and mem._core.core_execution is None
    return c,r,records,a,wire


def test_single_read_verified_without_extra_model_call(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    c,r,rows,a,w=run(tmp_path,mem,[search(),stop()])
    assert len(w.requests)==2 and len(rows)==2
    m=r["cmin"]
    assert m["attempts"]==1 and m["service_started"] and m["additional_model_calls"]==0
    assert m["initial_completion"]["missing_entities"]==[CRATE]
    assert m["remaining_completion"]["information_requirement_satisfied"]
    assert rows[-1]["proposal"]["proposal_id"].startswith("cpr_")
    assert "proposal" not in a.calls[-1] and a.pending is None
    result=build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls)
    assert result["evidence"]["facts"] and result["information"]["status"]=="SATISFIED"
    assert result["execution"]["task_completion"]=="NOT_ESTABLISHED"
    assert not result["presentation"]["whole_answer_verified"]
    assert result["presentation"]["model_text"]==a.calls[-1]["final_text"]
    assert result["presentation"]["model_text_phase"]=="BEFORE_CONTROLLER_CONTINUATION"
    assert verify_continuation(r,rows,a.calls,requirement=OBS)=={1}
    with pytest.raises(Exception,match="already recorded"):
        c.run_turn(a,turn_id=r["turn_id"],completion_requirement=OBS,
            resource_limits=ResourceLimits(),task_is_active=lambda: True)


def test_latest_mapping_without_exposed_latest_id(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    c,r,rows,a,w=run(tmp_path,mem,[lookup(crate_event(mem),"past"),stop()],req=TEMPORAL)
    assert r["cmin"]["selected"]["operation_kind"]=="inspect_latest_observation"
    assert r["cmin"]["selected"]["source"]["event_id"] is None
    assert r["cmin"]["remaining_completion"]["information_requirement_satisfied"]
    assert rows[-1]["outcome"]["result"]["records"][0]["event_id"] not in a.allowed_ids
    result=build_cognitive_result(c,r,requirement=TEMPORAL,research_calls=a.calls)
    assert len(result["evidence"]["facts"])==2


@pytest.mark.parametrize("kind",["FINAL","SAFETY","CANCELLED"])
def test_explicit_non_uncertainty_preserves_stop(tmp_path,monkeypatch,kind):
    mem=memory(tmp_path,monkeypatch)
    c,r,rows,a,w=run(tmp_path,mem,[stop(kind)])
    assert r["status"]=="STOPPED" and r["cmin"]["attempts"]==0
    assert r["cmin"]["decision"]=="NOT_UNCERTAINTY_STOP" and len(w.requests)==1
    verify_continuation(r,rows,a.calls)


@pytest.mark.parametrize("response",[completion(content="I am uncertain"),
    completion(content='{"stop":"UNCERTAIN","answer":"x","extra":true}'),
    completion(content='{"stop":"UNCERTAIN","stop":"FINAL","answer":"x"}')])
def test_plain_or_malformed_stop_is_not_semantic_guess(tmp_path,monkeypatch,response):
    mem=memory(tmp_path,monkeypatch)
    _,r,_,_,w=run(tmp_path,mem,[response])
    assert r["cmin"]["attempts"]==0 and len(w.requests)==1


@pytest.mark.parametrize("value",[False,None,"yes"])
def test_cancelled_or_unknown_task_blocks_read(tmp_path,monkeypatch,value):
    mem=memory(tmp_path,monkeypatch)
    _,r,_,_,w=run(tmp_path,mem,[stop()],active=lambda:value)
    assert r["cmin"]["attempts"]==0 and len(w.requests)==1
    assert r["cmin"]["decision"] in ("TASK_CANCELLED","TASK_STATE_UNKNOWN")


def test_cancellation_after_admission_consumes_attempt_without_dispatch(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch);values=iter([True,False])
    c,r,rows,a,_=run(tmp_path,mem,[stop()],active=lambda:next(values))
    assert r["cmin"]["attempts"]==1 and not r["cmin"]["service_started"]
    assert rows[-1]["outcome"]["status"]=="REJECTED"
    verify_continuation(r,rows,a.calls)


@pytest.mark.parametrize("req",[CompletionRequirement("no_service_read"),CompletionRequirement("empty_search",query="elephant")])
def test_no_service_and_empty_search_do_not_repair(tmp_path,monkeypatch,req):
    mem=memory(tmp_path,monkeypatch)
    _,r,_,_,_=run(tmp_path,mem,[stop()],req=req)
    assert r["cmin"]["attempts"]==0


@pytest.mark.parametrize("mode",["off","unknown","multiple","parameters","unpermitted","truncated"])
def test_formal_selection_fail_closed(tmp_path,monkeypatch,mode):
    mem=memory(tmp_path,monkeypatch)
    ctx=mem.context_for_cognition(memory_enabled=mode!="off")
    ctx["context_snapshot_id"]="ctx-test"
    req=OBS
    if mode=="unknown":req=CompletionRequirement("verified_observation",("lab.item.unknown",))
    if mode in ("multiple","parameters","unpermitted"):
        row=next(r for r in ctx["entities"] if r["entity_ref"]==CRATE)
        if mode=="multiple":ctx["entities"].append({**row,"last_seen_event_id":"ev_other"})
        if mode=="parameters":row["last_seen_event_id"]=""
        if mode=="unpermitted":row["category"]="surface"
    if mode=="truncated":ctx["truncated"]=True
    selected,_=select_read(req,ctx,[],latest_enabled=True,turn_id="t")
    assert selected is None


@pytest.mark.parametrize("mode",["calls","output","input","length","usage","transport"])
def test_resource_or_generation_failures_never_repair(tmp_path,monkeypatch,mode):
    mem=memory(tmp_path,monkeypatch);response=stop();limits=ResourceLimits()
    if mode=="calls":limits=ResourceLimits(max_calls=1)
    if mode=="output":limits=ResourceLimits(max_reported_output_tokens=256)
    if mode=="input":response["usage"]["prompt_tokens"]=8193
    if mode=="length":response["choices"][0]["finish_reason"]="length"
    if mode=="usage":response.pop("usage")
    if mode=="transport":response=None
    _,r,rows,_,w=run(tmp_path,mem,[response],limits=limits)
    assert len(w.requests)==1 and not r.get("cmin",{}).get("attempts")
    assert all(x["outcome"]["status"]=="REJECTED" for x in rows)


@pytest.mark.parametrize("failure",["error","hash","wrong_entity","stale"])
def test_failed_or_inapplicable_read_is_not_verified(tmp_path,monkeypatch,failure):
    import labs.virtual_anima_lab.python.cognition.coordinator as module
    mem=memory(tmp_path,monkeypatch);original=module._read_only_result
    def changed(*args,**kw):
        if failure=="error":raise OSError("controlled service fault")
        result=original(*args,**kw)
        if failure=="hash":result["records"][0]["raw_sha256"]="forged"
        if failure=="wrong_entity":result["records"][0]["entities_observed"]=[]
        if failure=="stale":result["records"][0]["sample_id"]="worldobs:foreign:1:1"
        return result
    monkeypatch.setattr(module,"_read_only_result",changed)
    c,r,rows,a,w=run(tmp_path,mem,[stop()])
    assert r["cmin"]["attempts"]==1 and len(w.requests)==1
    assert r["cmin"]["verification_status"]=="NOT_VERIFIED"
    assert r["cmin"]["read_diagnostic"]["authority"]=="DIAGNOSTIC_NOT_EVIDENCE"
    if failure != "error":
        assert r["cmin"]["read_diagnostic"]["result"] is not None
    result=build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls)
    assert not result["evidence"]["facts"] and result["information"]["status"]=="INCOMPLETE"
    verify_continuation(r,rows,a.calls)


def test_unavailable_operation_retains_partial_verified_fact(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    c,r,rows,a,_=run(tmp_path,mem,[lookup(crate_event(mem),"past"),stop()],req=TEMPORAL,latest=False)
    result=build_cognitive_result(c,r,requirement=TEMPORAL,research_calls=a.calls)
    assert r["cmin"]["attempts"]==0
    assert len(result["evidence"]["facts"])==1 and result["information"]["status"]=="INCOMPLETE"
    assert result["consumer_view"]["information"]["missing_units"]


def test_baseline_unchanged_without_cmin_contract(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    _,r,rows,a,w=run(tmp_path,mem,[completion(content="uncertain"),lookup(crate_event(mem),"raw"),completion(content="done")],cmin=False)
    assert len(w.requests)==3 and "cmin" not in r
    assert "uncertainty_stop" not in a.calls[0]
    assert "cognitive_stop" not in w.requests[0]["messages"][0]["content"]
    assert all("controller_origin" not in row["outcome"] for row in rows)


def test_export_reconstruction_and_tampering(tmp_path,monkeypatch):
    from labs.virtual_anima_lab.python.lifecycle import e26_reproducibility as f
    from labs.virtual_anima_lab.python.lifecycle.e26b_cognitive_suite import CASES,assess
    mem=memory(tmp_path,monkeypatch);case=next(c for c in CASES if c["id"]=="C01")
    c,r,rows,a,_=run(tmp_path,mem,[search(),stop()],task=case["task"])
    out=tmp_path/"export";out.mkdir();raw=f.export_raw(mem,out,7)
    hybrid=build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls)
    aggregate={**assess(case,r,rows,a.calls),"variant":"cmin/0.1","case":"C01","seed":7,
               "memory_enabled":True,"task":case["task"],"cognitive_result":hybrid,
               "information_completion":hybrid["information"]["completion"]}
    f.export_case(out,7,"C01",r,rows,a.calls,raw,result=aggregate)
    fixture=f.read_json(out/"case-7-C01.json")
    assert f.verify_case(fixture,raw,require_native=True,require_cognitive_result=True)==2
    from labs.virtual_anima_lab.python.lifecycle.e26_r941_experiments import recorded_trajectory
    replay=recorded_trajectory(fixture,raw,output=tmp_path/"replay",task=case["task"],requirement=OBS,max_steps=4,
        adapter_flags={"temporal":True,"compact_temporal":True,"latest_observation":True,"uncertainty_stop":True},
        coordinator_flags={"latest_observation":True,"cmin":True},task_is_active=lambda:True)
    assert replay["status"]=="MATCHED"
    for key,value in [("attempts",2),("schema","unknown"),("verification_status","NOT_VERIFIED"),
                      ("additional_model_calls",1),("selected",None)]:
        forged=deepcopy(fixture);forged["turn"]["cmin"][key]=value
        with pytest.raises(ValueError):f.verify_case(forged,raw,require_native=True,require_cognitive_result=True)
    forged=deepcopy(fixture);del forged["turn"]["cmin"]
    with pytest.raises(ValueError):f.verify_case(forged,raw,require_native=True)


def test_shared_source_for_two_formal_units_is_one_read(tmp_path,monkeypatch):
    import tests.test_e25a_cognition as fixtures
    from labs.virtual_anima_lab.python.lifecycle.egocentric import EgocentricView
    original=fixtures.view
    def paired_view(seq, *, visible):
        data=original(seq,visible=visible).as_dict()
        if visible:
            data["readings"].append({**data["readings"][-1],"entity_ref":"lab.obstacle.shortcut","category":"obstacle","properties":{}})
        return EgocentricView(data)
    monkeypatch.setattr(fixtures,"view",paired_view)
    mem=memory(tmp_path,monkeypatch)
    crate=next(x for x in mem.world_model()["entities"] if x["entity_ref"]==CRATE)
    other=next(x["entity_ref"] for x in mem.world_model()["entities"]
               if x["entity_ref"]!=CRATE and x["last_seen_event_id"]==crate["last_seen_event_id"] and x["category"]!="surface")
    req=CompletionRequirement("verified_observation",(CRATE,other))
    c,r,rows,a,_=run(tmp_path,mem,[stop()],req=req)
    assert r["cmin"]["attempts"]==1 and len(rows[-1]["outcome"]["result"]["records"])==1
    result=build_cognitive_result(c,r,requirement=req,research_calls=a.calls)
    assert len(result["evidence"]["facts"])==2


def test_no_autoread_when_both_temporal_operations_are_needed(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    _,r,_,_,_=run(tmp_path,mem,[stop()],req=TEMPORAL)
    assert r["cmin"]["attempts"]==0 and r["cmin"]["decision"]=="MULTIPLE_OPERATIONS_REQUIRED"


def test_task_cancelled_after_read_does_not_publish_new_fact(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch);states=iter([True,True,False])
    c,r,rows,a,_=run(tmp_path,mem,[stop()],active=lambda:next(states))
    assert r["cmin"]["attempts"]==1 and r["cmin"]["service_started"]
    assert rows[-1]["outcome"]["status"]=="REJECTED" and "result" not in rows[-1]["outcome"]
    assert not build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls)["evidence"]["facts"]


def test_context_changes_after_stop_no_service_dispatch(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch);original=mem.context_for_cognition;count=0
    def changed(*args,**kw):
        nonlocal count
        count+=1
        value=original(*args,**kw)
        return {**value,"stale_test":True} if count>=4 else value
    monkeypatch.setattr(mem,"context_for_cognition",changed)
    _,r,rows,_,_=run(tmp_path,mem,[stop()])
    assert r["cmin"]["attempts"]==1 and not r["cmin"]["service_started"]
    assert rows[-1]["outcome"]["reason_code"]=="STALE_CONTEXT"


def test_absent_catalog_permission_blocks_matching_source(tmp_path,monkeypatch):
    from anima.agent.tools import ToolRegistry
    mem=memory(tmp_path,monkeypatch)
    registry=ToolRegistry([d for d in lab_registry().list_descriptors() if d.name!="lookup_raw_evidence"])
    _,r,_,_,_=run(tmp_path,mem,[stop()],registry=registry)
    assert r["cmin"]["attempts"]==0 and r["cmin"]["decision"]=="OPERATION_UNAVAILABLE"


def test_explicit_contract_and_activity_guard_required(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch);wire=Fake(stop())
    a=NativeLabAdapter(base_url="http://127.0.0.1:8085",model="test",task="task",trace_path=tmp_path/"calls",transport=wire)
    c=E25LabCognitiveCoordinator(mem,cmin=True)
    with pytest.raises(ValueError,match="explicit stop contract"):
        c.run_turn(a,turn_id="t",completion_requirement=OBS,resource_limits=ResourceLimits())
    assert not wire.requests
    with pytest.raises(ValueError):E25LabCognitiveCoordinator(mem,cmin=True,policy_profile="r945/0.1")


def test_resealed_origin_does_not_bypass_formal_admission(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    _,r,rows,a,_=run(tmp_path,mem,[stop()])
    for key,value in [("selected",None),("remaining_calls",0),("activity_checks",[False,True,True]),
                      ("initial_completion",{}),("service_started",False),("budget_before",{})]:
        report=deepcopy(r);trace=deepcopy(rows)
        report["cmin"][key]=value
        trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
        report["outcomes"]=[row["outcome"] for row in trace]
        with pytest.raises((ValueError,KeyError,TypeError)):
            verify_continuation(report,trace,a.calls)
    report=deepcopy(r);trace=deepcopy(rows);calls=deepcopy(a.calls)
    content=json.dumps({"stop":"SAFETY","answer":"unsafe"})
    calls[-1]["final_text"]=content;calls[-1]["raw_response"]["choices"][0]["message"]["content"]=content
    report["cmin"]["stop_response_sha256"]=digest(calls[-1]["raw_response"])
    trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
    report["outcomes"]=[row["outcome"] for row in trace]
    with pytest.raises(ValueError):verify_continuation(report,trace,calls)


def test_elapsed_limit_after_read_rejects_new_result(tmp_path,monkeypatch):
    import labs.virtual_anima_lab.python.cognition.resource_budget as budgets
    import labs.virtual_anima_lab.python.cognition.coordinator as module
    mem=memory(tmp_path,monkeypatch);spent=False;original=module._read_only_result
    monkeypatch.setattr(budgets.ResourceBudget,"_elapsed",lambda self:60001 if spent else 0)
    def read(*args,**kw):
        nonlocal spent
        result=original(*args,**kw);spent=True;return result
    monkeypatch.setattr(module,"_read_only_result",read)
    c,r,rows,a,_=run(tmp_path,mem,[stop()])
    assert r["cmin"]["attempts"]==1 and r["cmin"]["service_started"]
    assert rows[-1]["outcome"]["status"]=="REJECTED"
    assert not build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls)["evidence"]["facts"]
    verify_continuation(r,rows,a.calls)


def test_context_read_error_is_retained_without_service_retry(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch);original=mem.context_for_cognition;count=0
    def unavailable(*args,**kw):
        nonlocal count
        count+=1
        if count==4:raise OSError("controlled context failure")
        return original(*args,**kw)
    monkeypatch.setattr(mem,"context_for_cognition",unavailable)
    _,r,rows,_,w=run(tmp_path,mem,[stop()])
    assert len(w.requests)==1 and r["status"]=="STOPPED"
    assert r["cmin"]["attempts"]==1 and not r["cmin"]["service_started"]
    assert rows[-1]["outcome"]["reason_code"]=="CONTEXT_UNAVAILABLE"


def test_cmin_cannot_expand_budgets_or_retry_modes(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    for kw in ({"max_steps":5},{"error_feedback":True}):
        with pytest.raises(ValueError):E25LabCognitiveCoordinator(mem,cmin=True,**kw)
    with pytest.raises(ValueError,match="cannot increase"):
        run(tmp_path,mem,[stop()],limits=ResourceLimits(max_calls=5))


def test_no_service_has_no_fictitious_journal_step(tmp_path,monkeypatch):
    from labs.virtual_anima_lab.python.lifecycle.e26b_cognitive_suite import CASES,assess
    mem=memory(tmp_path,monkeypatch);case=next(c for c in CASES if c["id"]=="C09")
    _,r,rows,a,_=run(tmp_path,mem,[stop("FINAL","4")],req=CompletionRequirement("no_service_read"),task=case["task"])
    assert rows==[] and r["outcomes"]==[] and r["cmin"]["attempts"]==0
    assert assess(case,r,rows,a.calls)["strict_operation_gate_pass"]


def test_requirement_and_context_tampering_cannot_reseal_task_binding(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    _,r,rows,a,_=run(tmp_path,mem,[stop()])
    report=deepcopy(r);report["cmin"]["task_binding"]["task_sha256"]="0"*64
    trace=deepcopy(rows);trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
    with pytest.raises(ValueError):verify_continuation(report,trace,a.calls)
    with pytest.raises(ValueError,match="requirement mismatch"):
        verify_continuation(r,rows,a.calls,requirement=TEMPORAL)
    report=deepcopy(r);report["cmin"]["context_snapshot"]["epoch"]=2
    trace=deepcopy(rows);trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
    with pytest.raises(ValueError):verify_continuation(report,trace,a.calls)


def test_model_claims_cannot_be_promoted_after_controller_read(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    c,r,_,a,_=run(tmp_path,mem,[stop()])
    with pytest.raises(ValueError,match="no post-read"):
        build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls,claim_phase="research")


def test_canonical_set_catalog_and_boolean_origin_fields(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    _,r,rows,a,_=run(tmp_path,mem,[stop()],sets=True)
    assert verify_continuation(r,rows,a.calls)=={0}
    for key in ("stop_model_call_index","attempts","service_limit","additional_model_calls"):
        report=deepcopy(r);trace=deepcopy(rows);report["cmin"][key]=False
        trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
        with pytest.raises(ValueError):verify_continuation(report,trace,a.calls)


def test_imported_resource_limits_and_usage_cannot_be_inflated(tmp_path,monkeypatch):
    mem=memory(tmp_path,monkeypatch)
    _,r,rows,a,_=run(tmp_path,mem,[stop()])
    report=deepcopy(r);trace=deepcopy(rows)
    for snap in (report["cmin"]["budget_before"],report["cmin"]["budget_after"],report["resource_budget"]):
        snap["limits"]["max_calls"]=5
    trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
    with pytest.raises(ValueError,match="ceilings"):verify_continuation(report,trace,a.calls)
    report=deepcopy(r);trace=deepcopy(rows)
    for snap in (report["cmin"]["budget_before"],report["cmin"]["budget_after"],report["resource_budget"]):
        snap["reported_input_tokens"]=0
    trace[-1]["outcome"]["controller_origin"]["decision_sha256"]=decision_digest(report["cmin"])
    with pytest.raises(ValueError,match="usage totals"):verify_continuation(report,trace,a.calls)


def test_cmin_preserves_core_memory_and_captured_raw_bytes(tmp_path,monkeypatch):
    from contextlib import closing
    import hashlib
    mem=memory(tmp_path,monkeypatch)
    protected=[p for p in tmp_path.iterdir() if p.is_file() and p.name in (
        'identity.json','state.json','events.jsonl','memory.db','internal_state.db','core_state.db','core_work.db','tasks.db')]
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    with closing(mem._connect()) as db:
        raw_before=[tuple(r) for r in db.execute('SELECT * FROM e24_raw ORDER BY sample_seq')]
    c,r,_,a,_=run(tmp_path,mem,[stop()])
    assert r['cmin']['attempts']==1 and build_cognitive_result(c,r,requirement=OBS,research_calls=a.calls)['evidence']['facts']
    assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    with closing(mem._connect()) as db:
        assert raw_before==[tuple(r) for r in db.execute('SELECT * FROM e24_raw ORDER BY sample_seq')]
