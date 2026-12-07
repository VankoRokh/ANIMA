"""A1.2 bounded sources, exact clocks, pins, policies and durable ownership."""
from contextlib import nullcontext
import errno
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
from types import SimpleNamespace

import pytest

from anima.process_observation import (
    PROCESS_SOURCE, RUNTIME_SOURCE, ProcessObservation, ProcessStat, ProcReader,
    SourceError, load_pin, parse_stat, subject_for,
)


def raw_stat(pid=123, ticks=100, start=99, rss=32, state="S", comm=b"synthetic ) name ("):
    fields = [b"0"]*50
    fields[0] = state.encode()
    for index,value in ((11,ticks),(12,0),(19,start),(21,rss)):
        fields[index] = str(value).encode()
    return str(pid).encode()+b" ("+comm+b") "+b" ".join(fields)+b"\n"


def phase(*_):
    return nullcontext()


class Reader:
    instance = "00000000-0000-0000-0000-000000000001"
    hz = 100
    page = 4096

    def __init__(self,t):
        self.t = t
        self.start = 99
        self.failure = None
        self.state = "S"

    def attach(self,pid=None,expected=None):
        key = dict(instance_id=self.instance,boot_id="synthetic",pid_ns_dev=1,
                   pid_ns_ino=2,pid=pid or 123,starttime=self.start)
        return dict(key=expected or key,fd=1,previous=None)

    def read(self,target):
        if self.failure:
            raise self.failure
        return ProcessStat(target["key"]["pid"],self.state,int(self.t[0]*200),self.start,4096)


def profile(tmp_path,monkeypatch,t=None,two=True,reader=None):
    t = [0.] if t is None else t
    r = reader or Reader(t)
    monkeypatch.setattr("anima.process_observation.load_pin",lambda _,rr:rr.attach(124))
    p = ProcessObservation(r, "fixture" if two else None, clock=lambda:t[0],utc_ms=lambda:1000000+int(t[0]*1000))
    core = p.core(tmp_path)
    core.runtime.wake()
    p.start()
    return p,core,t,r


def test_parser_privacy_boundaries():
    result = parse_stat(raw_stat())
    assert result == ProcessStat(123,"S",100,99,32)
    assert not hasattr(result,"comm")
    assert len(raw_stat(comm=b"x"*3800))<=4096
    assert parse_stat(raw_stat(comm=b"x"*3800)).pid == 123


@pytest.mark.parametrize("data", [b"x"*4097,b"123 (x) S\n",raw_stat()[:-1],
                                  raw_stat(ticks=-1),raw_stat(rss=-1),
                                  raw_stat(start=2**63),b"0 (x) "+raw_stat().split(b") ")[-1]])
def test_invalid_stat_has_fixed_error(data):
    with pytest.raises(SourceError) as caught:
        parse_stat(data)
    assert str(caught.value) in ("INVALID_COUNTER","INVALID_UNIT")


def test_initial_coverage_cap_and_fairness(tmp_path,monkeypatch):
    p,c,t,r = profile(tmp_path,monkeypatch)
    published=[]
    for tick in range(0,601,5):
        t[0]=tick
        before=p.counts["published"]
        p.poll(lambda:True,phase,c.runtime)
        if p.counts["published"]>before:
            published.append(tick)
        c.core_events.drain()
        assert len(p.admissions)<=4 and len(p.last)<=11 and len(p.waiting)<=11
    assert published[:11] == [60,65,70,75,120,125,130,135,180,185,190]
    assert len(p.last)==11
    assert all(sum(ts-60<x<=ts for x in published)<=4 for ts in published)
    with sqlite3.connect(tmp_path/"core_state.db") as db:
        for prop in p.properties:
            times=[v[0] for v in db.execute("SELECT observed_tick FROM core_observations WHERE subject_ref=? AND predicate_ref=? ORDER BY rowid",(prop.subject,prop.predicate))]
            assert all(b-a>=120000 for a,b in zip(times,times[1:]))
            view=c.core_events.ingress.read_belief(prop.subject,prop.predicate,as_of_tick=2000000)
            assert view["freshness"]=="stale"
    assert p.counts["missed_slots"]==0


