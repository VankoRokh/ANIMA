"""Real Tk widgets/dialog gestures for small synthetic Audit integration tests."""
import time


def children(widget):
    for child in widget.winfo_children():
        yield child
        yield from children(child)


def click(widget):
    print('gesture layout',str(widget),time.monotonic(),flush=True)
    widget.update_idletasks()
    print('gesture press',str(widget),time.monotonic(),flush=True)
    assert widget.winfo_viewable(),str(widget)
    widget.event_generate('<ButtonPress-1>',x=4,y=4,rootx=widget.winfo_rootx()+4,rooty=widget.winfo_rooty()+4)
    widget.event_generate('<ButtonRelease-1>',x=4,y=4,rootx=widget.winfo_rootx()+4,rooty=widget.winfo_rooty()+4,state=0x100)


def approve(root,title,accept=True):
    deadline=time.monotonic()+3
    def perform():
        dialogs=[w for w in root.winfo_children() if w.winfo_class()=='Toplevel' and w.title()==title]
        if not dialogs:
            assert time.monotonic()<deadline,'Dialog not mapped: '+title
            root.after(30,perform);return
        dialog=dialogs[0]
        # Scope remains visible in a real disclosure, not a mocked yes/no callback.
        next(w for w in children(dialog) if w.winfo_class()=='TButton' and str(w.cget('text')).startswith('Область доступа')).invoke()
        button=next(w for w in children(dialog) if w.winfo_class()=='TButton' and w.cget('text')==('Подтвердить' if accept else 'Отмена'))
        root.after(30,lambda:click(button))
    root.after(40,perform)


def native_select(root,path,directory=False):
    deadline=time.monotonic()+3
    def perform():
        name='.__tk_choosedir' if directory else '.__tk_filedialog'
        if not root.tk.call('winfo','exists',name) or not root.tk.call('winfo','viewable',name) or str(root.tk.call('grab','current',name))!=name:
            assert time.monotonic()<deadline,'Native dialog not mapped'
            root.after(30,perform);return
        # Fill the actual native Tcl Entry and click its real Open/Select button.
        variable='::tk::dialog::file::'+name[1:]+'(ent)'
        print('native ready',name,time.monotonic(),flush=True)
        entry=root.tk.getvar(variable)
        root.tk.call(entry,'delete',0,'end');root.tk.call(entry,'insert',0,path)
        button=root.tk.getvar('::tk::dialog::file::'+name[1:]+'(okBtn)')
        def press():
            print('native press',button,time.monotonic(),flush=True)
            if not root.tk.call('winfo','viewable',button):
                assert time.monotonic()<deadline,'Native button not mapped'
                root.after(30,perform);return
            root.tk.call(entry,'delete',0,'end');root.tk.call(entry,'insert',0,path)
            x=int(root.tk.call('winfo','rootx',button))+4;y=int(root.tk.call('winfo','rooty',button))+4
            root.tk.call('event','generate',button,'<ButtonPress-1>','-x',4,'-y',4,'-rootx',x,'-rooty',y)
            root.tk.call('event','generate',button,'<ButtonRelease-1>','-x',4,'-y',4,'-rootx',x,'-rooty',y,'-state',256)
        root.after(30,press)
        if directory:root.after(110,press)
    root.after(80,perform)


def wait_for(root,app,predicate,seconds=8):
    end=time.monotonic()+seconds
    while not app.closed and not predicate() and time.monotonic()<end:
        root.update();time.sleep(.01)
    assert not app.closed and predicate(),app.details
