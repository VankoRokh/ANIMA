"""E2.5a bounded read-only cognitive initiation in an isolated lab.

This is a *laboratory admission policy*, not Stage6/Core native admission.
The existing CoreAssembly remains source-of-truth for Raw pointers/Belief;
CognitiveStepProposal is untrusted. No LLM access to SQLite, OS, Godot,
executors, MemoryStore writes, confirmed Knowledge, Goal or world actions.

Adapter may initiate ANOTHER registered read-only step after inspecting prior
verified outcomes. The trusted coordinator admits each proposed step and
writes pre-execution decision evidence before invoking a handler.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from contextlib import closing
from typing import Any

from .source_policy import E25CognitionError, TurnSourcePolicy

from labs.virtual_anima_lab.python.cognition.contracts import (
    CognitiveStepProposal, CognitiveProposalError, SCHEMA,
)
from labs.virtual_anima_lab.python.lifecycle.e24_working_memory import (
    E24WorkingMemory, E24MemoryError, SUBJECT, PREDICATE,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS e25_cognitive_trace (
 turn_id TEXT NOT NULL,
 step_index INTEGER NOT NULL CHECK(step_index BETWEEN 0 AND 7),
 proposal_id TEXT,
 operation_kind TEXT,
 context_json TEXT NOT NULL,
 context_sha256 TEXT NOT NULL,
 proposal_json TEXT,
 admission TEXT NOT NULL CHECK(admission IN ('ADMITTED','REJECTED')),
 reason_code TEXT NOT NULL,
 outcome_json TEXT,
 outcome_sha256 TEXT,
 PRIMARY KEY(turn_id, step_index),
 UNIQUE(proposal_id)
);
"""
_TURN_ID = re.compile(r"[A-Za-z][A-Za-z0-9._:/@-]{0,71}\Z")
MAX_STEPS = 6
MAX_RESULT_BYTES = 16384
MAX_CONTEXT_BYTES = 32768


def _json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _rank_memory_matches(entities, query):
    """Lexical candidate ranking, not semantic identity or proof.

    Preserve the existing OR match scope; rank exact refs, then the number
    of distinct matching terms, then complete token matches, then stable ref.
    Never infer aliases or modify source records.
    """
    tokens = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
    candidates = []
    for entity in entities:
        ref = entity["entity_ref"].lower()
        hits = {token for token in tokens if token in ref}
        if hits:
            words = set(re.findall(r"[a-z0-9]{3,}", ref))
            candidates.append((
                (-int(ref == query.strip().lower()), -len(hits),
                 -len(tokens & words), entity["entity_ref"]), entity))
    return [entity for _, entity in sorted(candidates, key=lambda pair: pair[0])]


