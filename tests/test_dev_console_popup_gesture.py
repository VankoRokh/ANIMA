"""Полный Tk press/release/motion/left-select, не programmatic menu.invoke."""
import os,subprocess,sys
import pytest


def test_complete_mouse_gestures():
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code='''
import tkinter as tk,time
from tkinter import ttk
from scripts.dev_console.interactions import install,manager,table_menu
r=tk.Tk();e=ttk.Entry(r);e.insert(0,'exact');e.pack();readonly=tk.Text(r);readonly.insert('1.0','protected');readonly.configure(state='disabled');readonly.pack()
install(r);r.focus_force();r.update();m=manager(r)
def emit(w,name,x=8,y=8,state=0):
 w.event_generate(name,x=x,y=y,rootx=w.winfo_rootx()+x,rooty=w.winfo_rooty()+y,state=state);r.update()
def open(widget,hold=False):
 emit(widget,'<ButtonPress-3>')
 menu=m.active;assert menu and menu.winfo_ismapped() and menu.grab_status()=='local'
 if hold:time.sleep(.15);r.update();assert m.active==menu
 emit(menu,'<ButtonRelease-3>',state=0x400)
 assert m.active==menu and menu.winfo_ismapped()
 return menu
def choose(menu,index):
 y=menu.yposition(index)+3
 emit(menu,'<Motion>',y=y);emit(menu,'<ButtonPress-1>',y=y);emit(menu,'<ButtonRelease-1>',y=y,state=0x100)
 assert m.active is None
menu=open(e);choose(menu,2);assert r.clipboard_get()=='exact'
menu=open(e,True);emit(menu,'<Motion>');assert m.active==menu
menu.focus_force();r.update();emit(menu,'<Escape>');assert m.active is None and r.grab_current() is None
menu=open(readonly);choose(menu,2);assert r.clipboard_get()=='protected' and readonly.get('1.0','end-1c')=='protected'
menu=open(e);emit(menu,'<ButtonPress-1>',x=-8,y=-8);assert m.active is None
menu=open(e);m.close();r.update();assert not menu.winfo_exists()
menu=open(e);emit(menu,'<ButtonPress-3>',x=-8,y=-8);second=open(readonly);assert m.active==second and not menu.winfo_exists();m.close();r.update()
modal=tk.Toplevel(r);field=ttk.Entry(modal);field.pack();r.update();modal.grab_set();menu=open(field);choose(menu,0);assert r.grab_current()==modal
menu=open(field);field.destroy();r.update();assert m.active is None and r.grab_current()==modal
modal.grab_release();modal.destroy()
table=ttk.Treeview(r);table.pack();table.insert('','end',iid='row',text='one');r.update();epoch=[0];calls=[]
table_menu(r,table,lambda item:{'directory':'B'},lambda row:[('Select',lambda value:calls.append(value['directory']),True)],lambda:epoch[0])
x,y,w,h=table.bbox('row');emit(table,'<ButtonPress-3>',x=x+3,y=y+3);menu=m.active;emit(menu,'<ButtonRelease-3>',state=0x400);choose(menu,0);assert calls==['B']
emit(table,'<ButtonPress-3>',x=x+3,y=y+3);menu=m.active;emit(menu,'<ButtonRelease-3>',state=0x400);epoch[0]+=1;choose(menu,0);assert calls==['B']
# navigation closes through the same manager, no operation is executed.
menu=open(e);m.close();assert m.active is None
r.destroy()
print('GREEN: complete click-release-select, hold, readonly, table identity, stale revision, modal restore, outside/Escape/owner/navigation')
'''
    subprocess.run([sys.executable,'-B','-c',code],check=True,timeout=12)


def test_callback_assertion_is_not_timeout(tmp_path):
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    code="""
import tkinter as tk
from pathlib import Path
from scripts.dev_console.app import Console
root=tk.Tk();app=Console(root,settings_path=Path(__import__('sys').argv[1]),strict_callbacks=True)
def failure():raise AssertionError('callback-canary')
root.after(0,failure);root.mainloop()
assert app.closed and app.exit_code==1 and 'callback-canary' in app.callback_failure
"""
    subprocess.run([sys.executable,'-B','-c',code,str(tmp_path/'absent')],check=True,timeout=7)
