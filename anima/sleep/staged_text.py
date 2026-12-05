"""Opt-in C0 text staging; semantic deterministic-text@1, representation 2.

Only this adapter understands staged batches. Generic executor/processor APIs
and default text consolidation remain unchanged. See the codec contract.
"""
import hashlib
import json
import re

from anima.sleep.execution import SleepChunkExecutor
from anima.sleep.processors import ChunkResult, ProcessorRegistry, SleepProcessor
from anima.sleep.store import SleepStore
from anima.sleep.text_consolidation import DeterministicTextConsolidationProcessor


CHECKPOINT_CODEC = "anima.sleep.text-checkpoint/2"
BATCH_CODEC = "anima.sleep.text-batch/2"
LEGACY_FIELDS = {"fragments", "input_fragments", "dropped_empty"}
CHECKPOINT_FIELDS = {
    "codec", "work_item_id", "source", "last_sequence", "input_fragments",
    "accepted_fragments", "dropped_empty", "limits", "batch_digest",
}
BATCH_FIELDS = {
    "codec", "work_item_id", "source", "sequence", "input_fragments",
    "accepted_fragments", "dropped_empty", "fragments",
}


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def _frame(value):
    data = canonical_bytes(value)
    return len(data).to_bytes(8, "big") + data


def _strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate key in staged text JSON")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError("Non-finite value in staged text JSON: " + value)

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)
    except (TypeError, json.JSONDecodeError) as error:
        raise ValueError("Malformed staged text JSON") from error


def _require(condition, reason):
    if not condition:
        raise ValueError("Staged text: " + reason)


def _integer(value, minimum=0):
    return type(value) is int and value >= minimum


def _next_digest(previous, batch):
    return hashlib.sha256(b"ANIMA-SLEEP-TEXT-BATCH\x00\x02" +
                          bytes.fromhex(previous) + _frame(batch)).hexdigest()


