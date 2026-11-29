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
