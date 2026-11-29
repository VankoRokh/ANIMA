import os,sys,subprocess
import pytest


def test_real_native_dialogs_and_wheel():
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code='''
import tkinter as tk
from tkinter import filedialog,ttk
from scripts.dev_console.interactions import install
from scripts.dev_console.widget_events import install_wheel
from scripts.dev_console.visual import VisualSystem
r=tk.Tk();v=VisualSystem(r);install(r);install_wheel(r);errors=[];r.report_callback_exception=lambda *e:errors.append(str(e[1]))
r.tk.eval('toplevel .native; ttk::entry .native.input; pack .native.input');r.update();r.tk.call('destroy','.native')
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
assert not errors,errors
r.destroy()
'''
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=8)