class StagedTextConsolidationProcessor(SleepProcessor):
    """Explicit opt-in text adapter, bound to the executor's SleepStore.

    Use build_staged_text_executor for supported same-store assembly. There is
    no retained prefix cache. Reading validates a consistent persisted prefix
    before each operation; only finalize collects its fragments in RAM.
    """

    def __init__(self, *, sleep_store, max_items=32, max_chars=4096):
        if not isinstance(sleep_store, SleepStore):
            raise ValueError("sleep_store must be a SleepStore")
        self.sleep_store = sleep_store
        self.canonical = DeterministicTextConsolidationProcessor(
            max_items=max_items, max_chars=max_chars,
        )
        super().__init__(self.canonical.descriptor)

    def _initial_checkpoint(self, work_item):
        binding = {
            "work_item_id": work_item.public_id,
            "source": work_item.source_ref.to_dict(),
            "limits": {"max_items": self.canonical.max_items,
                       "max_chars": self.canonical.max_chars},
        }
        digest = hashlib.sha256(b"ANIMA-SLEEP-TEXT-C0\x00\x02" + _frame(binding)).hexdigest()
        return dict(binding, codec=CHECKPOINT_CODEC, last_sequence=-1,
                    input_fragments=0, accepted_fragments=0, dropped_empty=0,
                    batch_digest=digest)

    def _validate_envelope(self, work_item, state):
        _require(type(state) is dict and set(state) == CHECKPOINT_FIELDS,
                 "unknown or invalid checkpoint representation")
        self._validate_envelope_with_initial(state, self._initial_checkpoint(work_item))

    @staticmethod
    def _validate_envelope_with_initial(state, initial):
        _require(type(state) is dict and set(state) == CHECKPOINT_FIELDS,
                 "unknown or invalid checkpoint representation")
        for key in ("codec", "work_item_id", "source", "limits"):
            _require(state[key] == initial[key], "checkpoint binding/codec/limits mismatch")
        _require(type(state["source"]) is dict and set(state["source"]) == {"kind", "id"},
                 "invalid source binding")
        _require(type(state["limits"]) is dict and set(state["limits"]) == {"max_items", "max_chars"}
                 and all(_integer(x) for x in state["limits"].values()), "invalid limits")
        _require(_integer(state["last_sequence"], -1), "invalid checkpoint sequence")
        _require(all(_integer(state[k]) for k in
                     ("input_fragments", "accepted_fragments", "dropped_empty")),
                 "invalid checkpoint counters")
        _require(state["input_fragments"] == state["accepted_fragments"] + state["dropped_empty"],
                 "inconsistent checkpoint counters")
        _require(type(state["batch_digest"]) is str and
                 re.fullmatch("[0-9a-f]{64}", state["batch_digest"]) is not None,
                 "invalid batch digest")

    def _validate_batch(self, work_item, batch, sequence):
        _require(type(batch) is dict and set(batch) == BATCH_FIELDS,
                 "unknown or invalid batch representation")
        _require(batch["codec"] == BATCH_CODEC and batch["work_item_id"] == work_item.public_id
                 and batch["source"] == work_item.source_ref.to_dict(), "batch binding mismatch")
        _require(_integer(batch["sequence"]) and batch["sequence"] == sequence,
                 "batch sequence mismatch")
        _require(all(_integer(batch[k]) for k in
                     ("input_fragments", "accepted_fragments", "dropped_empty")),
                 "invalid batch counters")
        _require(type(batch["fragments"]) is list, "invalid batch fragments")
        for entry in batch["fragments"]:
            _require(type(entry) is dict and set(entry) == {"group", "text"}, "invalid fragment")
            _require(type(entry["group"]) is str and bool(entry["group"]) and
                     entry["group"].strip() == entry["group"], "invalid normalized group")
            _require(type(entry["text"]) is str and bool(entry["text"]) and
                     " ".join(entry["text"].split()) == entry["text"], "invalid normalized text")
        _require(batch["accepted_fragments"] == len(batch["fragments"]) and
                 batch["input_fragments"] == batch["accepted_fragments"] + batch["dropped_empty"],
                 "inconsistent batch counters")

    @staticmethod
    def _advance(state, batch):
        return dict(state, last_sequence=batch["sequence"],
                    input_fragments=state["input_fragments"] + batch["input_fragments"],
                    accepted_fragments=state["accepted_fragments"] + batch["accepted_fragments"],
                    dropped_empty=state["dropped_empty"] + batch["dropped_empty"],
                    batch_digest=_next_digest(state["batch_digest"], batch))

    def _read_prefix(self, work_item, checkpoint, *, collect=False):
        legacy = type(checkpoint) is dict and set(checkpoint) == LEGACY_FIELDS
        if legacy:
            self.canonical._validate_checkpoint(checkpoint)
        # One call-local seed/binding, never a cross-call validation cache.
        initial = self._initial_checkpoint(work_item)
        validator = self._validate_envelope
        plain_validator = getattr(validator, "__func__", None) is (
            StagedTextConsolidationProcessor._validate_envelope
        )

        def validate_envelope(state):
            if plain_validator:
                self._validate_envelope_with_initial(state, initial)
            else:
                # Preserve specialized/instance overrides without new arguments.
                validator(work_item, state)

        if not legacy:
            validate_envelope(checkpoint)
        expected = initial
        fragments = [] if collect else None
        last_id = None
        last_state = None
        with self.sleep_store.checkpoint_read_snapshot(work_item.public_id) as (stored, rows):
            _require(stored is not None, "WorkItem missing from reader store")
            identity = ("public_id", "job_id", "work_kind", "source_ref", "processor", "processor_version")
            _require(all(getattr(stored, key) == getattr(work_item, key) for key in identity),
                     "reader WorkItem identity mismatch")
            for sequence, row in enumerate(rows):
                _require(row["sequence"] == sequence, "non-contiguous checkpoint sequence")
                if legacy:
                    state = _strict_json(row["checkpoint_json"])
                    _require(type(state) is dict and set(state) == LEGACY_FIELDS,
                             "mixed checkpoint representations")
                    self.canonical._validate_checkpoint(state)
                    # Preserve decoding/diagnosis of legacy local results.
                    if row["local_result_json"] is not None:
                        _strict_json(row["local_result_json"])
                else:
                    raw = row["checkpoint_json"]
                    if not plain_validator:
                        state = _strict_json(raw)
                        validate_envelope(state)
                    try:
                        batch = _strict_json(row["local_result_json"])
                        self._validate_batch(work_item, batch, sequence)
                        next_expected = self._advance(expected, batch)
                    except (ValueError, TypeError, KeyError):
                        # Keep the former CP-before-batch diagnostic precedence.
                        if plain_validator:
                            validate_envelope(_strict_json(raw))
                        raise
                    if plain_validator:
                        if isinstance(raw, str):
                            try:
                                encoded = raw.encode("utf-8")
                            except UnicodeEncodeError:
                                encoded = None  # let the original decoder decide
                        else:
                            encoded = raw if isinstance(raw, bytes) else None
                        if encoded == canonical_bytes(next_expected):
                            # Exact equality proves every CP field, not merely its
                            # last digest. Every batch was strictly checked above.
                            state = next_expected
                        else:
                            state = _strict_json(raw)
                            validate_envelope(state)
                    expected = next_expected
                    _require(state == expected, "checkpoint prefix counters/digest mismatch")
                    if collect:
                        fragments.extend(batch["fragments"])
                last_id, last_state = row["public_id"], state
            _require(stored.checkpoint_ref == last_id, "persisted checkpoint_ref mismatch")
            if last_state is None:
                wanted = self.canonical.initial_checkpoint(work_item) if legacy else expected
            else:
                wanted = last_state
            _require(checkpoint == wanted, "checkpoint differs from persisted prefix")
        return legacy, fragments

    def _process_chunk(self, work_item, *, chunk, checkpoint):
        legacy, _ = self._read_prefix(work_item, checkpoint)
        if legacy:
            return self.canonical.process_chunk(work_item, chunk=chunk, checkpoint=checkpoint)
        normalized = self.canonical.process_chunk(
            work_item, chunk=chunk, checkpoint=self.canonical.initial_checkpoint(work_item),
        )
        batch = dict(codec=BATCH_CODEC, work_item_id=work_item.public_id,
                     source=work_item.source_ref.to_dict(), sequence=checkpoint["last_sequence"] + 1,
                     fragments=normalized.checkpoint["fragments"],
                     input_fragments=normalized.local_result["input_fragments"],
                     accepted_fragments=normalized.local_result["accepted_fragments"],
                     dropped_empty=normalized.checkpoint["dropped_empty"])
        return ChunkResult(checkpoint=self._advance(checkpoint, batch), local_result=batch)

    def _finalize(self, work_item, *, checkpoint):
        legacy, fragments = self._read_prefix(work_item, checkpoint, collect=True)
        if legacy:
            state = checkpoint
        else:
            state = dict(fragments=fragments, input_fragments=checkpoint["input_fragments"],
                         dropped_empty=checkpoint["dropped_empty"])
        return self.canonical.finalize(work_item, checkpoint=state)


def build_staged_text_executor(*, sleep_store, source_registry, derived_results=None,
                               max_items=32, max_chars=4096):
    """Explicit same-store assembly; legacy/default runtime remains untouched."""
    processor = StagedTextConsolidationProcessor(
        sleep_store=sleep_store, max_items=max_items, max_chars=max_chars,
    )
    return SleepChunkExecutor(
        sleep_store=sleep_store, source_registry=source_registry,
        processor_registry=ProcessorRegistry().register(processor),
        derived_results=derived_results,
    )
