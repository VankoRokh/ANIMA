"""R1 controller boundaries без display и новые service diagnostics."""
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from scripts.dev_console.execution_views import ExecutionViews
from scripts.dev_console import execution as e


def controller():
    view = ExecutionViews.__new__(ExecutionViews)
    view.app = SimpleNamespace(revision=2, settings='settings', status=Mock(), error=Mock())
    view.selection = 4
    view.process_revision = 8
    view.selected = {'directory': 'A'}
    view.process_selected = {'directory': 'B', 'plan': {'run_id': 'B'}}
    view.process_directory = 'B'
    view.callbacks = {}
    view.reset_logs = Mock()
    view.task = Mock()
    view.set_text = Mock()
    view.preview = Mock()
    return view


def test_process_selection_isolated_and_failure_invalidates():
    v = controller()
    v.select_process('C')
    assert v.selected == {'directory': 'A'}
    assert v.selection == 4
    assert v.process_selected is None
    assert v.process_directory == 'C'
    assert v.process_revision == 9
    callback = Mock()
    v.callbacks[1] = (callback, (8, 2))
    v.deliver(SimpleNamespace(operation_id=1, state='SUCCEEDED', value='old'))
    callback.assert_not_called()


def test_test_selection_stale_callback():
    v = controller(); callback = Mock()
    v.callbacks[1] = (callback, 3)
    v.deliver(SimpleNamespace(operation_id=1, state='SUCCEEDED', value='old'))
    callback.assert_not_called()


def test_reconcile_correct_object(monkeypatch):
    v = controller()
    monkeypatch.setattr('scripts.dev_console.execution_views.messagebox.askyesno', lambda *a, **k: True)
    v.app.root = None
    monkeypatch.setattr(e, 'reconcile', Mock(return_value={}))
    v.reconcile()
    args = v.task.call_args.args
    args[1]()
    e.reconcile.assert_called_once_with('settings', 'B')
    assert args[3] == (8, 2)


@pytest.mark.parametrize(('change','message'), [({'checksum':'new'}, 'checksum changed'), ({'state':{'status':'COMPLETED'}}, 'state is not PREPARED'), ({'mismatches':['dirty checkout']}, 'dirty checkout'), ({'mismatches':['snapshot mismatch']}, 'snapshot mismatch'), ({'mismatches':['repository mismatch']}, 'repository mismatch')])
def test_specific_confirmation(monkeypatch, change, message):
    current = dict(directory='A', checksum='old', state={'status':'PREPARED'}, mismatches=[])
    current.update(change)
    monkeypatch.setattr(e, 'preview', lambda *a: current)
    with pytest.raises(e.ServiceError, match=message):
        e.confirm(None, {'directory':'A','checksum':'old'}, 0)


def test_dispatch_focuses_exact_run_beyond_page():
    v = controller(); v.operation_logs = {}; v.app.show_manual = Mock(); v.select_process = Mock(); v.process_details = Mock()
    v.dispatched('/other-page/B', {'operation_log':'/local/log'})
    v.app.show_manual.assert_called_once_with('Процессы')
    v.select_process.assert_called_once_with('/other-page/B')
    assert '/other-page/B' in v.operation_logs


def test_watch_bounded_hidden_terminal_and_no_reconcile():
    v = controller(); v.app.closed = False; v.app.root = Mock(); v.update_selected = Mock()
    v.app.current_section = 'Испытания'; v.watch_count = 0; v.last_observed = {}
    v.watch(); v.update_selected.assert_not_called()
    v.app.current_section = 'Процессы'; v.watch_count = 40
    v.watch(); v.update_selected.assert_not_called()
    v.watch_count = 0; v.last_observed = {'status':'COMPLETED', 'reporting':'READY_DERIVED_ONLY'}
    v.watch(); v.update_selected.assert_not_called()
    v.last_observed = {'status':'COMPLETED', 'reporting':'ABSENT'}
    v.watch(); v.update_selected.assert_called_once()


def test_refresh_preserves_directory_and_page_availability():
    v = controller(); v.offset = 0; v.update_selected = Mock()
    v.table = Mock(); v.table.get_children.return_value = []
    v.previous_button = Mock(); v.next_button = Mock(); v.process_details = Mock()
    v.refresh()
    callback = v.task.call_args.args[2]
    callback(([{'directory':'B','run_id':'full-B','stage':'stage','sha':'a'*40,'status':'FAILED','reporting':'DIAGNOSTIC'}], False))
    v.table.selection_set.assert_called_once_with('0')
    v.next_button.state.assert_called_once_with(['disabled'])
    v.previous_button.state.assert_called_once_with(['disabled'])
    assert v.rows[0]['status'] == 'FAILED'


def test_failed_current_callback_does_not_restore_previous_object():
    v = controller(); v.select_process('new')
    v.callbacks[1] = (Mock(), v.context_token())
    v.deliver(SimpleNamespace(operation_id=1,state='FAILED',error='invalid state',details='diagnostic'))
    assert v.process_selected is None
    assert v.selected['directory'] == 'A'
    v.app.error.assert_called_once()