def _read_only_result(memory: E24WorkingMemory, *, kind: str,
                      args: dict, memory_enabled: bool, ranked=False, latest_sample_id=None, retrieval_profile="baseline") -> dict:
    """Actual trusted service reads, never a model-generated outcome."""
    if kind == "retrieve_memory":
        model = memory.world_model(memory_enabled=memory_enabled)
        # Transparent deterministic string-match baseline, NOT semantic search
        # and not production EpisodicMemory or Knowledge.
        tokens = set(re.findall(r"[a-z0-9]{3,}", args["query"].lower()))
        matches = [
            entity for entity in model["entities"]
            if any(token in entity["entity_ref"].lower() for token in tokens)
        ]
        if ranked:
            matches = _rank_memory_matches(model["entities"], args["query"])
        if retrieval_profile == "r943/0.1":
            from .retrieval_policy import rank
            matches = rank(model["entities"],args["query"])
        elif retrieval_profile != "baseline":
            raise ValueError("unknown retrieval profile")
        return {
            "kind": "working_world_memory_search",
            "strategy": ("r943/0.1_lexical_coverage_opaque_id_tiebreak" if retrieval_profile=="r943/0.1" else
                         "ranked_lexical_not_semantic_retrieval" if ranked
                         else "substring_baseline_not_semantic_retrieval"),
            "records": matches[:args["top_k"]],
            "returned": min(len(matches), args["top_k"]),
            "possible_matches": len(matches),
            "truncated": len(matches) > args["top_k"],
            "memory_enabled": memory_enabled,
        }
    if kind == "inspect_latest_observation":
        # Identity is supplied by the frozen host context, never by the model.
        if args != {} or type(latest_sample_id) is not str:
            raise E25CognitionError("LATEST_SAMPLE_NOT_BOUND")
        with closing(memory._connect()) as db:
            row = db.execute("SELECT core_event_id FROM e24_raw WHERE sample_id=?",
                             (latest_sample_id,)).fetchone()
        if row is None or not row["core_event_id"]:
            raise E25CognitionError("LATEST_SOURCE_MISSING")
        result = _read_only_result(memory, kind="lookup_raw_evidence",
            args={"event_ids":[row["core_event_id"]]}, memory_enabled=memory_enabled)
        rows = result["records"]
        if (len(rows) != 1 or rows[0]["status"] != "verified_source_view"
                or rows[0]["sample_id"] != latest_sample_id
                or rows[0]["event_id"] != row["core_event_id"]):
            raise E25CognitionError("LATEST_SOURCE_MISMATCH")
        return result
    if kind == "lookup_raw_evidence":
        records = []
        # Explicit IDs; never arbitrary paths, raw SQL, or model-provided raw.
        for event_id in args["event_ids"]:
            with closing(memory._connect()) as db:
                row = db.execute(
                    "SELECT sample_id FROM e24_raw WHERE core_event_id=?",
                    (event_id,),
                ).fetchone()
            if row is None:
                records.append({"event_id": event_id, "status": "not_found"})
                continue
            view = memory.raw_evidence(row["sample_id"])
            observed = view.as_dict()
            records.append({
                "event_id": event_id, "status": "verified_source_view",
                "sample_id": observed["sample_id"],
                "source_ref": observed["source_ref"],
                "sample_seq": observed["sample_seq"],
                "raw_sha256": _sha(view.canonical_json),
                "entities_observed": [r["entity_ref"] for r in observed["readings"]],
                "coverage": observed["coverage"],
            })
        return {"kind": "verified_raw_evidence", "records": records}
    if kind == "inspect_current_belief":
        # Core owns the property registry; no model-selected arbitrary SQL.
        if (args["subject_ref"], args["predicate_ref"]) != (SUBJECT, PREDICATE):
            raise E25CognitionError("UNREGISTERED_PROPERTY")
        read = memory._core.core_events.ingress.read_belief(
            SUBJECT, PREDICATE,
            as_of_tick=memory.world_model()["latest_sample_seq"],
        )
        return {"kind": "core_working_belief", "record": read}
    raise E25CognitionError("OPERATION_UNAVAILABLE")


