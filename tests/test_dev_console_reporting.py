"""A6.3b bounded index и реальные A3 operations на synthetic inputs."""
from dataclasses import replace
import json
from pathlib import Path
import pytest
from tests.test_dev_console_execution import setup, prepared, snapshot
from scripts import dev_runner as r
from scripts import dev_report as a3
from scripts.dev_console import reporting as api


def test_index_filter_pagination_partial(monkeypatch):
    rows=[dict(directory=str(i),run_id=f'run-{i}',stage='A',status='FAILED' if i%2 else 'COMPLETED',sha='a'*40,utc=f'2026-11-{i+1:02}T00:00:00Z',diagnostic='') for i in range(5)]
    monkeypatch.setattr(api.e,'list_runs',lambda *args:(rows,True))
    from scripts.dev_console.settings import defaults
    settings=replace(defaults(),page_limit=2)
    result=api.history(settings,{'state':'FAILED'},0)
    assert result['partial'] and result['matched']==2
    assert result['rows'][0]['run_id']=='run-3'
    assert api.history(settings,{},1)['rows'][0]['run_id']=='run-2'
    assert api.history(settings,{'from':'2026-11-04'})['matched']==2
    with pytest.raises(ValueError):api.history(settings,{'from':'invalid'})


def report(setup, code=None):
    if code:setup[1]['steps'][0]['argv'][-1]=code
    base=prepared(setup);r.execute(base)
    choice=api.reports(setup[0],base)[0]
    return base,choice


def test_view_and_check_preserve_sources(setup):
    settings,plan,tmp=setup;base,choice=report(setup)
    before=snapshot(base)
    value=api.report_view(settings,base,choice['relative'])
    assert value['receipt']['execution_snapshot']==plan['snapshot']
    assert 'NOT_CHECKED' in value['verification']
    result=api.report_operation(settings,base,'check',choice['version'],choice['relative'])
    assert result['source_check']=='CHECKED_CANONICAL_CURRENT_SOURCES'
    assert snapshot(base)==before
    assert api.history(settings)['rows'][0]['status']=='COMPLETED'


def test_negative_report_stays_negative(setup):
    setup[1]['steps'][0]['outcomes']['1']='FAIL'
    base,choice=report(setup,'raise SystemExit(1)')
    receipt=api.report_view(setup[0],base,choice['relative'])['receipt']
    assert receipt['execution']['status']=='COMPLETED'
    assert 'FAIL' in str(receipt['steps'])


def test_corrupt_receipt_and_missing_artifact(setup):
    setup[1]['steps'][0]['expected_artifacts']=[dict(path='artifacts/missing',required=True,format='text',sha256=None)]
    base,choice=report(setup)
    receipt=api.report_view(setup[0],base,choice['relative'])['receipt']
    assert not receipt['validation']['authoritative_final'] or receipt['execution']['status']!='COMPLETED'
    (base/choice['relative']/'receipt.json').write_text('{broken')
    with pytest.raises(ValueError):api.report_view(setup[0],base,choice['relative'])


def test_changed_sources_and_explicit_partial_recovery(setup):
    settings,plan,tmp=setup;base,choice=report(setup)
    (base/'steps/one.stdout').write_text('modified')
    with pytest.raises(ValueError):api.report_operation(settings,base,'check',choice['version'],choice['relative'])
    # Новый run, без переписывания old report; partial занимает канонический destination.
    destination,obj=a3.generate(base)
    original=(destination/'receipt.json').read_bytes()
    (destination/'COMPLETE.json').unlink()
    with pytest.raises(ValueError,match='Partial'):api.report_operation(settings,base,'generate','2')
    result=api.report_operation(settings,base,'recover','2')
    assert result['directory']!=str(destination)
    assert (destination/'receipt.json').read_bytes()==original


def test_legacy_normalization_and_large_markdown(setup):
    base=prepared(setup);(base/'lifecycle.json').unlink()
    with r.lock(base): pass
    a3.generate(base,version='1')
    choice=api.reports(setup[0],base)[0]
    assert choice['version']=='1'
    (base/choice['relative']/'report.md').write_bytes(b'x'*1100000)
    value=api.report_view(setup[0],base,choice['relative'])
    assert value['truncated'] and len(value['markdown'])==1048576


def test_stale_browser_callbacks_ignore_new_selection():
    from scripts.dev_console.browser_views import BrowserViews
    from types import SimpleNamespace
    from unittest.mock import Mock
    view=BrowserViews.__new__(BrowserViews)
    view.app=SimpleNamespace(revision=3,error=Mock())
    view.generation=2;view.report_generation=4
    callback=Mock();view.callbacks={1:(callback,(2,3,3))}
    view.deliver(SimpleNamespace(operation_id=1,state='SUCCEEDED',value='old'))
    callback.assert_not_called()


def test_gui_explorer_and_check(setup):
    import os,sys,subprocess
    from dataclasses import asdict
    if not os.environ.get('DISPLAY'): pytest.skip('desktop unavailable')
    base,choice=report(setup)
    script='''
import sys,json,time,tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
from scripts.dev_console.settings import validate
s=validate(json.loads(sys.argv[1]))
root=tk.Tk();app=Console(root,settings_path=Path(sys.argv[2]).parent/'absent.json',initial_settings=s,strict_callbacks=True)
root.update()  # cold mapping отделено от 5 s operation deadline
started=time.monotonic();phase=0
app.exit_code=1
def tick():
 global phase
 if time.monotonic()-started>5:app.close();return
 if phase==0 and not app.settings_busy:
  app._apply(s);app.browser.open_report(sys.argv[2]);phase=1
 elif phase==1 and app.browser.current:
  assert app.browser.result_fields['Исполнение']=='COMPLETED'
  app.browser.operate('check');phase=2
 elif phase==2 and app.browser.current['verification'].startswith('CHECKED'):
  app.exit_code=0;app.close();return
 root.after(30,tick)
root.after(30,tick);root.mainloop();sys.exit(app.exit_code)
'''
    subprocess.run([sys.executable,'-B','-c',script,json.dumps(asdict(setup[0])),str(base)],check=True,timeout=12)
