from unittest.mock import Mock
from types import SimpleNamespace
from scripts.dev_console.execution_views import ExecutionViews
from scripts.dev_console.presentation import run_summary


def test_selected_row_and_details_share_observation():
    v=ExecutionViews.__new__(ExecutionViews)
    v.rows=[dict(directory='A',run_id='A',stage='stage',sha='a'*40,status='PREPARED',reporting='ABSENT')]
    v.table=Mock();v.process_details=Mock()
    value=dict(v.rows[0],status='COMPLETED',reporting='READY_DERIVED_ONLY')
    v.apply_observation(value)
    assert v.rows[0]['status']=='COMPLETED'
    assert v.table.item.call_args.kwargs['values'][-2:]==('COMPLETED','READY_DERIVED_ONLY')
    assert v.process_details.set.call_args.args[0]==run_summary(value)