def test_backpressure_telemetry_uses_current_value(tmp_path,monkeypatch):
    p,c,t,r=profile(tmp_path,monkeypatch,two=False)
    for tick in range(0,136,5):
        t[0]=tick
        p.poll(lambda:True,phase,c.runtime)
        c.core_events.drain()
    ingress=c.core_events.ingress
    pending_prop=next(x for x in p.properties if x.code=="pending")
    # Controlled backlog count, with all source data still sampled each poll.
    actual=ingress.pending_event_ids
    monkeypatch.setattr(ingress,"pending_event_ids",lambda limit=None:tuple(str(i) for i in range(8)))
    t[0]=360
    old=p.counts["published"]
    p.poll(lambda:True,phase,c.runtime)
    assert p.status()["pending_band"]=="high" and p.counts["published"]==old
    saved=ingress.read_belief(pending_prop.subject,pending_prop.predicate,as_of_tick=1360000)
    assert saved["value"]["value"]=="empty"
    monkeypatch.setattr(ingress,"pending_event_ids",actual)
    t[0]=365
    p.poll(lambda:True,phase,c.runtime)
    for tick in range(370,441,5):
        t[0]=tick
        p.poll(lambda:True,phase,c.runtime);c.core_events.drain()
    with sqlite3.connect(tmp_path/"core_state.db") as db:
        assert all(json.loads(x[0])["value"]!="high" for x in db.execute("SELECT value_json FROM core_observations WHERE predicate_ref='runtime.pending_band'"))


@pytest.mark.parametrize("elapsed,skew,reason",[(4.499,0,"INVALID_INTERVAL"),(4.5,0,None),(5.5,0,None),(5.501,0,"INVALID_INTERVAL"),(5,250,None),(5,251,"INVALID_INTERVAL")])
def test_cpu_time_units(tmp_path,monkeypatch,elapsed,skew,reason):
    p,c,t,r=profile(tmp_path,monkeypatch)
    target=p.targets["p0"]
    assert p._sample(target)[1]["cpu"][1]=="WARMUP"
    t[0]=elapsed
    p.utc_ms=lambda:1000000+round(elapsed*1000)+skew
    cpu=p._sample(target)[1]["cpu"]
    assert cpu[1]==reason
    if reason is None:
        assert cpu[0]==20000


@pytest.mark.parametrize("error,present_reason,present_value",[
    (PermissionError(errno.EACCES,"sensitive"),"ACCESS_DENIED",None),
    (FileNotFoundError(errno.ENOENT,"sensitive"),"READ_ERROR",None),
    (ProcessLookupError(errno.ESRCH,"sensitive"),None,False),
    (SourceError("IDENTITY_UNCERTAIN"),"IDENTITY_UNCERTAIN",None)])
def test_unknown_exit_and_warmup(tmp_path,monkeypatch,error,present_reason,present_value):
    p,c,t,r=profile(tmp_path,monkeypatch)
    p._sample(p.targets["p0"])
    r.failure=error
    sampled=p._sample(p.targets["p0"])[1]
    assert sampled["present"][:2]==(present_value,present_reason)
    assert p.targets["p0"]["previous"] is None
    r.failure=None;t[0]=5
    assert p._sample(p.targets["p0"])[1]["cpu"][1]=="WARMUP"


def test_reopen_and_committed_old_incarnation(tmp_path,monkeypatch):
    p,c,t,r=profile(tmp_path,monkeypatch)
    for tick in range(0,191,5):
        t[0]=tick;p.poll(lambda:True,phase,c.runtime);c.core_events.drain()
    t[0]=500
    p.poll(lambda:True,phase,c.runtime)
    pending=set(c.core_events.ingress.pending_event_ids())
    assert pending
    r2=Reader(t);r2.start=100
    again,restored,_,_=profile(tmp_path,monkeypatch,t=t,reader=r2)
    assert subject_for(p.targets["p0"]["key"]) != subject_for(again.targets["p0"]["key"])
    assert all(restored.core_events.ingress.dispatch_receipt(e)["disposition"]=="forwarded" for e in pending)
    prior=again.counts["published"]
    t[0]=559;again.poll(lambda:True,phase,restored.runtime)
    assert again.counts["published"]==prior
    # Previously-known runtime props retain their 120-second reopen hold.
    for tick in range(560,620,5):
        t[0]=tick;again.poll(lambda:True,phase,restored.runtime);restored.core_events.drain()
    with sqlite3.connect(tmp_path/"core_state.db") as db:
        assert db.execute("SELECT max(observed_tick) FROM core_observations WHERE source_ref=?",(RUNTIME_SOURCE,)).fetchone()[0]<=1500000


