"""A1.1 boundaries, durable identities and recovery with real service entry."""
from contextlib import nullcontext
import json
import os
import signal
import sqlite3
import subprocess
import sys

import pytest

from anima.linux_observation import (CPU, RAM, SUBJECT, LinuxObservation,
                                     available_bytes, cpu_fields, observation_core)


@pytest.mark.parametrize("raw", [b"MemAvailable: 2 kB\n", b"MemTotal: 3 kB\nMemAvailable: 2 MB\n",
    b"MemTotal: 1 kB\nMemAvailable: 2 kB\n", b"MemTotal: 3 kB\nMemAvailable: 2 kB",
    b"MemTotal: 3 kB\nMemAvailable: 2 kB\nMemAvailable: 1 kB\n", b"x"*32769])
def test_invalid_ram(raw):
    with pytest.raises(ValueError):
        available_bytes(raw)


def stat(fields):
    return ("cpu "+" ".join(map(str, fields))).encode(), b"\n"


def test_units():
    assert available_bytes(b"MemTotal: 2048 kB\nMemAvailable: 1024 kB\n") == 1048576
    for invalid in [stat([-1]*8), stat([1]*7), (b"cpu 1 2 3 4 5 6 7 8", b"")]:
        with pytest.raises(ValueError):
            cpu_fields(invalid)


@pytest.mark.parametrize("delta,skew,reason", [(4.499,0,"INVALID_INTERVAL"),(4.5,0,None),
    (5.5,0,None),(5.501,0,"INVALID_INTERVAL"),(5,250,None),(5,251,"INVALID_INTERVAL")])
def test_cpu_window(tmp_path, delta, skew, reason):
    times = [0., 1000]
    fields = [0]*10
    sensor = LinuxObservation(observation_core(tmp_path).core_events.ingress,
        reader=lambda _: stat(fields), clock=lambda: times[0], utc_ms=lambda: times[1])
    assert sensor.sample(CPU)[2] == "WARMUP"
    fields[:] = [20,0,10,60,5,2,1,2,99,99]
    times[:] = [delta, round(1000+delta*1000)+skew]
    _, value, outcome, duration = sensor.sample(CPU)
    assert outcome == reason
    if reason is None:
        assert (value, duration) == (3500, round(delta*1e6))


@pytest.mark.parametrize("s", [CPU, RAM])
def test_policy_and_freshness(tmp_path, s):
    ingress = observation_core(tmp_path).core_events.ingress
    t = [0.]
    clock = lambda: t[0]
    source = LinuxObservation(ingress, clock=clock)
    def publish(number, reason=None, tick=None):
        source.sequence += 1
        return source.register(s, (int(t[0]*1000) if tick is None else tick,
                                   number, reason, 0), lambda: True)
    assert publish(100) == "published"
    t[0] = 59.999
    assert publish(100+s.threshold) == "rate_limited"
    t[0] = 60
    assert publish(100+s.threshold-1) == "unchanged"
    assert publish(100+s.threshold) == "published"
    t[0] = 179.999
    assert publish(100+s.threshold) == "unchanged"
    t[0] = 180
    assert publish(100+s.threshold) == "published"
    t[0] = 240
    assert publish(None,"READ_ERROR") == "published"
    view = ingress.read_belief(SUBJECT, s.predicate, as_of_tick=390001)
    assert (view["status"], view["value"], view["last_known"]["value"], view["freshness"]) == (
        "unknown", None, 100+s.threshold, "stale")
    source = LinuxObservation(ingress, clock=clock)
    source.start()
    t[0] = 299
    assert publish(100) == "rate_limited"
    t[0] = 300
    assert publish(100,tick=239999) == "clock_fault"
    assert publish(100) == "published"
    assert ingress.read_belief(SUBJECT,s.predicate,as_of_tick=300000)["freshness"] == "fresh"


def test_backpressure_stop_and_missed_slots(tmp_path):
    ingress = observation_core(tmp_path).core_events.ingress
    t = [0.]
    source = LinuxObservation(ingress,clock=lambda:t[0])
    for i in range(8):
        t[0] += 121
        source.sequence += 1
        assert source.register(CPU,(i,100,None,5000000),lambda:True) == "published"
    assert source.register(RAM,(9,100,None,0),lambda:True) == "backpressure"
    source.poll(lambda:False, lambda *_: nullcontext())
    assert source.counts["missed_slots"] and source.counts["cpu_skipped"] == 1
    assert len(ingress.pending_event_ids()) == 8


