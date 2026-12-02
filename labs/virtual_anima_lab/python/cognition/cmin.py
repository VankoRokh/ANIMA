"""C-min/0.1: one controller-origin read after an explicit uncertainty stop.

Only existing formal obligations and exposed metadata are mapped. No semantic
prose classification, hidden Raw discovery, native-call impersonation or retry.
The runtime and exported verifier share this narrow contract; not authenticity.
"""
from copy import deepcopy
import hashlib
import math

from anima.agent.native_tools import canonical, strict_json
from anima.agent.generation_termination import classify_termination
from .completion import CompletionRequirement, evaluate_completion
from .contracts import CognitiveStepProposal, SCHEMA as PROPOSAL_SCHEMA
from .source_policy import TurnSourcePolicy, E25CognitionError

SCHEMA = "anima.lab.cmin_continuation/0.1"
SERVICE_LIMIT = 4
STOP_INSTRUCTION = (
    ' For a text stop use exactly one JSON object with keys "stop" and "answer". '
    'stop must be "UNCERTAIN" only when information is insufficient, "FINAL" '
    'for a completed answer, "SAFETY" for a safety refusal, or "CANCELLED" '
    'for an explicit cancellation. answer must be a nonempty brief string. '
    'This envelope does not verify any assertion or grant tool permissions.'
)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def decision_digest(marker):
    """Seal decision semantics; known clock diagnostics are manifest-bound separately."""
    value = deepcopy(marker)
    value.pop("continuation_elapsed_ms", None)
    for name in ("budget_before", "budget_after"):
        if type(value.get(name)) is dict:
            value[name].pop("elapsed_ms", None)
    return digest(value)


def stop_kind(call):
    """Require a valid, correlated text terminal, not a lexical uncertainty guess."""
    try:
        choice = call["raw_response"]["choices"]
        if len(choice) != 1:
            return None
        choice = choice[0]
        msg = choice["message"]
        if (call.get("uncertainty_stop") is not True
                or call.get("valid") is not True or call.get("transport_ok") is not True
                or call.get("proposal") is not None or msg["role"] != "assistant"
                or msg.get("tool_calls", []) != []
                or choice["finish_reason"] != call.get("finish_reason")
                or classify_termination(choice["finish_reason"], wire="chat_completion") != "TEXT_COMPLETE"
                or msg["content"] != call.get("final_text")
                or type(msg["content"]) is not str or len(msg["content"].encode()) > 8192
                or not call["request"]["messages"][0]["content"].endswith(STOP_INSTRUCTION)):
            return None
        obj = strict_json(msg["content"])
        if (type(obj) is not dict or set(obj) != {"stop", "answer"}
                or type(obj["answer"]) is not str or not obj["answer"].strip()
                or len(obj["answer"]) > 2048
                or obj["stop"] not in ("UNCERTAIN", "FINAL", "SAFETY", "CANCELLED")):
            return None
        return obj["stop"]
    except (ValueError, TypeError, KeyError, IndexError):
        return None


def completion(requirement, context, records, turn_id):
    return evaluate_completion(requirement, {
        "turn_id": turn_id, "context_snapshot_id": context["context_snapshot_id"],
        "status": "STOPPED", "outcomes": [r["outcome"] for r in records]}, records)


