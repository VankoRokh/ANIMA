"""Isolated Tk tests R2; без запуска workload."""
import os, subprocess, sys
import pytest


def run(code,theme="system",size="760x540"):
    if not os.environ.get('DISPLAY'):pytest.skip('desktop unavailable')
    result=subprocess.run([sys.executable,'-B','-c',code],check=False,timeout=30,env=dict(os.environ,ANIMA_THEME_TEST=theme,ANIMA_SIZE_TEST=size))
    if result.returncode==77:pytest.skip('WM did not allow synthetic foreign app focus; owner Alt-Tab check required')
    result.check_returncode()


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
first=show();second=show();r.update_idletasks();assert not first.winfo_exists()
other=tk.Toplevel(r);other.title('Separate desktop window');other.focus_force();r.update();r.focus_force();r.update()
m.close();assert r.grab_current() is None
show();r.event_generate('<Escape>');r.update();assert m.active is None
show();r.destroy();assert m.active is None
''')


@pytest.mark.parametrize("size",["760x540","900x900","1024x680","1440x900"])
@pytest.mark.parametrize("theme",["system","light","dark","graphite"])
def test_themes_layout_confirmation_and_metrics(theme,size):
    run('''
import gc;gc.disable()
import tkinter as tk,tempfile
from pathlib import Path
from dataclasses import replace
from scripts.dev_console.app import Console
from scripts.dev_console.visual import report_fields,confirmation
from scripts.dev_console.settings import defaults,save,load
from scripts import dev_runner as runner
root=tk.Tk();tmp=tempfile.TemporaryDirectory();app=Console(root,settings_path=Path(tmp.name)/'absent')
for mode in (__import__('os').environ['ANIMA_THEME_TEST'],):
 for size in (__import__('os').environ['ANIMA_SIZE_TEST'],):
  for scale in (.75,1,2):
   root.geometry(size);app._apply(replace(app.settings,theme=mode,font_scale=scale));root.update_idletasks()
   assert app.nav_choice.get()==app.current_section
   for section in ('История','Отчёты','Настройки'):
    app.show(section);root.update_idletasks();assert app.views[section].winfo_width()>100
app.nav_override=False;app.adapt();assert not app.navigation.winfo_ismapped()
app.nav_override=True;app.adapt();root.update_idletasks();assert app.navigation.winfo_ismapped()
s=replace(defaults(),theme='graphite');path=Path(tmp.name)/'settings.json';save(path,s);assert load(path)==s
assert report_fields({},'NOT_CHECKED')['passed']=='UNKNOWN'
obj={'steps':[{'normalized':{'status':'FAIL','counts':{'passed':2,'failed':1,'errors':0,'skipped':1}}}]}
assert report_fields(obj,'NOT_CHECKED')['failed']=='1'
value={'plan':runner.documentation_plan(Path.cwd(),'synthetic-dialog'),'state':{'status':'PREPARED'}}
def cancel():
 for child in root.winfo_children():
  if isinstance(child,tk.Toplevel):child.destroy()
root.after(80,cancel);assert confirmation(root,value,'a'*64) is False
def accept():
 def walk(widget):
  for child in widget.winfo_children():
   if child.winfo_class()=='TButton' and child.cget('text')=='Запустить':child.invoke();return
   walk(child)
 for child in root.winfo_children():
  if isinstance(child,tk.Toplevel):walk(child)
root.after(80,accept);assert confirmation(root,value,'a'*64) is True
app.settings_busy=False;app.close();tmp.cleanup()
''',theme,size)


def test_popup_foreign_desktop_focus():
    run('''
import tkinter as tk,subprocess,sys,time
from scripts.dev_console.interactions import manager
r=tk.Tk();r.focus_force();r.update();m=manager(r)
menu=tk.Menu(r,tearoff=False);menu.add_command(label='Copy');m.show(menu,30,30,r);r.update()
p=subprocess.Popen([sys.executable,'-B','-c','import tkinter as t;r=t.Tk();r.title("ANIMA synthetic foreign window");r.after(80,r.focus_force);r.after(700,r.destroy);r.mainloop()'])
end=time.monotonic()+1
while time.monotonic()<end:r.update();time.sleep(.02)
p.wait(timeout=2)
if m.active is not None and r.focus_displayof() is not None:
 m.close();r.destroy();raise SystemExit(77)
assert m.active is None and r.grab_current() is None
r.focus_force();r.update();menu=tk.Menu(r,tearoff=False);menu.add_command(label='Again');m.show(menu,30,30,r);assert m.active is menu
m.close();r.destroy()
''')


def test_palette_contrast():
    from scripts.dev_console.visual import PALETTES
    def luminance(color):
        rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
        rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
        return sum(v*w for v,w in zip(rgb,(.2126,.7152,.0722)))
    for palette in PALETTES.values():
        for foreground,background in (('text','panel'),('text','selected'),('muted','bg')):
            a,b=sorted((luminance(palette[foreground]),luminance(palette[background])))
            assert (b+.05)/(a+.05)>=4.5


def test_primary_hover_foreground():
    run('''
import tkinter as tk
from scripts.dev_console.visual import VisualSystem
root=tk.Tk();v=VisualSystem(root)
for mode in ('light','dark','graphite'):
 v.apply(mode)
 foreground=v.style.lookup('Primary.TButton','foreground',('active',))
 assert foreground==('#FFFFFF' if mode=='light' else '#14181F')
root.destroy()
''')