class E25LabCognitiveCoordinator:
    """Only read-only lab cognition; no independent Core identity or executor."""

    def __init__(self, memory: E24WorkingMemory, *, max_steps: int = 4, ranked=False,
                 error_feedback=False, latest_observation=False, policy_profile="baseline", cmin=False):
        if type(latest_observation) is not bool:
            raise TypeError("latest_observation must be boolean")
        if policy_profile not in ("baseline","r942/0.1","r942/0.2","r943/0.1","r945/0.1"):
            raise ValueError("unknown cognitive control profile")
        if type(cmin) is not bool or (cmin and policy_profile != "baseline"):
            raise ValueError("C-min is an isolated opt-in over baseline only")
        if cmin and (type(max_steps) is not int or not 1 <= max_steps <= 4 or error_feedback):
            raise ValueError("C-min requires <=4 model steps and no error-feedback retries")
        self._cmin = cmin
        self._policy_profile = policy_profile
        self._latest_observation = latest_observation
        if type(memory) is not E24WorkingMemory:
            raise TypeError("trusted E24WorkingMemory required")
        if type(max_steps) is not int or not 1 <= max_steps <= MAX_STEPS:
            raise ValueError("1..6 cognitive steps budget required")
        if memory._core.core_events is None:
            raise E25CognitionError("no connected CoreIngress")
        self._memory = memory
        self._max_steps = max_steps
        if type(ranked) is not bool:
            raise TypeError("ranked must be boolean")
        self._ranked = ranked
        if type(error_feedback) is not bool:
            raise TypeError("error_feedback must be boolean")
        self._error_feedback = error_feedback
        with closing(memory._connect()) as db:
            db.executescript(_SCHEMA)

    def _record(self, *, turn: str, step: int, context: str,
                proposal_id: str | None, op: str | None,
                proposal: str | None, admission: str, reason: str) -> None:
        with closing(self._memory._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute(
                    "INSERT INTO e25_cognitive_trace("
                    "turn_id,step_index,proposal_id,operation_kind,"
                    "context_json,context_sha256,proposal_json,admission,"
                    "reason_code,outcome_json,outcome_sha256) VALUES(?,?,?,?,?,?,?,?,?,NULL,NULL)",
                    (turn, step, proposal_id, op, context, _sha(context),
                     proposal, admission, reason),
                )
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def _finalize(self, turn: str, step: int, output: dict) -> None:
        data = _json(output)
        if len(data.encode("utf-8")) > MAX_RESULT_BYTES:
            raise E25CognitionError("OUTCOME_BUDGET_EXCEEDED")
        with closing(self._memory._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                cursor = db.execute(
                    "UPDATE e25_cognitive_trace SET outcome_json=?,outcome_sha256=? "
                    "WHERE turn_id=? AND step_index=? AND outcome_json IS NULL",
                    (data, _sha(data), turn, step),
                )
                if cursor.rowcount != 1:
                    raise E25CognitionError("decision result cannot be overwritten")
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def _verified_read(self, proposal, *, step, context, base, focus_refs,
                       memory_enabled, sources, controlled, checked_prior, diagnostics=None):
        """The same service/source-verification boundary for both origins."""
        turn_id = proposal["turn_id"]
        kind = proposal["operation_kind"]
        verification_candidates = 0
        try:
            result = _read_only_result(
                self._memory, kind=kind, args=proposal["arguments"],
                memory_enabled=memory_enabled,
                **({"retrieval_profile":"r943/0.1"} if self._policy_profile in ("r943/0.1","r945/0.1") else {}),
                **({"ranked": True} if self._ranked else {}),
                **({"latest_sample_id": context["latest_sample_id"]}
                   if kind == "inspect_latest_observation" else {}),
            )
            if diagnostics is not None:
                raw_result = _json(result)
                diagnostics.update(authority="DIAGNOSTIC_NOT_EVIDENCE",
                    result_sha256=_sha(raw_result), result_bytes=len(raw_result.encode("utf-8")),
                    result=json.loads(raw_result) if len(raw_result.encode("utf-8")) <= MAX_RESULT_BYTES else None)
            sources.check_result(kind, proposal["arguments"], result)
            output = {
                "schema": "anima.lab.cognitive_outcome/0.1",
                "status": "COMPLETED", "reason_code": "VERIFIED_SERVICE_READ",
                "step_index": step, "proposal_id": proposal["proposal_id"],
                "operation_kind": kind, "result": result,
            }
            if self._policy_profile == "r945/0.1" and kind == "retrieve_memory":
                from .retrieval_representation import journal_metadata
                output["retrieval_metadata"] = journal_metadata(proposal["arguments"],result)
            if len(_json(output).encode("utf-8")) > MAX_RESULT_BYTES:
                raise E25CognitionError("OUTCOME_BUDGET_EXCEEDED")
            if controlled and kind in ("lookup_raw_evidence","inspect_latest_observation"):
                from .claim_verification import ObservationClaim, ObservationClaimVerifier, _verify_captured_claim
                from .source_binding import admitted_source_rows
                prospective={"turn_id":turn_id,"step_index":step,"context_snapshot":context,
                             "proposal":proposal,"admission":"ADMITTED","outcome":output}
                prior=checked_prior
                # Current journal row is intentionally pending until source
                # verification succeeds; read only finalized prior rows.
                verifier=ObservationClaimVerifier(self)
                for row in admitted_source_rows(prospective):
                    entity=next(iter(row["entities_observed"]),"control.empty_sample")
                    claim=ObservationClaim(entity,"observed_in_sample",bool(row["entities_observed"]),row["event_id"],row["sample_id"])
                    verification_candidates += 1
                    verdict=_verify_captured_claim(turn_id,claim,prior+[prospective],verifier._load_view)
                    if verdict["status"]!="VERIFIED":
                        raise E25CognitionError("CONTROL_SOURCE_INTEGRITY_REJECTED")
            verified_context = self._memory.context_for_cognition(
                focus_refs=focus_refs, memory_enabled=memory_enabled,
            )
            if _sha(_json(verified_context)) != _sha(base):
                raise E25CognitionError("STALE_CONTEXT")
        except (E24MemoryError, E25CognitionError, ValueError, TypeError, KeyError) as error:
            if diagnostics is not None:
                diagnostics.update(error_type=type(error).__name__, reason=str(error)[:128])
            output = {
                "schema": "anima.lab.cognitive_outcome/0.1",
                "status": "REJECTED", "reason_code": "SERVICE_REJECTED",
                "step_index": step, "proposal_id": proposal["proposal_id"],
                "operation_kind": kind,
            }
        return output, verification_candidates

    def run_turn(self, adapter: Any, *, turn_id: str,
                 memory_enabled: bool = True,
                 focus_refs: tuple[str, ...] = (),
                 completion_requirement=None, resource_limits=None, project_result_claims=False,
                 task_is_active=None) -> dict:
        if type(project_result_claims) is not bool or (project_result_claims and (resource_limits is None or completion_requirement is None)):
            raise ValueError('claim projection requires a shared resource budget and completion contract')
        if type(turn_id) is not str or _TURN_ID.fullmatch(turn_id) is None:
            raise ValueError("bounded safe turn_id required")
        if type(memory_enabled) is not bool:
            raise TypeError("memory_enabled must be boolean")
        if not callable(getattr(adapter, "propose", None)):
            raise TypeError("adapter must expose propose(context,outcomes,turn_id,step_index)")
        if completion_requirement is not None:
            from .completion import CompletionRequirement, evaluate_completion
            from .native_lab import NativeLabAdapter
            if type(completion_requirement) is not CompletionRequirement or type(adapter) is not NativeLabAdapter:
                raise TypeError("continuation requires trusted requirement and native adapter")
        if self._cmin:
            if (completion_requirement is None or resource_limits is None
                    or project_result_claims or not callable(task_is_active)
                    or not adapter.uncertainty_stop or adapter.error_feedback or adapter.model_claims):
                raise ValueError("C-min requires explicit stop contract, activity guard, requirement/budget; no projection")
            from .resource_budget import ResourceLimits
            if type(resource_limits) is not ResourceLimits or any(
                    getattr(resource_limits, field) > getattr(ResourceLimits(), field)
                    for field in ("max_calls", "max_reported_input_tokens", "max_reported_output_tokens", "max_elapsed_ms")):
                raise ValueError("C-min cannot increase existing resource limits")
        elif task_is_active is not None:
            raise ValueError("activity guard is only supported by explicit C-min")
        cmin_result = None
        controlled = self._policy_profile != "baseline"
        if controlled and (completion_requirement is None or resource_limits is None):
            raise ValueError("controlled profile requires completion contract and ResourceBudget")
        if self._policy_profile == "r945/0.1":
            adapter.configure_host_profile(self._policy_profile)
        if controlled:
            from . import control_policy
        control_reason = None
        last_stop_gain = None
        policy_verification_candidates = 0
        def control_metadata():
            if not controlled:return {}
            current = control_policy.state(completion_requirement,context,self.decision_records(turn_id),profile=self._policy_profile)
            return {"control":{"schema":"anima.lab.cognitive_control/0.1",
                    "profile":self._policy_profile,"reason":control_reason,"state":current,
                    "remaining_calls":0 if budget is not None and budget.check_next() else max(0,self._max_steps-calls_used),
                    "policy_verification_candidates":policy_verification_candidates,
                    "verification_io":"SERVICE_CONTEXT_AND_ADDITIONAL_POLICY_SOURCE_VERIFICATION",
                    "measurement_sidecar_in_hot_path":False}}
        with closing(self._memory._connect()) as db:
            if db.execute("SELECT 1 FROM e25_cognitive_trace WHERE turn_id=?",
                          (turn_id,)).fetchone():
                raise E25CognitionError("turn already recorded; no implicit replay")
        view = self._memory.context_for_cognition(
            focus_refs=focus_refs, memory_enabled=memory_enabled,
        )
        base = _json(view)
        if len(base.encode("utf-8")) > MAX_CONTEXT_BYTES:
            raise E25CognitionError("world context exceeds lab budget")
        ctx_id = "ctx_" + _sha(base)
        context = {**view, "context_snapshot_id": ctx_id}
        frozen = _json(context)
        sources = TurnSourcePolicy(context)
        outcomes = []
        budget = None
        budget_stopped = False
        if resource_limits is not None:
            from .resource_budget import ResourceBudget
            from .native_lab import NativeLabAdapter
            if type(adapter) is not NativeLabAdapter or completion_requirement is None:
                raise TypeError('resource budget requires native adapter and completion contract')
            budget = ResourceBudget(resource_limits)
        feedback_used = False
        model_stopped = False
        continuation_decisions = []
        calls_used = 0
        for call_index in range(self._max_steps):
            # Model stops consume budget, but are not service operations.
            step = len(outcomes)
            # Reject races/new observations between generated proposals.
            checked = self._memory.context_for_cognition(
                focus_refs=focus_refs, memory_enabled=memory_enabled,
            )
            if _sha(_json(checked)) != _sha(base):
                raise E25CognitionError("context changed during cognitive turn")
            if controlled and outcomes:
                current = control_policy.state(completion_requirement,context,self.decision_records(turn_id),profile=self._policy_profile)
                control_reason = control_policy.termination(completion_requirement,current)
                if control_reason:break
            if budget is not None and not budget.reserve():
                budget_stopped = True
                break
            calls_used += 1
            previous_calls = len(adapter.calls) if budget is not None else 0
            try:
                raw = adapter.propose(
                    json.loads(frozen), json.loads(_json(outcomes)),
                    turn_id=turn_id, step_index=step,
                )
            except Exception as exc:
                if budget is not None:
                    budget.settle(adapter.calls[-1] if len(adapter.calls) == previous_calls + 1 else None)
                self._record(
                    turn=turn_id, step=step, context=frozen,
                    proposal_id=None, op=None, proposal=None,
                    admission="REJECTED", reason="ADAPTER_FAILURE",
                )
                outcome = {
                    "schema": "anima.lab.cognitive_outcome/0.1",
                    "status": "REJECTED", "reason_code": "ADAPTER_FAILURE",
                    "step_index": step, "proposal_id": None,
                }
                self._finalize(turn_id, step, outcome)
                outcomes.append(outcome)
                break
            if budget is not None:
                reason = budget.settle(adapter.calls[-1] if len(adapter.calls) == previous_calls + 1 else None)
                if reason is not None:
                    # Keep model-call evidence but never admit an over-budget proposal.
                    budget_stopped = True
                    break
            # Adapter execution may overlap another sensor process. Never
            # admit a proposal against an observation which changed while the
            # candidate was being prepared.
            fresh = self._memory.context_for_cognition(
                focus_refs=focus_refs, memory_enabled=memory_enabled,
            )
            if _sha(_json(fresh)) != _sha(base):
                self._record(
                    turn=turn_id, step=step, context=frozen,
                    proposal_id=None, op=None, proposal=None,
                    admission="REJECTED", reason="STALE_CONTEXT",
                )
                output = {
                    "schema": "anima.lab.cognitive_outcome/0.1",
                    "status": "REJECTED", "reason_code": "STALE_CONTEXT",
                    "step_index": step, "proposal_id": None,
                }
                self._finalize(turn_id, step, output)
                outcomes.append(output)
                break
            if raw is None:
                # A stop is independent of the status of the previous call.
                model_stopped = True
                if self._cmin:
                    from .cmin import continue_once
                    cmin_result = continue_once(
                        self, adapter, turn_id=turn_id, context=context, base=base,
                        frozen=frozen, focus_refs=focus_refs, memory_enabled=memory_enabled,
                        requirement=completion_requirement, budget=budget, sources=sources,
                        outcomes=outcomes, task_is_active=task_is_active,
                        remaining_calls=self._max_steps - calls_used)
                    break
                if completion_requirement is not None:
                    intermediate = {'turn_id':turn_id,'context_snapshot_id':ctx_id,
                                    'status':'STOPPED','outcomes':outcomes}
                    if self._policy_profile == 'r945/0.1':
                        intermediate['control']={'profile':self._policy_profile}
                    evaluation = evaluate_completion(completion_requirement, intermediate,
                                                     self.decision_records(turn_id))
                    if (not evaluation['information_requirement_satisfied']
                            and completion_requirement.kind != 'no_service_read'):
                        remaining = self._max_steps - calls_used
                        if budget is not None and budget.check_next() is not None:
                            remaining = 0
                            budget.reason = budget.check_next()
                        reason = ('CONTINUE' if remaining and not continuation_decisions
                                  else 'BUDGET_EXHAUSTED' if not remaining else 'CONTINUATION_LIMIT')
                        if controlled:
                            current = control_policy.state(completion_requirement,context,self.decision_records(turn_id),profile=self._policy_profile)
                            if current['recoverability']=='UNAVAILABLE':reason='SOURCE_UNAVAILABLE'
                            elif not remaining:reason='BUDGET_EXHAUSTED'
                            elif last_stop_gain is not None and current['gain_key']==last_stop_gain:reason='NO_CONTINUATION_GAIN'
                            else:reason='CONTINUE'
                            last_stop_gain=current['gain_key']
                        decision = {'decision':reason,'model_calls_used':calls_used,
                                    'model_calls_remaining':remaining,
                                    'reason_code':evaluation['reason_code'],
                                    **({'missing_requirements':evaluation['missing_requirements']}
                                       if 'missing_requirements' in evaluation else {})}
                        continuation_decisions.append(decision)
                        if reason == 'CONTINUE':
                            # No new source IDs, tools, authority or automatic service calls.
                            feedback={'type':'information_requirement_feedback',
                                      'status':'INCOMPLETE',
                                      'reason_code':evaluation['reason_code'],
                                      'remaining_model_calls':remaining,
                                      **({'missing_requirements':evaluation['missing_requirements']}
                                         if 'missing_requirements' in evaluation else {}),
                                      'message':'The required information is not yet established. You may continue using the available tools or stop with uncertainty.'}
                            if self._policy_profile == 'r945/0.1':
                                from .requirement_feedback import build_feedback
                                feedback=build_feedback(completion_requirement,context,self.decision_records(turn_id),
                                                        adapter.allowed_ids,budget.snapshot(),remaining)
                                decision['feedback_contract']=feedback['schema']
                                decision['feedback_operation_prefix']=len(outcomes)
                                decision['feedback_sha256']=_sha(_json(feedback))
                            adapter.resume_after_stop(turn_id=turn_id,context_snapshot_id=ctx_id,feedback=feedback)
                            model_stopped = False
                            continue
                break
            # Only the opt-in, trusted native adapter can request this bounded
            # non-execution continuation. It still consumes one turn step.
            if (self._error_feedback and not controlled and not feedback_used and type(raw) is dict
                    and set(raw) == {"rejected_native_call"}
                    and raw["rejected_native_call"] in ("UNEXPOSED_EVIDENCE_ID", "INVALID_TOOL_ARGUMENTS")):
                from .native_lab import NativeLabAdapter
                reason_code = raw["rejected_native_call"]
                if (type(adapter) is NativeLabAdapter and adapter.rejected_pending is not None
                        and adapter.rejected_pending[1:] == (step, reason_code)):
                    feedback_used = True
                    self._record(turn=turn_id, step=step, context=frozen,
                        proposal_id=None, op=None, proposal=None,
                        admission="REJECTED", reason=reason_code)
                    output = {"schema":"anima.lab.cognitive_outcome/0.1",
                        "status":"REJECTED", "reason_code":reason_code,
                        "step_index":step, "proposal_id":None, "execution_performed":False}
                    self._finalize(turn_id, step, output)
                    outcomes.append(output)
                    continue
            try:
                proposal = CognitiveStepProposal(raw).as_dict()
                if proposal["turn_id"] != turn_id:
                    raise CognitiveProposalError("turn ID mismatch")
                if proposal["context_snapshot_id"] != ctx_id:
                    raise CognitiveProposalError("stale/forged context snapshot")
                if proposal["proposal_id"] in {
                    x["proposal_id"] for x in outcomes if x.get("proposal_id")
                }:
                    raise CognitiveProposalError("duplicate proposal identity")
            except (CognitiveProposalError, ValueError, TypeError):
                self._record(
                    turn=turn_id, step=step, context=frozen,
                    proposal_id=None, op=None, proposal=None,
                    admission="REJECTED", reason="INVALID_PROPOSAL",
                )
                output = {
                    "schema": "anima.lab.cognitive_outcome/0.1",
                    "status": "REJECTED", "reason_code": "INVALID_PROPOSAL",
                    "step_index": step, "proposal_id": None,
                }
                self._finalize(turn_id, step, output)
                outcomes.append(output)
                break
            kind = proposal["operation_kind"]
            admissible = kind in {
                "retrieve_memory", "lookup_raw_evidence", "inspect_current_belief"
            }
            if kind == "inspect_latest_observation":
                admissible = self._latest_observation
            if kind == "inspect_goal_status":
                # No trusted GoalDecision configured in this lab. Fail closed.
                admissible = False
            reason = "POLICY_READ_ONLY" if admissible else "OPERATION_UNAVAILABLE"
            if (admissible and kind == "lookup_raw_evidence"
                    and not sources.permits(proposal["arguments"]["event_ids"])):
                admissible = False
                reason = "UNEXPOSED_EVIDENCE_ID"
            if controlled and admissible:
                current = control_policy.state(completion_requirement,context,self.decision_records(turn_id),profile=self._policy_profile)
                if control_policy.redundant(completion_requirement,context,current,proposal,profile=self._policy_profile):
                    admissible=False
                    reason="POLICY_NO_GAIN"
                    control_reason="REDUNDANT_OPERATION"
            checked_prior = self.decision_records(turn_id) if controlled else None
            self._record(
                turn=turn_id, step=step, context=frozen,
                proposal_id=proposal["proposal_id"], op=kind,
                proposal=_json(proposal),
                admission="ADMITTED" if admissible else "REJECTED",
                reason=reason,
            )
            if not admissible:
                output = {
                    "schema": "anima.lab.cognitive_outcome/0.1",
                    "status": "REJECTED", "reason_code": reason,
                    "step_index": step, "proposal_id": proposal["proposal_id"],
                    "operation_kind": kind,
                    "execution_performed": False,
                }
                self._finalize(turn_id, step, output)
                outcomes.append(output)
                break
            output, verified_count = self._verified_read(
                proposal, step=step, context=context, base=base, focus_refs=focus_refs,
                memory_enabled=memory_enabled, sources=sources,
                controlled=controlled, checked_prior=checked_prior)
            policy_verification_candidates += verified_count
            self._finalize(turn_id, step, output)
            outcomes.append(output)
            if output["status"] != "COMPLETED":
                break
            sources.record_completed(kind, output["result"])
            if controlled:
                current=control_policy.state(completion_requirement,context,self.decision_records(turn_id),profile=self._policy_profile)
                control_reason=control_policy.termination(completion_requirement,current)
                if control_reason:break
        else:
            # Explicit budget exhaustion, no free-running cognitive loop.
            return {
                "schema": "anima.lab.cognitive_turn/0.1",
                "turn_id": turn_id, "context_snapshot_id": ctx_id,
                "status": "STEP_BUDGET_EXHAUSTED", "outcomes": outcomes,
                **control_metadata(),
                **({"resource_budget":budget.snapshot()} if budget is not None else {}),
                "lab_admission_only": True,
                "model_executive_authority": False,
                **({"model_calls_used":calls_used,"continuation_decisions":continuation_decisions}
                   if completion_requirement is not None else {}),
            }
        report = {
            "schema": "anima.lab.cognitive_turn/0.1",
            "turn_id": turn_id, "context_snapshot_id": ctx_id,
            "status": ("RESEARCH_TERMINATED" if control_reason else
                       "STEP_BUDGET_EXHAUSTED" if budget_stopped else
                       "STOPPED" if model_stopped else "REJECTED"),
            **({"resource_budget":budget.snapshot()} if budget is not None else {}),
            "outcomes": outcomes,
            **control_metadata(),
            "lab_admission_only": True,
            "model_executive_authority": False,
            **({"model_calls_used":calls_used,"continuation_decisions":continuation_decisions}
               if completion_requirement is not None else {}),
        }
        if cmin_result is not None:
            report["cmin"] = cmin_result
        if project_result_claims:
            from .claim_projection import project_claims
            records = self.decision_records(turn_id)
            evaluation = evaluate_completion(completion_requirement, report, records)
            projection = {"status":"INFORMATION_INCOMPLETE","call":None}
            if report["status"] != "STOPPED":
                projection = {"status":"RESEARCH_NOT_STOPPED","call":None}
            elif evaluation["information_requirement_satisfied"]:
                if _sha(_json(self._memory.context_for_cognition(
                        focus_refs=focus_refs,memory_enabled=memory_enabled))) != _sha(base):
                    projection = {"status":"STALE_CONTEXT","call":None}
                else:
                    projection = project_claims(adapter, report, records, budget)
                    if _sha(_json(self._memory.context_for_cognition(
                            focus_refs=focus_refs,memory_enabled=memory_enabled))) != _sha(base):
                        projection["status"] = "STALE_CONTEXT"
                        if projection["call"] is not None:
                            projection["call"]["valid"] = False
            report["claim_projection"] = projection
            report["resource_budget"] = budget.snapshot()
        return report

    def decision_records(self, turn_id: str) -> list[dict]:
        if type(turn_id) is not str or _TURN_ID.fullmatch(turn_id) is None:
            raise ValueError("invalid turn")
        with closing(self._memory._connect()) as db:
            records = db.execute(
                "SELECT * FROM e25_cognitive_trace WHERE turn_id=? "
                "ORDER BY step_index", (turn_id,),
            ).fetchall()
        out = []
        first_context_hash = None
        for row in records:
            if _sha(row["context_json"]) != row["context_sha256"]:
                raise E25CognitionError("decision context was modified after admission")
            if first_context_hash is None:
                first_context_hash = row["context_sha256"]
            elif first_context_hash != row["context_sha256"]:
                raise E25CognitionError("cognitive turn changed Context without renewal")
            if row["outcome_json"] is None or row["outcome_sha256"] is None:
                raise E25CognitionError("interrupted step; outcome unknown")
            if _sha(row["outcome_json"]) != row["outcome_sha256"]:
                raise E25CognitionError("decision result was modified after admission")
            outcome = json.loads(row["outcome_json"])
            if (outcome.get("step_index") != row["step_index"]
                    or outcome.get("proposal_id") != row["proposal_id"]
                    or (row["admission"] == "REJECTED" and outcome.get("status") != "REJECTED")
                    or outcome.get("status") not in ("REJECTED", "COMPLETED")):
                raise E25CognitionError("outcome/admission identity mismatched")
            if row["proposal_json"] is not None:
                candidate = CognitiveStepProposal(json.loads(row["proposal_json"])).as_dict()
                if (candidate["proposal_id"] != row["proposal_id"]
                        or candidate["operation_kind"] != row["operation_kind"]):
                    raise E25CognitionError("proposal identity mismatched")
            elif row["admission"] == "ADMITTED":
                raise E25CognitionError("admitted operation has no typed proposal")
            out.append({
                "turn_id": turn_id, "step_index": row["step_index"],
                "context_snapshot": json.loads(row["context_json"]),
                "proposal": (
                    json.loads(row["proposal_json"])
                    if row["proposal_json"] else None
                ),
                "admission": row["admission"],
                "reason_code": row["reason_code"],
                "outcome": outcome,
            })
        return out


class TwoStepEvidenceStub:
    """Fixed fake cognitive policy, used to prove follow-up initiation.

    It is not FAST, DEEP or a claim of model reasoning.
    """

    def propose(self, context, outcomes, *, turn_id, step_index):
        if step_index == 0:
            return {
                "schema": SCHEMA,
                "proposal_id": f"pr_{turn_id}_1",
                "turn_id": turn_id, "context_snapshot_id": context["context_snapshot_id"],
                "operation_kind": "retrieve_memory",
                "arguments": {"query": "crate", "top_k": 3},
                "expected_information": "Find a previously observed crate",
            }
        if step_index == 1 and outcomes and outcomes[0]["status"] == "COMPLETED":
            rows = outcomes[0]["result"]["records"]
            if not rows:
                return None
            event_id = rows[0]["last_seen_event_id"]
            return {
                "schema": SCHEMA,
                "proposal_id": f"pr_{turn_id}_2",
                "turn_id": turn_id, "context_snapshot_id": context["context_snapshot_id"],
                "operation_kind": "lookup_raw_evidence",
                "arguments": {"event_ids": [event_id]},
                "expected_information": "Check original provenance of remembered crate",
            }
        return None


__all__ = ["E25LabCognitiveCoordinator", "E25CognitionError", "TwoStepEvidenceStub"]
