"""Isolated Tk tests R2; без запуска workload."""
import os, subprocess, sys
import pytest


def run(code):
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=12)


def test_popup_lifecycle():
    run('''
import tkinter as tk
from scripts.dev_console.interactions import manager
r=tk.Tk();r.update();m=manager(r)
def show():
 menu=tk.Menu(r,tearoff=False);menu.add_command(label='copy',command=lambda:None);m.show(menu,r.winfo_rootx()+10,r.winfo_rooty()+10,r);r.update();return menu
menu=show();assert m.active==menu and r.grab_current()==menu
m.outside(type('E',(),{'x_root':-10,'y_root':-10})());assert m.active is None and r.grab_current() is None
menu=show();menu.invoke(0);assert m.active is None
first=show();second=show();assert not first.winfo_exists()
other=tk.Toplevel(r);other.title('Separate desktop window');other.focus_force();r.update();r.focus_force();r.update()
m.close();assert r.grab_current() is None
show();r.event_generate('<Escape>');r.update();assert m.active is None
show();r.destroy();assert m.active is None
''')
