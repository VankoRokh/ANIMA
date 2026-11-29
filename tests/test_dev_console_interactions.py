import os
import pytest
from scripts.dev_console.browser_views import compose_filters
from scripts.dev_console.interactions import action,install,table_menu


def test_search_modes_and_combination():
    for key in ('id','stage','snapshot','state','any'):
        assert compose_filters({'stage':'A'},key,' query ')[key]=='query'
    assert compose_filters({'stage':'A'},'date','2026-01-01..2026-02-01')=={'stage':'A','from':'2026-01-01','to':'2026-02-01'}
    assert compose_filters({},'id','')=={}


def test_text_and_table_interactions():
    if not os.environ.get('ANIMA_UI_TEST_CHILD'):
        import subprocess,sys
        subprocess.run([sys.executable,'-B','-c','from tests.test_dev_console_interactions import test_text_and_table_interactions; test_text_and_table_interactions()'],env=dict(os.environ,ANIMA_UI_TEST_CHILD='1'),check=True,timeout=8)
        return
    import tkinter as tk
    from tkinter import ttk
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    root=tk.Tk()
    try:
        entry=ttk.Entry(root);entry.insert(0,'editable');entry.pack()
        readonly=tk.Text(root);readonly.insert('1.0','immutable');readonly.configure(state='disabled');readonly.pack()
        install(root);root.update()
        entry.focus_force();root.update();entry.event_generate('<Control-a>');root.update()
        assert entry.selection_present()
        for widget,expected in ((entry,'editable'),(readonly,'immutable')):
            action(widget,'all');action(widget,'copy');assert root.clipboard_get()==expected
        for name in ('paste','cut','delete','undo'):action(readonly,name)
        assert readonly.get('1.0','end-1c')=='immutable'
        action(entry,'all');action(entry,'delete');assert entry.get()==''
        table=ttk.Treeview(root);table.pack();table.insert('','end',iid='0',text='run')
        calls=[]
        table_menu(root,table,lambda item:{'directory':'A'},lambda row:[('copy',lambda value:calls.append(value['directory']),True)],lambda:0)
        table.selection_set('0');root.update()
        x,y,w,h=table.bbox('0');table.event_generate('<Button-3>',x=x+2,y=y+2);root.update()
        menu=[child for child in root.winfo_children() if isinstance(child,tk.Menu)][-1]
        menu.invoke(0);menu.unpost();assert calls==['A']
        # Empty-area context click clears the previous selection and never invokes actions.
        table.event_generate('<Button-3>',x=2,y=table.winfo_height()-2);root.update()
        assert table.selection()==()
    finally:root.destroy()


def test_layout_sizes_and_scales(tmp_path):
    if not os.environ.get('ANIMA_UI_TEST_CHILD'):
        import subprocess,sys
        code='import gc; gc.disable(); from pathlib import Path; from tests.test_dev_console_interactions import test_layout_sizes_and_scales; test_layout_sizes_and_scales(Path('+repr(str(tmp_path))+'))'
        subprocess.run([sys.executable,'-B','-c',code],env=dict(os.environ,ANIMA_UI_TEST_CHILD='1'),check=True,timeout=10)
        return
    import tkinter as tk
    from dataclasses import replace
    from scripts.dev_console.app import Console
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    root=tk.Tk();app=Console(root,settings_path=tmp_path/'absent.json')
    try:
        for width,height in ((1024,680),(1440,900)):
            for scale in (.75,1,2):
                root.geometry(f'{width}x{height}')
                app._apply(replace(app.settings,font_scale=scale))
                for name in ('История','Отчёты','Настройки'):
                    app.show(name);root.update_idletasks()
                    assert app.views[name].winfo_width()>100
        # Avoid modal close prompt while synthetic startup settings task is pending.
        app.settings_busy=False
    finally:app.close()


def test_selected_recovery_is_rejected_before_generation(monkeypatch):
    from unittest.mock import Mock
    from scripts.dev_console import reporting as api
    monkeypatch.setattr(api.e,'base_path',lambda *a:'base')
    monkeypatch.setattr(api.e,'tools',lambda *a:None)
    generate=Mock();monkeypatch.setattr(api.dev_report,'generate',generate)
    with pytest.raises(api.e.ServiceError,match='target identity'):
        api.report_operation(None,'run','recover','2','reports/selected-partial')
    generate.assert_not_called()