def select_read(requirement, context, records, *, latest_enabled, turn_id):
    """Unique formal mapping; no task strings, case IDs or evaluator labels."""
    before = completion(requirement, context, records, turn_id)
    if before["information_requirement_satisfied"]:
        return None, "ALREADY_SATISFIED"
    if requirement.kind not in ("verified_observation", "historical_and_latest_observation"):
        return None, "UNSUPPORTED_REQUIREMENT"
    if context.get("truncated") is not False or context.get("unresolved_focus_refs"):
        return None, "INCOMPLETE_CONTEXT"
    if any(r["outcome"]["status"] != "COMPLETED" for r in records):
        return None, "PRIOR_REJECTION"
    try:
        policy = TurnSourcePolicy(context)
    except (E25CognitionError, KeyError, TypeError, ValueError):
        return None, "SOURCE_PARAMETERS_UNAVAILABLE"
    metadata = list(context["entities"])
    for record in records:
        kind, result = record["proposal"]["operation_kind"], record["outcome"]["result"]
        policy.record_completed(kind, result)
        if kind == "retrieve_memory":
            metadata.extend(result["records"])
    # Initial surface records are not exposed by NativeLabAdapter.
    visible = {r["last_seen_event_id"] for r in context["entities"]
               if r["category"] != "surface"}
    visible.update(r["last_seen_event_id"] for rec in records
                   if rec["proposal"]["operation_kind"] == "retrieve_memory"
                   for r in rec["outcome"]["result"]["records"])
    temporal = requirement.kind == "historical_and_latest_observation"
    bindings = set()
    for entity in before["missing_entities"]:
        candidates = {(r.get("last_seen_event_id"), r.get("last_seen_sample"))
                      for r in metadata if r.get("entity_ref") == entity
                      and (not temporal or r.get("last_seen_sample") != context["latest_sample_id"])}
        if len(candidates) != 1:
            return None, "AMBIGUOUS_SOURCE" if candidates else "SOURCE_UNAVAILABLE"
        event, sample = next(iter(candidates))
        if not event or not sample:
            return None, "SOURCE_PARAMETERS_UNAVAILABLE"
        if event not in visible or policy.exposed_bindings().get(event) != sample:
            return None, "SOURCE_NOT_PERMITTED"
        bindings.add((event, sample))
    latest_missing = temporal and before["latest_source"] is None
    if len(bindings) > 1 or (bindings and latest_missing):
        return None, "MULTIPLE_OPERATIONS_REQUIRED"
    if bindings:
        event, sample = next(iter(bindings))
        selected = {"operation_kind": "lookup_raw_evidence", "arguments": {"event_ids": [event]},
                    "source": {"event_id": event, "sample_id": sample}}
    elif latest_missing and latest_enabled:
        selected = {"operation_kind": "inspect_latest_observation", "arguments": {},
                    "source": {"event_id": None, "sample_id": context["latest_sample_id"]}}
    else:
        return None, "OPERATION_UNAVAILABLE"
    return selected, "UNIQUE_FORMAL_PATH"


def _activity(provider):
    try:
        value = provider()
        return value if type(value) is bool else None
    except Exception:
        return None