def test_stop_and_budget_read_boundaries(tmp_path,monkeypatch):
    p,c,t,r=profile(tmp_path,monkeypatch)
    monkeypatch.setattr(r,"read",lambda _:pytest.fail("read admitted without budget"))
    p.poll(lambda:False,phase,c.runtime)
    assert p.counts["budget_skipped"]==2 and not p.last
    assert all(x["previous"] is None for x in p.targets.values())


def test_live_pinned_descriptor_and_private_manifest(tmp_path):
    reader=ProcReader("00000000-0000-0000-0000-000000000001")
    child=subprocess.Popen([sys.executable,"-B","-c","import time; time.sleep(20)"])
    try:
        own=reader.attach()
        assert reader.read(own).pid==os.getpid()
        target=reader.attach(child.pid)
        path=tmp_path/"pin.json"
        path.write_text(json.dumps(dict(schema="anima.process-pin/1",identity=target["key"])))
        path.chmod(0o600)
        pinned=load_pin(path,reader)
        assert reader.read(pinned).pid==child.pid
        path.chmod(0o644)
        with pytest.raises(SourceError):load_pin(path,reader)
        path.chmod(0o600)
        key=dict(target["key"],starttime=target["key"]["starttime"]+1)
        wrong=reader.attach(child.pid,key)
        assert wrong["fd"] is None
        with pytest.raises(SourceError):reader.read(wrong)
        child.terminate();child.wait(timeout=3)
        with pytest.raises((OSError,SourceError)):reader.read(target)
    finally:
        if child.poll() is None:child.kill();child.wait()
        reader.close()


