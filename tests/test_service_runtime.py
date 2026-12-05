"""F14 service boundary: real dispatcher, no extra lifecycle drains."""
import pytest
from tests.test_core_p2c_runtime import _core, _event, SOURCE
from anima.core.assembly import build_core


def admit(core, n):
    return [core.core_events.ingress.admit(_event(f'service:{i}',tick=100+i),source_ref=SOURCE).event_id for i in range(n)]


def test_service_requires_successful_wake_and_reports_missing_dispatcher(tmp_path):
    core=build_core(tmp_path)
    with pytest.raises(RuntimeError): core.runtime.service_turn()
    core.runtime.wake()
    assert core.runtime.service_turn()['status']=='NOT_CONFIGURED'
    core.runtime.sleep()
    with pytest.raises(RuntimeError): core.runtime.service_turn()


def test_service_counts_all_dispatches_but_each_service_call_is_one(tmp_path,monkeypatch):
    core=_core(tmp_path);r=core.runtime
    calls=[];original=core.core_events.drain
    def drain(*,max_events=32):
        calls.append(max_events);return original(max_events=max_events)
    monkeypatch.setattr(core.core_events,'drain',drain)
    r.wake();assert calls==[32]
    ids=admit(core,12);calls.clear();before=r.service_status()['dispatch']['attempted']
    out=r.service_turn()
    assert out['status']=='QUOTA' and out['processed']==8 and out['units']==8
    assert calls==[1]*8
    assert r.service_status()['dispatch']['attempted']==before+8
    assert core.core_events.ingress.pending_event_ids()==tuple(ids[8:])
    assert core.state.get()['events_processed']==core.event_processing.finalized_count()


@pytest.mark.parametrize('policy,status', [('stop','STOP_REQUESTED'),('cpu','CPU_BUDGET')])
def test_policy_checked_between_units(tmp_path,monkeypatch,policy,status):
    core=_core(tmp_path);core.runtime.wake();admit(core,10)
    calls=[];original=core.core_events.drain
    def drain(*,max_events=32):
        calls.append(max_events);return original(max_events=max_events)
    monkeypatch.setattr(core.core_events,'drain',drain)
    out=core.runtime.service_turn(should_stop=lambda: policy=='stop' and len(calls)>0,
                                  cpu_allowed=lambda: not(policy=='cpu' and len(calls)>0))
    assert out['status']==status and out['processed']==1 and calls==[1]


def test_deadline_is_cooperative_not_interrupt_inside_dispatch(tmp_path,monkeypatch):
    core=_core(tmp_path);core.runtime.wake();admit(core,5);clock=[0.0]
    original=core.core_events.drain
    def slow(*,max_events=32):
        clock[0]+=.06;return original(max_events=max_events)
    monkeypatch.setattr(core.core_events,'drain',slow)
    out=core.runtime.service_turn(monotonic=lambda:clock[0])
    assert out['units']==2 and out['status']=='DEADLINE'
    assert out['wall_overshoot_seconds']==pytest.approx(.02)


@pytest.mark.parametrize('entry',['service','input','sleep','wake'])
def test_dispatch_override_cannot_reenter_runtime_writer(tmp_path,monkeypatch,entry):
    core=_core(tmp_path);r=core.runtime;r.wake()
    def nested(*,max_events):
        return {'service':r.service_turn,'input':lambda:r.user_input('nested'),
                'sleep':r.sleep,'wake':r.wake}[entry]()
    monkeypatch.setattr(core.core_events,'drain',nested)
    with pytest.raises(RuntimeError,match='during service'):
        r.service_turn()
    assert not r._service_active and not r.service_status()['ready']
    assert r.service_status()['dispatch']['failed']==1
    with pytest.raises(RuntimeError,match='startup'):
        r.service_turn()


def test_wrong_thread_is_rejected_without_dispatch(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    core=_core(tmp_path);core.runtime.wake();before=core.runtime.service_status()
    with ThreadPoolExecutor(1) as pool:
        error=pool.submit(core.runtime.service_turn).exception()
    assert isinstance(error,RuntimeError) and 'owner thread' in str(error)
    assert core.runtime.service_status()==before


def test_fault_after_ack_is_not_retried_by_service(tmp_path):
    core=_core(tmp_path);r=core.runtime;r.wake();ids=admit(core,1);calls=[]
    def fault(stage,event_id):
        if stage=='after_core_ack':
            calls.append(event_id);raise RuntimeError('after ack')
    core.core_events.fault_hook=fault
    with pytest.raises(RuntimeError,match='after ack'): r.service_turn()
    assert core.core_events.ingress.pending_event_ids()==()
    with pytest.raises(RuntimeError,match='startup'): r.service_turn()
    assert calls==ids


def test_specialised_dispatch_and_independent_status_copies(tmp_path):
    from anima.core.dispatch import CoreEventDispatcher
    core=_core(tmp_path)
    class Specialised(CoreEventDispatcher):
        def drain(self,*,max_events=32):
            self.limits.append(max_events)
            return super().drain(max_events=max_events)
    old=core.core_events
    special=Specialised(ingress=old.ingress,event_log=old.event_log,event_processing=old.event_processing)
    special.limits=[];core.runtime.core_events=special
    core.runtime.wake();admit(core,1)
    result=core.runtime.service_turn()
    assert result['processed']==1 and special.limits==[32,1,1]
    snapshot=core.runtime.service_status();snapshot['dispatch']['attempted']=-1;snapshot['service']['units_attempted']=-1
    assert core.runtime.service_status()['dispatch']['attempted']==3
    assert core.runtime.service_status()['service']['units_attempted']==2


def test_clock_error_releases_guard_and_disables_failed_service(tmp_path):
    core=_core(tmp_path);core.runtime.wake()
    def fail():raise ValueError('clock failure')
    with pytest.raises(ValueError,match='clock'):core.runtime.service_turn(monotonic=fail)
    assert not core.runtime._service_active
    assert core.runtime.service_status()['service']['failed_turns']==1
    assert not core.runtime.service_status()['ready']