def continue_once(coordinator, adapter, *, turn_id, context, base, frozen, focus_refs,
                  memory_enabled, requirement, budget, sources, outcomes,
                  task_is_active, remaining_calls):
    records = coordinator.decision_records(turn_id)
    if any("controller_origin" in r["outcome"] for r in records):
        raise ValueError("C-min decision already recorded; no repeated attempt")
    call = adapter.calls[-1]
    step = len(records)
    before = completion(requirement, context, records, turn_id)
    selected, selection_reason = select_read(requirement, context, records,
        latest_enabled=coordinator._latest_observation, turn_id=turn_id)
    active = _activity(task_is_active)
    snapshot = budget.snapshot()
    marker = {"schema": SCHEMA, "origin": "CONTROLLER", "context_snapshot": deepcopy(context),
              "task_binding": {"authority":"TRUSTED_CALLER_REQUIREMENT", "turn_id":turn_id,
                               "task_sha256":digest(adapter.task), "requirement_sha256":digest(before["requirement"])},
              "requirement": deepcopy(before["requirement"]),
              "initial_completion": before, "selected": selected, "selection_reason": selection_reason,
              "stop_model_call_index": len(adapter.calls) - 1,
              "stop_request_sha256": digest(call["request"]),
              "stop_response_sha256": digest(call["raw_response"]),
              "remaining_calls": remaining_calls, "max_model_steps": coordinator._max_steps, "latest_enabled": coordinator._latest_observation,
              "activity_checks": [active], "budget_before": snapshot,
              "attempts": 0, "service_started": False, "additional_model_calls": 0,
              "service_limit": SERVICE_LIMIT, "error_type": None}
    reason = None
    if stop_kind(call) != "UNCERTAIN":
        reason = "NOT_UNCERTAINTY_STOP"
    elif active is not True:
        reason = "TASK_CANCELLED" if active is False else "TASK_STATE_UNKNOWN"
    elif budget.check_next() or remaining_calls <= 0:
        reason = "RESOURCE_LIMIT"
    elif len(records) >= SERVICE_LIMIT:
        reason = "SERVICE_LIMIT"
    elif selected is None:
        reason = selection_reason
    if reason is None:
        try:
            descriptor, args = adapter.catalog.decode(selected["operation_kind"], canonical(selected["arguments"]))
            if descriptor.effect_class != "read_only" or descriptor.version != "1" or args != selected["arguments"]:
                reason = "OPERATION_NOT_READ_ONLY"
            if selected["operation_kind"] == "lookup_raw_evidence" and not (
                    sources.permits(args["event_ids"]) and set(args["event_ids"]) <= adapter.allowed_ids):
                reason = "SOURCE_NOT_PERMITTED"
        except (ValueError, TypeError, KeyError):
            reason = "OPERATION_UNAVAILABLE"
    proposal = None
    if reason is None:
        proposal = CognitiveStepProposal({"schema": PROPOSAL_SCHEMA,
            "proposal_id": f"cpr_{turn_id}_{step}", "turn_id": turn_id,
            "context_snapshot_id": context["context_snapshot_id"],
            "operation_kind": selected["operation_kind"], "arguments": selected["arguments"],
            "expected_information": "C-min/0.1 formal prerequisite read; controller origin"}).as_dict()
        marker["attempts"] = 1  # Consumed before admission/dispatch, including failure.
    if proposal is None:
        # An abstention is report metadata, not a fictitious rejected tool step.
        marker.update(decision=reason, verification_status="NOT_VERIFIED",
                      remaining_completion=deepcopy(before), budget_after=budget.snapshot())
        marker["continuation_elapsed_ms"] = max(0, marker["budget_after"]["elapsed_ms"] - snapshot["elapsed_ms"])
        return marker
    coordinator._record(turn=turn_id, step=step, context=frozen,
        proposal_id=proposal["proposal_id"] if proposal else None,
        op=proposal["operation_kind"] if proposal else None,
        proposal=canonical(proposal) if proposal else None,
        admission="ADMITTED" if proposal else "REJECTED",
        reason="POLICY_READ_ONLY" if proposal else "CMIN_ABSTAIN")
    output = {"schema": "anima.lab.cognitive_outcome/0.1", "status": "REJECTED",
              "reason_code": reason or "SERVICE_REJECTED", "step_index": step,
              "proposal_id": proposal["proposal_id"] if proposal else None}
    if proposal:
        output["operation_kind"] = proposal["operation_kind"]
        marker["activity_checks"].append(_activity(task_is_active))
        try:
            fresh = coordinator._memory.context_for_cognition(focus_refs=focus_refs, memory_enabled=memory_enabled)
        except Exception as error:
            marker["error_type"] = type(error).__name__
            fresh = None
        if marker["activity_checks"][-1] is not True:
            output["reason_code"] = "TASK_CANCELLED_OR_UNKNOWN"
        elif fresh is None:
            output["reason_code"] = "CONTEXT_UNAVAILABLE"
        elif canonical(fresh) != base:
            output["reason_code"] = "STALE_CONTEXT"
        elif budget.check_next():
            output["reason_code"] = "RESOURCE_LIMIT"
        else:
            marker["service_started"] = True
            marker["read_diagnostic"] = {"authority":"DIAGNOSTIC_NOT_EVIDENCE"}
            try:
                output, candidates = coordinator._verified_read(
                    proposal, step=step, context=context, base=base, focus_refs=focus_refs,
                    memory_enabled=memory_enabled, sources=sources, controlled=True,
                    checked_prior=records, diagnostics=marker["read_diagnostic"])
                marker["verification_candidates"] = candidates
            except Exception as error:
                marker["error_type"] = type(error).__name__
                marker["read_diagnostic"]["error_type"] = type(error).__name__
                output["reason_code"] = "SERVICE_ERROR"
            marker["activity_checks"].append(_activity(task_is_active))
            if marker["activity_checks"][-1] is not True or budget.check_next():
                output = {"schema": "anima.lab.cognitive_outcome/0.1", "status": "REJECTED",
                    "reason_code": "TASK_CANCELLED_OR_RESOURCE_LIMIT", "step_index": step,
                    "proposal_id": proposal["proposal_id"], "operation_kind": proposal["operation_kind"]}
    marker["decision"] = output["reason_code"]
    marker["verification_status"] = "VERIFIED_SOURCE_READ" if output["status"] == "COMPLETED" else "NOT_VERIFIED"
    marker["budget_after"] = budget.snapshot()
    marker["continuation_elapsed_ms"] = max(0, marker["budget_after"]["elapsed_ms"] - snapshot["elapsed_ms"])
    # Marker is derived before finalization; the pending operation is never re-read.
    prospective = {"turn_id": turn_id, "step_index": step, "context_snapshot": context,
                   "proposal": proposal, "admission": "ADMITTED" if proposal else "REJECTED", "outcome": output}
    marker["remaining_completion"] = completion(requirement, context, records + [prospective], turn_id)
    output["controller_origin"] = {"schema": SCHEMA, "decision_sha256": decision_digest(marker)}
    coordinator._finalize(turn_id, step, output)
    outcomes.append(output)
    if output["status"] == "COMPLETED":
        sources.record_completed(proposal["operation_kind"], output["result"])
    return marker


