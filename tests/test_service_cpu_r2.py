"""Owner-approved background-only budget; foreground and SELF stay observable."""
from types import SimpleNamespace
import pytest
from anima.service import ServiceLoop
from tests.test_service_control import Clock, Control
from tests.test_core_p2c_runtime import _core
from tests.test_service_runtime import admit


def test_background_window_ignores_unscoped_foreground_cpu():
    from anima.service import BackgroundCpuWindow
    t=Clock();budget=BackgroundCpuWindow(t.now,t.usage)
    t.cpu=.8
    assert budget.allowed() and budget.total==0
    budget.charge(.06,.1);budget.charge(.06,.2)
    assert budget.used==pytest.approx(.12)
    assert budget.max_overshoot==pytest.approx(.02)
    assert not budget.allowed()
    t.wall=1.;assert budget.allowed()
    assert budget.total==pytest.approx(.12)


def test_spanning_unit_charged_in_full_to_ending_window():
    from anima.service import BackgroundCpuWindow
    t=Clock();b=BackgroundCpuWindow(t.now,t.usage)
    t.wall=.9;b.charge(.09,t.wall);assert b.allowed()
    t.wall=1.2;b.charge(.15,t.wall)
    assert b.used==pytest.approx(.15) and b.started==1.
    assert b.max_overshoot==pytest.approx(.05) and not b.allowed()
    t.wall=2.;assert b.allowed()


def test_commands_do_not_exhaust_background_but_unit_cost_blocks_next(tmp_path):
    core=_core(tmp_path);core.runtime.wake();ids=admit(core,20);t=Clock()
    original=core.core_events.drain
    def drain(*,max_events=32):
        t.cpu+=.06;t.wall+=.01
        return original(max_events=max_events)
    core.runtime.core_events=SimpleNamespace(drain=drain)
    def command(request):t.cpu+=.5;return {'ok':True}
    ctl=Control(t,stop_at=.4,commands=[{'op':'report'},{'op':'report'}])
    loop=ServiceLoop(SimpleNamespace(core=core,handle=command),ctl,lambda x:None,clock=t.now,cpu=t.usage)
    loop.run();status=loop.status()['cpu_accounting']
    assert loop.counters['units']==2
    assert loop.counters['commands']==2
    assert status['background_seconds']==pytest.approx(.12)
    assert status['commands_seconds']==pytest.approx(1.)
    assert status['epoch_self_seconds']==pytest.approx(1.12)
    assert status['other_epoch_seconds']==pytest.approx(0.)
    assert len(core.core_events.ingress.pending_event_ids())==len(ids)-2


def test_stop_is_not_blocked_by_exhausted_background_allowance(tmp_path):
    core=_core(tmp_path);core.runtime.wake();ids=admit(core,1);t=Clock()
    ctl=Control(t,commands=[{'op':'stop'}])
    loop=ServiceLoop(SimpleNamespace(core=core),ctl,lambda x:None,clock=t.now,cpu=t.usage)
    loop.cpu.charge(.11,t.wall);loop.run()
    assert loop.counters['units']==0 and core.core_events.ingress.pending_event_ids()==tuple(ids)


def test_failed_unit_is_charged_once_without_retry(tmp_path):
    core=_core(tmp_path);core.runtime.wake();admit(core,1);t=Clock();calls=[]
    def fail(*,max_events):
        calls.append(max_events);t.cpu+=.08;t.wall+=.01;raise RuntimeError('poison')
    core.runtime.core_events=SimpleNamespace(drain=fail)
    loop=ServiceLoop(SimpleNamespace(core=core),Control(t),lambda x:None,clock=t.now,cpu=t.usage)
    with pytest.raises(RuntimeError,match='poison'):loop.run()
    assert calls==[1] and loop.cpu.total==pytest.approx(.08)


def test_legacy_runtime_unit_context_default_and_validation(tmp_path):
    core=_core(tmp_path);core.runtime.wake()
    assert core.runtime.service_turn()['status']=='IDLE'
    with pytest.raises(TypeError):core.runtime.service_turn(unit_context=object())


def test_unit_crossing_multiple_windows_is_not_split_or_erased():
    from anima.service import BackgroundCpuWindow
    t=Clock();b=BackgroundCpuWindow(t.now,t.usage)
    t.wall=.99;assert b.allowed()
    t.wall=2.5;b.charge(.23,t.wall)
    assert b.started==2. and b.used==pytest.approx(.23)
    assert b.max_overshoot==pytest.approx(.13) and not b.allowed()
    t.wall=3.;assert b.allowed()


@pytest.mark.parametrize('reason',['EOF','SIGINT','SIGTERM'])
def test_control_stop_reason_observed_with_no_background_allowance(tmp_path,reason):
    core=_core(tmp_path);core.runtime.wake();ids=admit(core,1);t=Clock()
    class StopControl(Control):
        def read(self,timeout):self.request_stop(reason);return None
    ctl=StopControl(t)
    loop=ServiceLoop(SimpleNamespace(core=core),ctl,lambda x:None,clock=t.now,cpu=t.usage)
    loop.cpu.charge(.12,t.wall);loop.run()
    assert ctl.stop_reason==reason and loop.counters['units']==0
    assert core.core_events.ingress.pending_event_ids()==tuple(ids)