def test_service_sigkill_preserves_committed_sources(tmp_path):
    script="""
import os,signal,sys
from anima.process_observation import ProcessObservation
from anima.service import serve
original=ProcessObservation.start
def accelerate(self):
    original(self)
    self.started-=60
ProcessObservation.start=accelerate
def cut(name,clock,fields):
    if name=='observation_phase' and fields['phase']=='process_admission':
        os.kill(os.getpid(),signal.SIGKILL)
sys.exit(serve(sys.argv[1],process_observation=True,observer=cut))
"""
    with subprocess.Popen([sys.executable,"-B","-c",script,str(tmp_path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
        try:assert child.wait(timeout=12)==-signal.SIGKILL
        finally:
            if child.poll() is None:child.kill();child.wait()
    with sqlite3.connect(tmp_path/"core_state.db") as db:
        ids={r[0] for r in db.execute("SELECT event_id FROM core_events")}
        assert db.execute("SELECT count(*) FROM core_events WHERE source_ref=?",(PROCESS_SOURCE,)).fetchone()[0]==1
    identity=(tmp_path/"identity.json").read_bytes()
    for _ in range(2):
        run=subprocess.run([sys.executable,"-B","-m","anima.service","--data-dir",str(tmp_path),"--process-observation"],
                           input=b'{"op":"stop"}\n',capture_output=True,timeout=12)
        assert run.returncode==0,run.stderr
        assert (tmp_path/"identity.json").read_bytes()==identity
        with sqlite3.connect(tmp_path/"core_state.db") as db:
            assert {r[0] for r in db.execute("SELECT event_id FROM core_dispatch_receipts WHERE disposition='forwarded'")}==ids
        raw=[json.loads(s) for s in (tmp_path/"events.jsonl").read_text().splitlines()]
        assert all(sum(r["id"]==eid for r in raw)==1 for eid in ids)


def test_host_and_process_joint_rate(tmp_path,monkeypatch):
    from anima.linux_observation import LinuxObservation,CPU
    p,c,t,r=profile(tmp_path,monkeypatch)
    host=LinuxObservation(c.core_events.ingress,clock=lambda:t[0],utc_ms=lambda:1000000+int(t[0]*1000),
        reader=lambda sensor:((b"cpu "+b" ".join(str(int(t[0]*100)+1).encode() for _ in range(8)),b"\n")
                              if sensor==CPU else b"MemTotal: 2048 kB\nMemAvailable: 1024 kB\n"))
    host.start()
    combined=[]
    for tick in range(0,401,5):
        t[0]=tick
        before=set(c.core_events.ingress.pending_event_ids())
        host.poll(lambda:True,phase);p.poll(lambda:True,phase,c.runtime)
        combined.extend([tick]*len(set(c.core_events.ingress.pending_event_ids())-before))
        c.core_events.drain()
    assert all(sum(now-60<x<=now for x in combined)<=6 for now in combined)


def test_authority_replay_and_negative_projection(tmp_path,monkeypatch):
    p,c,t,r=profile(tmp_path,monkeypatch)
    ingress=c.core_events.ingress
    t[0]=60;p.poll(lambda:True,phase,c.runtime)
    eid,=ingress.pending_event_ids()
    record=ingress.get_event(eid)
    wire={k:record[k] for k in ("kind","occurrence_id","occurrence_version","payload")}
    wire["contract"]="core.event/0.1"
    assert ingress.admit(wire,source_ref=record["source_ref"]).status=="ALREADY_SEEN"
    forged=ingress.admit(wire,source_ref=RUNTIME_SOURCE)
    assert ingress.observation_outcome(forged.event_id)["outcome"]=="REJECTED_UNAUTHORIZED"
    c.core_events.drain()
    assert ingress.dispatch_receipt(forged.event_id)["disposition"]=="filtered"
    wire["payload"]["value"]["value"]=False
    assert ingress.admit(wire,source_ref=record["source_ref"]).status=="IDENTITY_CONFLICT"


def test_budget_and_utc_recovery(tmp_path,monkeypatch):
    p,c,t,r=profile(tmp_path,monkeypatch)
    for tick in range(0,191,5):
        t[0]=tick;p.poll(lambda:True,phase,c.runtime);c.core_events.drain()
    old=p.counts["published"]
    p.utc_ms=lambda:0
    t[0]=500;p.poll(lambda:True,phase,c.runtime)
    assert p.counts["published"]==old and p.counts["clock_fault"]>0
    assert len(p.admissions)<=4
    p.utc_ms=lambda:2000000
    t[0]=505;p.poll(lambda:True,phase,c.runtime)
    assert p.counts["published"]==old+1


def test_exact_read_cap_and_metadata_failure(tmp_path,monkeypatch):
    reader=ProcReader("00000000-0000-0000-0000-000000000001")
    try:
        target=reader.attach()
        calls=[]
        original=os.read
        def read(fd,limit):
            calls.append(limit)
            return b"x"*limit
        monkeypatch.setattr(os,"read",read)
        with pytest.raises(SourceError,match="INVALID_UNIT"):reader.read(target)
        assert calls==[4096]
        monkeypatch.setattr(os,"read",original)
        original_stat=os.stat
        def changed(path,*args,**kwargs):
            if path=="/proc/self/ns/pid":
                raise OSError(errno.ESRCH,"metadata missing")
            return original_stat(path,*args,**kwargs)
        monkeypatch.setattr(os,"stat",changed)
        with pytest.raises(SourceError,match="IDENTITY_UNCERTAIN"):reader.read(target)
    finally:reader.close()


@pytest.mark.parametrize("wire",['{}','{"schema":"x","schema":"y","identity":{}}','null','x'*2049])
def test_bad_pin_formats(tmp_path,wire):
    reader=ProcReader("00000000-0000-0000-0000-000000000001")
    try:
        path=tmp_path/"pin";path.write_text(wire);path.chmod(0o600)
        with pytest.raises(SourceError,match="INVALID_PIN"):load_pin(path,reader)
    finally:reader.close()


def test_no_second_process_read_after_stop(tmp_path,monkeypatch):
    p,c,t,r=profile(tmp_path,monkeypatch)
    reads=[]
    original=r.read
    def one(target):
        reads.append(target["key"]["pid"])
        return original(target)
    monkeypatch.setattr(r,"read",one)
    p.poll(lambda:not reads,phase,c.runtime)
    assert reads==[123] and not p.last


def test_pin_symlink_and_nonregular_rejected(tmp_path):
    reader=ProcReader("00000000-0000-0000-0000-000000000001")
    try:
        fifo=tmp_path/"fifo"
        os.mkfifo(fifo,0o600)
        with pytest.raises(SourceError):load_pin(fifo,reader)
        link=tmp_path/"link";link.symlink_to(fifo)
        with pytest.raises(OSError):load_pin(link,reader)
    finally:reader.close()