def test_service_crash_after_measurement_commit(tmp_path):
    # Kill only this test's child, after admission and before the next drain.
    program = """
import os,signal,sys
from anima.service import serve
def cut(name, clock, fields):
    if name=='observation_phase' and fields['phase']=='admission':
        os.kill(os.getpid(), signal.SIGKILL)
sys.exit(serve(sys.argv[1], linux_observation=True,observer=cut))
"""
    with subprocess.Popen([sys.executable,"-B","-c",program,str(tmp_path)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        try:
            assert child.wait(timeout=12) == -signal.SIGKILL
        finally:
            if child.poll() is None:
                child.kill()
    with sqlite3.connect(tmp_path/"core_state.db") as db:
        event, = db.execute("SELECT event_id FROM core_events").fetchone()
        assert db.execute("SELECT count(*) FROM core_dispatch_receipts").fetchone()[0] == 0
    identity = (tmp_path/"identity.json").read_bytes()
    for _ in range(2):
        run = subprocess.run([sys.executable,"-B","-m","anima.service","--linux-observation",
                              "--data-dir",str(tmp_path)],input=b'{"op":"stop"}\n',
                             capture_output=True,timeout=12,check=True)
        assert json.loads(run.stdout.splitlines()[-1])["op"] == "stopped"
        assert (tmp_path/"identity.json").read_bytes() == identity
        with sqlite3.connect(tmp_path/"core_state.db") as db:
            assert db.execute("SELECT event_id,disposition FROM core_dispatch_receipts").fetchall() == [(event,"forwarded")]
        raw = [json.loads(x) for x in (tmp_path/"events.jsonl").read_text().splitlines()]
        assert [x["payload"]["source_ref"] for x in raw if x["id"]==event] == [RAM.source]


def test_reader_failure_then_new_cpu_pair(tmp_path):
    t = [0]
    fields = [2]*8
    def read(_):
        if not fields:
            raise OSError("unavailable")
        return stat(fields)
    s = LinuxObservation(observation_core(tmp_path).core_events.ingress, reader=read,
                         clock=lambda:t[0], utc_ms=lambda:t[0]*1000)
    assert s.sample(CPU)[2] == "WARMUP"
    t[0] += 5
    assert s.sample(CPU)[2] == "INVALID_COUNTER"
    fields.clear()
    assert s.sample(CPU)[2] == "READ_ERROR"
    fields.extend([2]*8)
    assert s.sample(CPU)[2] == "WARMUP"
    t[0] += 5
    fields[0] -= 1
    assert s.sample(CPU)[2] == "INVALID_COUNTER"


def test_second_source_stops_before_admission(tmp_path):
    ingress = observation_core(tmp_path).core_events.ingress
    s = LinuxObservation(ingress, reader=lambda sensor: stat([0]*8) if sensor == CPU
                         else b"MemAvailable: 1 kB\nMemTotal: 2 kB\n")
    calls = iter((True, True, True, False))
    s.poll(lambda: next(calls), lambda *_: nullcontext())
    assert s.counts == {"missed_slots":0,"cpu_warmup":1,"ram_deferred":1}
    assert not ingress.pending_event_ids()


@pytest.mark.parametrize("cut", ["after_legacy_append","after_legacy_projection","after_core_ack"])
def test_observation_recovery_faults_and_authority(tmp_path, cut):
    core = observation_core(tmp_path)
    dispatcher = core.core_events
    ingress = dispatcher.ingress
    s = LinuxObservation(ingress)
    assert s.register(RAM,(100,1024,None,0),lambda:True) == "published"
    eid, = ingress.pending_event_ids()
    record = ingress.get_event(eid)
    wire = {k:record[k] for k in ("kind","occurrence_id","occurrence_version","payload")}
    wire["contract"] = "core.event/0.1"
    assert ingress.admit(wire,source_ref=RAM.source).status == "ALREADY_SEEN"
    assert ingress.admit(wire,source_ref="other").status == "REJECTED"
    def fail(stage, event):
        if stage == cut:
            raise OSError("cut")
    dispatcher.fault_hook = fail
    with pytest.raises(OSError,match="cut"):
        dispatcher.drain(max_events=1)
    restored = observation_core(tmp_path)
    restored.core_events.drain()
    assert restored.core_events.ingress.dispatch_receipt(eid)["disposition"] == "forwarded"
    assert len([e for e in restored.event_log.load_events() if e["id"]==eid]) == 1
    unauthorized = ingress.admit(wire, source_ref=CPU.source)
    assert ingress.observation_outcome(unauthorized.event_id)["outcome"] == "REJECTED_UNAUTHORIZED"
    restored.core_events.drain()
    assert ingress.dispatch_receipt(unauthorized.event_id)["disposition"] == "filtered"
    wire["payload"]["value"]["value"] += 1
    assert ingress.admit(wire,source_ref=RAM.source).status == "IDENTITY_CONFLICT"
