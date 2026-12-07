"""Trusted, opt-in Linux CPU/RAM source for the single service owner."""
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import time
from uuid import uuid4

from anima.core.assembly import build_core
from anima.core.belief import PropertyRule
from anima.core.ingress import SourceRegistration

SUBJECT = "linux.local"
DOMAIN = "linux.utc_ms"
PERIOD = 5.0


@dataclass(frozen=True)
class Sensor:
    code: str
    source: str
    predicate: str
    threshold: int


CPU = Sensor("cpu", "linux.proc.stat", "cpu.nonidle_bp_5s", 500)
RAM = Sensor("ram", "linux.proc.meminfo", "ram.available_bytes", 64 * 1024**2)
SENSORS = (CPU, RAM)


def observation_registrations():
    sources = {s.source: SourceRegistration(s.source, f"anima.linux.{s.code}.v1",
               ("state.property", "sensor.unavailable")) for s in SENSORS}
    rules = {(SUBJECT, s.predicate): PropertyRule(SUBJECT, s.predicate, "integer",
             DOMAIN, (s.source,), 150000) for s in SENSORS}
    return sources, rules


def observation_core(root):
    sources, rules = observation_registrations()
    return build_core(root, sources=sources, properties=rules, goal_actions={},
                      enable_event_retrieval=True)


def read_proc(sensor):
    if sensor == CPU:
        with open("/proc/stat", "rb", buffering=0) as stream:
            return stream.read(1024).partition(b"\n")[0:2]
    with Path("/proc/meminfo").open("rb") as stream:
        return stream.read(32769)


def cpu_fields(raw):
    line, end = raw
    fields = line.split()
    if not end or fields[:1] != [b"cpu"] or len(fields) < 9 or not all(
            field.isdigit() for field in fields[1:]):
        raise ValueError("INVALID_COUNTER")
    return tuple(map(int, fields[1:9]))


def available_bytes(raw):
    if len(raw) > 32768 or not raw.endswith(b"\n"):
        raise ValueError("INVALID_UNIT")
    values = {}
    for line in raw.splitlines():
        fields = line.split()
        if fields[:1] in ([b"MemTotal:"], [b"MemAvailable:"]):
            if (len(fields) != 3 or fields[2] != b"kB" or not fields[1].isdigit()
                    or fields[0] in values):
                raise ValueError("INVALID_UNIT")
            values[fields[0]] = int(fields[1]) * 1024
    available = values.get(b"MemAvailable:", -1)
    if not 0 <= available <= values.get(b"MemTotal:", -1) <= 2**63 - 1:
        raise ValueError("INVALID_UNIT")
    return available


class LinuxObservation:
    def __init__(self, ingress, *, reader=read_proc, clock=time.monotonic,
                 utc_ms=lambda: time.time_ns() // 1_000_000):
        self.ingress, self.reader = ingress, reader
        self.clock, self.utc_ms = clock, utc_ms
        self.epoch = str(uuid4())
        self.sequence = 0
        self.previous_cpu = None
        self.last = {}
        self.counts = Counter()
        self.uncertain = None
        self.due = clock()
        for s in SENSORS:
            belief = ingress.read_belief(SUBJECT, s.predicate)
            if belief["revision"]:
                self.last[s] = (belief["observed_tick"], self.due, belief["value"])

    def start(self):
        self.due = self.clock()
        for sensor, (tick, _, value) in self.last.items():
            self.last[sensor] = tick, self.due, value

    def sample(self, sensor):
        window_us = 0
        try:
            raw = self.reader(sensor)
            now, tick = self.clock(), self.utc_ms()
            if sensor == RAM:
                return tick, available_bytes(raw), None, 0
            fields = cpu_fields(raw)
            previous = self.previous_cpu
            self.previous_cpu = now, tick, fields
            if previous is None:
                return tick, None, "WARMUP", 0
            elapsed = now - previous[0]
            if not 4.5 <= elapsed <= 5.5 or abs(tick - previous[1] - elapsed * 1000) > 250:
                raise ValueError("INVALID_INTERVAL")
            delta = [a-b for a, b in zip(fields, previous[2])]
            total = sum(delta)
            if min(delta) < 0 or total <= 0:
                raise ValueError("INVALID_COUNTER")
            window_us = round(elapsed * 1_000_000)
            return tick, (total-delta[3]-delta[4])*10000//total, None, window_us
        except (OSError, ValueError) as error:
            if sensor == CPU:
                self.previous_cpu = None
            reason = str(error)
            if reason not in {"INVALID_COUNTER", "INVALID_INTERVAL", "INVALID_UNIT"}:
                reason = "READ_ERROR"
            return self.utc_ms(), None, reason, 0

    def register(self, sensor, sample, permitted):
        tick, number, reason, duration = sample
        value = None if reason else {"type": "integer", "value": number}
        if len(self.ingress.pending_event_ids(limit=8)) >= 8:
            return "backpressure"
        if sensor in self.last:
            old_tick, published, old_value = self.last[sensor]
            if tick <= old_tick:
                return "clock_fault"
            age = self.clock() - published
            if age < 60:
                return "rate_limited"
            changed = (old_value is None) != (value is None)
            if old_value is not None and value is not None:
                changed = abs(number - old_value["value"]) >= sensor.threshold
            if not changed and age < 120:
                return "unchanged"
        observed = dict(domain=DOMAIN, value=tick)
        payload = dict(subject_ref=SUBJECT, predicate_ref=sensor.predicate, observed_at=observed,
                       temporal_scope=dict(kind="instant", at=observed), source_revision=tick)
        if reason:
            payload["reason"] = reason
        else:
            payload["value"] = value
        if len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()) > 1024:
            raise ValueError("OBSERVATION_PAYLOAD_LIMIT")
        occurrence = f"{sensor.code}/{self.epoch}/{self.sequence}"
        if sensor == CPU:
            occurrence += f"/{duration}"
        record = dict(contract="core.event/0.1", occurrence_id=occurrence, occurrence_version=1,
                      kind="sensor.unavailable" if reason else "state.property", payload=payload)
        if not permitted():
            return "deferred"
        self.uncertain = occurrence
        result = self.ingress.admit(record, source_ref=sensor.source)
        if result.status not in {"ACCEPTED", "ALREADY_SEEN"}:
            raise RuntimeError(f"OBSERVATION_{result.status}")
        outcome = self.ingress.observation_outcome(result.event_id)
        if outcome is None or outcome["outcome"] not in {"ACCEPTED_NEW", "UPDATED_LATER", "MARKED_UNKNOWN"}:
            raise RuntimeError("OBSERVATION_PROJECTION_CONFLICT")
        self.last[sensor] = tick, self.clock(), value
        self.uncertain = None
        return "published"

    def poll(self, permitted, phase):
        now = self.clock()
        if now < self.due:
            return
        missed = int((now-self.due)//PERIOD)
        self.counts["missed_slots"] += missed
        self.sequence += missed + 1
        self.due = now + PERIOD
        for sensor in SENSORS:
            prefix = sensor.code + "_"
            if not permitted():
                self.counts[prefix+"skipped"] += 1
                if sensor == CPU:
                    self.previous_cpu = None
                continue
            with phase("read", sensor.code):
                sample = self.sample(sensor)
            if sample[2] == "WARMUP":
                self.counts[prefix+"warmup"] += 1
                continue
            if sample[2]:
                self.counts[prefix+sample[2]] += 1
            if not permitted():
                self.counts[prefix+"deferred"] += 1
                continue
            with phase("admission", sensor.code):
                disposition = self.register(sensor, sample, permitted)
            self.counts[prefix+disposition] += 1
