"""B1 offline comparison contracts. No runtime policy or historical writes.

Legacy aggregate layout is the temporal_completion suite at 508851d458cf.
Hybrid layout is cognitive_result/0.1. Every recorded aggregate field is
compared; absent historical Hybrid fields remain explicitly unrecorded.
"""
from copy import deepcopy

from anima.agent.generation_termination import classify_termination
from anima.agent.native_tools import canonical
from ..cognition.claim_verification import ObservationClaim, ObservationClaimVerifier
from ..cognition.completion import evaluate_completion
from ..cognition.model_claims import evaluate_model_claims, temporal_claim_coverage
from .e26b_cognitive_suite import CASES, assess, information_requirement

SCHEMA = "anima.lab.historical_comparison/1"


def terminal_call(call, *, generated=False):
    """Validate derived metadata against the retained wire, then normalize a COPY.

    This is a derivation from evidence, never a recovered historical diagnostic.
    Unknown wire reasons stay UNKNOWN; no successful termination is invented.
    """
    value = deepcopy(call)
    raw = value.get("raw_response")
    choices = raw.get("choices") if type(raw) is dict else None
    if type(choices) is not list or len(choices) != 1 or type(choices[0]) is not dict:
        raise ValueError("terminal comparison requires one recorded wire choice")
    reason = choices[0].get("finish_reason")
    status = classify_termination(reason, wire="chat_completion")
    if canonical(value.get("finish_reason")) != canonical(reason):
        raise ValueError("terminal finish_reason differs from wire")
    if generated and "termination_status" not in value:
        raise ValueError("generated terminal metadata missing")
    if "termination_status" in value and value["termination_status"] != status:
        raise ValueError("terminal metadata differs from wire")
    metadata = dict(finish_reason=reason, derived_status=status,
                    historical_status=value.get("termination_status", "NOT_RECORDED"))
    value["termination_status"] = status
    return value, metadata


def terminal_turn(report, *, generated=False):
    value = deepcopy(report)
    call = value.get("claim_projection", {}).get("call")
    if call is not None:
        value["claim_projection"]["call"], _ = terminal_call(call, generated=generated)
    return value


