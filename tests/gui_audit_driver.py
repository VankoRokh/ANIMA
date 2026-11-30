"""Real Tk widgets/dialog gestures for small synthetic Audit integration tests."""
import time
import _tkinter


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
    """One polling chain, bound to this chooser; never act after its dismissal."""
    deadline=time.monotonic()+3
    if not getattr(root,'_native_gesture_cleanup',False):
        def cleanup(event):
            if event.widget==root:
                timer=getattr(root,'_native_gesture_timer',None)
                if timer:root.after_cancel(timer)
                root._native_gesture_timer=None;root._native_gesture_revision+=1
        root.bind('<Destroy>',cleanup,add='+');root._native_gesture_cleanup=True
    generation=getattr(root,'_native_gesture_revision',0)+1;root._native_gesture_revision=generation
    previous=getattr(root,'_native_gesture_timer',None)
    if previous:root.after_cancel(previous)
    name='.__tk_choosedir' if directory else '.__tk_filedialog';clicked=False
    def schedule(delay):root._native_gesture_timer=root.after(delay,perform)
    def perform():
        nonlocal clicked
        root._native_gesture_timer=None
        if root._native_gesture_revision!=generation:return
        mapped=root.tk.call('winfo','exists',name) and root.tk.call('winfo','viewable',name) and str(root.tk.call('grab','current',name))==name
        if not mapped:
            if clicked:return  # Done/Cancel withdrew the chooser; no stale retries.
            assert time.monotonic()<deadline,'Native dialog not mapped'
            schedule(30);return
        assert time.monotonic()<deadline,'Native selection not completed'
        prefix='::tk::dialog::file::'+name[1:]
        entry=root.tk.getvar(prefix+'(ent)');button=root.tk.getvar(prefix+'(okBtn)')
        if not root.tk.call('winfo','viewable',button):schedule(30);return
        print('native gesture',name,time.monotonic(),flush=True)
        root.tk.call(entry,'delete',0,'end');root.tk.call(entry,'insert',0,path)
        x=int(root.tk.call('winfo','rootx',button))+4;y=int(root.tk.call('winfo','rooty',button))+4
        clicked=True
        root.tk.call('event','generate',button,'<ButtonPress-1>','-x',4,'-y',4,'-rootx',x,'-rooty',y)
        root.tk.call('event','generate',button,'<ButtonRelease-1>','-x',4,'-y',4,'-rootx',x,'-rooty',y,'-state',256)
        schedule(80)  # Directory chooser may navigate before accepting.
    schedule(80)


def wait_for(root,app,predicate,seconds=8):
    end=time.monotonic()+seconds
    while not app.closed and not predicate() and time.monotonic()<end:
        root.tk.dooneevent(_tkinter.ALL_EVENTS | _tkinter.DONT_WAIT);time.sleep(.01)
    assert not app.closed and predicate(),app.details