def verify_continuation(report, records, calls, *, requirement=None):
    """Reconstruct controller attribution before exempting a native journal row."""
    marked = [i for i, r in enumerate(records) if "controller_origin" in r["outcome"]]
    marker = report.get("cmin")
    if marker is None:
        if marked:
            raise ValueError("controller origin without C-min contract")
        return set()
    if (type(marker) is not dict or marker.get("schema") != SCHEMA
            or marker.get("origin") != "CONTROLLER"
            or type(marker.get("latest_enabled")) is not bool
            or type(marker.get("additional_model_calls")) is not int
            or type(marker.get("remaining_calls")) is not int
            or type(marker.get("stop_model_call_index")) is not int
            or type(marker.get("service_started")) is not bool
            or type(marker.get("service_limit")) is not int
            or type(marker.get("activity_checks")) is not list
            or any(v is not None and type(v) is not bool for v in marker["activity_checks"])
            or type(marker.get("max_model_steps")) is not int or not 1 <= marker["max_model_steps"] <= 4
            or report["status"] != "STOPPED" or report.get("claim_projection") is not None
            or marker.get("additional_model_calls") != 0
            or type(marker.get("attempts")) is not int or marker["attempts"] not in (0, 1)
            or marker.get("service_limit") != SERVICE_LIMIT or report.get("control") is not None):
        raise ValueError("invalid C-min contract")
    if marked != ([len(records)-1] if marker["attempts"] else []):
        raise ValueError("C-min journal origin count mismatch")
    i = len(records)-1 if marker["attempts"] else len(records)
    record = records[i] if marker["attempts"] else None
    prior = records[:i]
    ctx = marker["context_snapshot"]
    if record is not None and ctx != record["context_snapshot"]:
        raise ValueError("controller context mismatch")
    base = {key:value for key,value in ctx.items() if key != "context_snapshot_id"}
    if (ctx["context_snapshot_id"] != report["context_snapshot_id"]
            or ctx["context_snapshot_id"] != "ctx_" + digest(base)
            or any(r["context_snapshot"] != ctx for r in records)):
        raise ValueError("C-min Context fingerprint mismatch")
    req = CompletionRequirement(marker["requirement"]["kind"], tuple(marker["requirement"]["entities"]), marker["requirement"]["query"])
    if requirement is not None and req != requirement:
        raise ValueError("C-min requirement mismatch")
    if (not calls or marker["stop_model_call_index"] != len(calls)-1
            or marker["stop_request_sha256"] != digest(calls[-1]["request"])
            or marker["stop_response_sha256"] != digest(calls[-1]["raw_response"])
            or calls[-1]["step_index"] != i
            or (record is not None and record["outcome"]["controller_origin"] != {"schema":SCHEMA,"decision_sha256":decision_digest(marker)})
            or marker["initial_completion"] != completion(req,ctx,prior,report["turn_id"])
            or marker["remaining_completion"] != completion(req,ctx,records,report["turn_id"])):
        raise ValueError("C-min stop/requirement/journal binding mismatch")
    if marker["remaining_calls"] != marker["max_model_steps"] - len(calls):
        raise ValueError("C-min model-step budget mismatch")
    task = strict_json(calls[-1]["request"]["messages"][1]["content"])["task"]
    if marker["task_binding"] != {"authority":"TRUSTED_CALLER_REQUIREMENT", "turn_id":report["turn_id"],
            "task_sha256":digest(task),"requirement_sha256":digest(marker["requirement"])}:
        raise ValueError("C-min task/requirement binding mismatch")
    selected, reason = select_read(req,ctx,prior,latest_enabled=marker["latest_enabled"],turn_id=report["turn_id"])
    if marker["selected"] != selected or marker["selection_reason"] != reason:
        raise ValueError("C-min selection cannot be reconstructed")
    for key in ("continuation_elapsed_ms",):
        if type(marker[key]) not in (int,float) or not math.isfinite(marker[key]) or marker[key] < 0:
            raise ValueError("invalid C-min resource cost")
    snapshots = [marker["budget_before"],marker["budget_after"],report["resource_budget"]]
    stable = [{k:v for k,v in snap.items() if k != "elapsed_ms"} for snap in snapshots]
    if any(canonical(snap) != canonical(stable[0]) for snap in stable[1:]):
        raise ValueError("C-min changed model budget")
    times = [snap["elapsed_ms"] for snap in snapshots]
    if (any(type(v) not in (int,float) or not math.isfinite(v) or v < 0 for v in times)
            or times != sorted(times)
            or not math.isclose(marker["continuation_elapsed_ms"], times[1]-times[0], abs_tol=1e-6)):
        raise ValueError("C-min timing boundary mismatch")
    from .resource_budget import ResourceLimits
    limits = ResourceLimits(**marker["budget_before"]["limits"])
    if any(getattr(limits, field) > getattr(ResourceLimits(), field)
           for field in ("max_calls","max_reported_input_tokens","max_reported_output_tokens","max_elapsed_ms")):
        raise ValueError("C-min imported limits exceed prototype ceilings")
    totals = {"input_tokens":0,"output_tokens":0}
    for call in calls:
        for field, raw_field in (("input_tokens","prompt_tokens"),("output_tokens","completion_tokens")):
            value = call.get(field)
            if type(value) is not int or value < 0 or call["raw_response"]["usage"].get(raw_field) != value:
                raise ValueError("C-min usage not bound to wire")
            totals[field] += value
    if (totals["input_tokens"] != marker["budget_before"]["reported_input_tokens"]
            or totals["output_tokens"] != marker["budget_before"]["reported_output_tokens"]):
        raise ValueError("C-min reported usage totals mismatch")
    if marker["budget_after"]["reserved_calls"] != len(calls):
        raise ValueError("additional C-min inference")
    if not marker["attempts"]:
        if marker["service_started"] is not False or marker["verification_status"] != "NOT_VERIFIED":
            raise ValueError("C-min abstention contains service attempt")
        return set()
    out=record["outcome"];proposal=record["proposal"]
    if marker["decision"] != out["reason_code"] or (out["status"] == "COMPLETED") != (marker["verification_status"] == "VERIFIED_SOURCE_READ"):
        raise ValueError("C-min verification/result contradiction")
    if marker["attempts"]:
        if (selected is None or stop_kind(calls[-1]) != "UNCERTAIN" or marker["activity_checks"][0] is not True
                or marker["remaining_calls"] <= 0 or i >= SERVICE_LIMIT
                or record["admission"] != "ADMITTED" or proposal is None
                or proposal["proposal_id"] != f'cpr_{report["turn_id"]}_{i}'
                or proposal["operation_kind"] != selected["operation_kind"] or proposal["arguments"] != selected["arguments"]):
            raise ValueError("unadmitted controller read")
        limit=marker["budget_before"];limits=limit["limits"]
        if (not limit["usage_complete"] or limit["reservation_pending"] or limit["stop_reason"] is not None
                or limit["reserved_calls"] >= limits["max_calls"]
                or limit["reported_input_tokens"] >= limits["max_reported_input_tokens"]
                or limit["reported_output_tokens"]+256 > limits["max_reported_output_tokens"]
                or limit["elapsed_ms"] >= limits["max_elapsed_ms"]):
            raise ValueError("controller read outside resource limits")
        from anima.agent.native_tools import NativeToolCatalog
        from .native_lab import lab_registry
        names={x["function"]["name"] for x in calls[-1]["request"]["tools"]}
        if selected["operation_kind"] not in names or (selected["operation_kind"] == "inspect_latest_observation" and not marker["latest_enabled"]):
            raise ValueError("controller tool not available")
        catalog=NativeToolCatalog(lab_registry(temporal=calls[-1]["temporal"],compact_temporal=calls[-1]["compact_temporal"],latest_observation="inspect_latest_observation" in names),
            set_arguments={("lookup_raw_evidence","1"):("event_ids",)} if calls[-1]["canonical_sets"] else None)
        catalog.decode(selected["operation_kind"],canonical(selected["arguments"]))
        expected = next(x for x in catalog.definitions() if x["function"]["name"] == selected["operation_kind"])
        actual = [x for x in calls[-1]["request"]["tools"] if x["function"]["name"] == selected["operation_kind"]]
        if len(actual) != 1 or canonical(actual[0]) != canonical(expected):
            raise ValueError("C-min tool contract mismatch")
        if out["status"] == "COMPLETED" and (marker["service_started"] is not True
                or marker["activity_checks"] != [True,True,True]
                or marker["budget_after"]["elapsed_ms"] >= limits["max_elapsed_ms"]):
            raise ValueError("controller result lacks active authorized read")
    return {i}