def aggregate_result(fixture, coordinator, memory, report, calls, requirement,
                     hybrid, *, host_profile, claim_phase, read_only_unchanged):
    """Re-evaluate the existing suite metrics, including its historical scores.

    Uses the suite assessor, completion predicate and canonical claim verifier.
    No assertion is copied from the archived aggregate to obtain a match.
    Full world/Core fingerprints were not recorded: these two historical
    assertions are compared to the replay's explicitly narrower invariant.
    """
    archived = fixture["result"]
    identity = {"case", "seed", "task", "variant", "memory_enabled"}
    assessed_fields = {"operation_gate_pass", "strict_operation_gate_pass", "feedback_deliveries",
        "recovered_objective", "transport_successes", "strict_wire_valid_outputs", "valid_model_outputs",
        "normalized_calls", "model_calls", "turn_status", "verified_entities", "completed_search_queries",
        "repeated_proposals", "final_text", "semantic_review", "latency_ms", "input_tokens", "output_tokens"}
    baseline_fields = identity | assessed_fields | {"cognitive_result", "information_completion"}
    compact_fields = identity | {"model_calls", "total_model_calls", "turn_status", "cognitive_result",
                                 "information_completion", "model_claims"}
    baseline = archived.get("variant") == "baseline" and set(archived) == baseline_fields
    cmin = archived.get("variant") == "cmin/0.1" and set(archived) == baseline_fields
    compact = archived.get("variant") == "temporal_completion" and set(archived) == compact_fields
    case = next((c for c in CASES if c["id"] == fixture["case"]), None)
    if case is None or (claim_phase != (None if baseline or cmin else "claim_projection")):
        raise ValueError("unsupported historical aggregate profile")
    expected_requirement = information_requirement(case, temporal_completion=not baseline)
    if requirement != expected_requirement:
        raise ValueError("historical requirement mismatch")
    trace = coordinator.decision_records(report["turn_id"])
    if baseline or compact or cmin:
        if archived["cognitive_result"].get("schema") != hybrid["schema"]:
            raise ValueError("unsupported historical Hybrid schema")
        # Explicit producer layouts, never an arbitrary projection onto archived keys.
        # Every declared field is independently regenerated; the full Hybrid remains compared.
        result = dict(seed=fixture["world_seed"], case=case["id"], task=case["task"],
                      variant="cmin/0.1" if cmin else "baseline" if baseline else "temporal_completion",
                      memory_enabled=case["enabled"], cognitive_result=hybrid,
                      information_completion=evaluate_completion(requirement, report, trace))
        if baseline or cmin:
            result.update(assess(case, report, trace, calls))
        else:
            projection = report.get("claim_projection", {}).get("call")
            result.update(model_calls=len(calls), total_model_calls=len(calls)+int(projection is not None),
                          turn_status=report["status"], model_claims=hybrid["evidence"]["model_claims"]["evaluation"])
        return result
    result = dict(seed=fixture["world_seed"], case=case["id"], task=case["task"],
                  variant="temporal_completion", memory_enabled=case["enabled"],
                  world_unchanged=read_only_unchanged, canonical_baseline_unchanged=read_only_unchanged,
                  **assess(case, report, trace, calls),
                  information_completion=evaluate_completion(requirement, report, trace))
    temporal = requirement.kind == "historical_and_latest_observation"
    if temporal:
        result["legacy_operation_gate_pass"] = result["operation_gate_pass"]
        for key in ("operation_gate_pass", "strict_operation_gate_pass", "recovered_objective"):
            result[key] = result[key] and result["information_completion"]["information_requirement_satisfied"]
    historical = {r["entity_ref"]: r for r in memory.world_model()["entities"]}
    verifier = ObservationClaimVerifier(coordinator)
    probes = []
    if case["kind"] == "positive":
        for entity in case["targets"]:
            candidate = historical[entity]
            for value, scope in ((True, "source_sample"), (False, "source_sample"),
                                 (True, "latest_captured_sample")):
                probes.append(verifier.verify(report["turn_id"], ObservationClaim(
                    entity, "observed_in_sample", value,
                    candidate["last_seen_event_id"], candidate["last_seen_sample"], scope)))
    result["host_claim_probes"] = probes
    result["continuation_decisions"] = report.get("continuation_decisions", [])
    result["continued"] = any(x["decision"] == "CONTINUE" for x in result["continuation_decisions"])
    result["resource_budget"] = report.get("resource_budget")
    projection = report.get("claim_projection", dict(status="RESEARCH_NOT_STOPPED", call=None))
    # Legacy scoring predates Hybrid's accepted-final selection. Keep its
    # original evaluation contract; Hybrid is compared in its own full schema.
    evaluation = (hybrid["evidence"]["model_claims"]["evaluation"]
                  if "cognitive_result" in fixture["result"] else evaluate_model_claims(
                      coordinator, report, [projection["call"]] if projection["status"] == "GENERATED" else []))
    result.update(claim_projection_status=projection["status"], claim_projection_call=projection["call"],
                  total_model_calls=len(calls) + int(projection["call"] is not None), model_claims=evaluation)
    result["claim_objective_pass"] = bool(evaluation["format_status"] == "VALID"
        and result["information_completion"]["information_requirement_satisfied"]
        and all(v["status"] == "VERIFIED" for v in evaluation["verdicts"])
        and (set(case["targets"]) <= set(evaluation["verified_positive_entities"])
             if case["kind"] == "positive" else not evaluation["claims"]))
    if temporal:
        result["temporal_claim_coverage"] = temporal_claim_coverage(result["information_completion"], evaluation)
        result["claim_objective_pass"] &= result["temporal_claim_coverage"]
    if host_profile:
        result["host_temporal_projection"] = report["host_temporal_projection"]
        result["host_temporal_claim_pass"] = report["host_temporal_projection"]["temporal_claim_coverage"]
    result["latest_observation_reads"] = sum(o["status"] == "COMPLETED"
        and o["operation_kind"] == "inspect_latest_observation" for o in report["outcomes"])
    if "cognitive_result" in fixture["result"]:
        if fixture["result"]["cognitive_result"].get("schema") != hybrid["schema"]:
            raise ValueError("unsupported historical Hybrid schema")
        result["cognitive_result"] = hybrid
    return result


def terminal_aggregate(aggregate, *, generated=False):
    value = deepcopy(aggregate)
    call = value.get("claim_projection_call")
    if call is not None:
        value["claim_projection_call"], _ = terminal_call(call, generated=generated)
    return value
