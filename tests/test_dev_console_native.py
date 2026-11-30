import os,sys,subprocess
import pytest


def test_real_native_dialogs_and_wheel():
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code='''
import tkinter as tk
from tkinter import filedialog,ttk
from scripts.dev_console.interactions import install
from scripts.dev_console.widget_events import install_wheel,resolve
from scripts.dev_console.visual import VisualSystem
r=tk.Tk();v=VisualSystem(r);install(r);install_wheel(r);errors=[];r.report_callback_exception=lambda *e:errors.append(str(e[1]))
listing=tk.Listbox(r);listing.pack();listing.insert('end','Exact declaration');original=listing.cget('background');v.apply('dark');r.update();assert listing.cget('background')=='#222933';v.apply('system');assert listing.cget('background')==original
r.tk.eval('toplevel .native; ttk::entry .native.input; pack .native.input');r.update();assert resolve(r,'.native.input') is None
r.tk.call('destroy','.native');assert resolve(r,'.native.input') is None and resolve(r,123) is None
removed=ttk.Entry(r);removed.destroy();assert resolve(r,removed) is None
def cancel():
 for name in r.tk.splitlist(r.tk.call('winfo','children','.')):
  if str(name)!='.':
   try:
    if r.tk.call('winfo','toplevel',name)==name:r.tk.call('destroy',name)
   except tk.TclError:pass
r.after(150,cancel)
try:filedialog.askopenfilename(parent=r)
except tk.TclError:pass  # cancellation by destroying native dialog
r.after(150,cancel)
try:filedialog.askdirectory(parent=r)
except tk.TclError:pass
frame=ttk.Frame(r);frame.pack();canvas=tk.Canvas(frame,height=100);canvas.pack();inner=ttk.Frame(canvas);canvas.create_window(0,0,window=inner,anchor='nw');text=tk.Text(inner,height=3);text.pack();text.insert('1.0','line\\n'*100);canvas.configure(scrollregion=(0,0,100,2000));r.update()
before=text.yview();outer=canvas.yview();text.event_generate('<Button-5>');r.update();assert text.yview()!=before and canvas.yview()==outer
from scripts.dev_console.visual import confirm_action
modal=tk.Toplevel(r);modal.update_idletasks();modal.grab_set()
def escape():
 dialogs=[w for w in r.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='Cancel check']
 assert dialogs
 d=dialogs[0];d.focus_force();d.event_generate('<Escape>')
r.after(100,escape);assert confirm_action(r,'Cancel check','Read only test','Scope') is False
assert r.grab_current()==modal;modal.grab_release();modal.destroy()
assert not errors,errors
r.destroy()
'''
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=8)


def test_native_driver_stops_after_selection_and_owner_close(tmp_path):
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code='''
import tkinter as tk,time,tempfile
from tkinter import filedialog
from pathlib import Path
from tests.gui_audit_driver import native_select
r=tk.Tk();errors=[];r.report_callback_exception=lambda *e:errors.append(str(e[1]));r.update()
with tempfile.TemporaryDirectory() as directory:
 path=Path(directory)/'synthetic.zip';path.write_bytes(b'selected only, not a package')
 native_select(r,directory,directory=True)
 assert filedialog.askdirectory(parent=r,initialdir='/')==directory
 native_select(r,str(path))
 assert filedialog.askopenfilename(parent=r,initialdir=directory)==str(path)
 end=time.monotonic()+.3
 while time.monotonic()<end:r.update();time.sleep(.01)
 assert r._native_gesture_timer is None and not errors,errors
 native_select(r,str(path));r.destroy();assert r._native_gesture_timer is None
'''
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=8)


def test_audit_context_selection_precedes_menu_revision():
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code='''
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import Mock
from scripts.dev_console.audit_views import AuditViews
from scripts.dev_console.interactions import table_menu,manager
r=tk.Tk();r.geometry('450x250');errors=[];r.report_callback_exception=lambda *e:errors.append(str(e[1]))
v=AuditViews.__new__(AuditViews);v.app=SimpleNamespace(root=r,revision=1);v.generation=0;v.selected={'directory':'old'};v.row_selection=None;v.summary=tk.StringVar();v.refresh=Mock()
v.rows=[{'directory':'/tmp/selected-package-root','state':'PACKAGE_ROOT','diagnostic':'nested root'}]
t=ttk.Treeview(r,columns=('id',),show='headings');t.pack(fill='both',expand=True);t.insert('','end',iid='0',values=('root',));v.table=t
t.bind('<<TreeviewSelect>>',v.select_row)
table_menu(r,t,lambda item:v.rows[int(item)],lambda row:[('Open nested',lambda value:v.open_index(value['directory']),True)],lambda:(v.app.revision,v.generation),on_select=v.select_row)
r.focus_force();r.update()
def emit(w,name,x,y,state=0):
 w.event_generate(name,x=x,y=y,rootx=w.winfo_rootx()+x,rooty=w.winfo_rooty()+y,state=state);r.update()
x,y,width,height=t.bbox('0');emit(t,'<ButtonPress-3>',x+4,y+4);m=manager(r).active;assert m
emit(m,'<ButtonRelease-3>',8,8,0x400);yy=m.yposition(0)+3
emit(m,'<ButtonPress-1>',8,yy);emit(m,'<ButtonRelease-1>',8,yy,0x100)
assert v.index_root=='/tmp/selected-package-root' and v.refresh.call_count==1
emit(t,'<ButtonPress-3>',8,200);assert manager(r).active is None and v.selected is None and v.row_selection is None
assert not errors,errors
r.destroy()
'''
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=8)


def test_observer_returns_when_ready_with_a_continuously_busy_tk_queue():
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code="""
import tkinter as tk
from types import SimpleNamespace
from tests.gui_audit_driver import wait_for
r=tk.Tk();state={'ready':False,'timer':None,'ticks':0}
def busy():
 state['ticks']+=1;state['timer']=r.after(0,busy)
state['timer']=r.after(0,busy);r.after(50,lambda:state.update(ready=True))
wait_for(r,SimpleNamespace(closed=False,details='busy queue'),lambda:state['ready'],1)
assert state['ticks']>0
r.after_cancel(state['timer']);r.destroy()
"""
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=3)
