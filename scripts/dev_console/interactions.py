"""Переиспользуемые Tk bindings. Неизменяемые views никогда не редактируются."""
import tkinter as tk



class PopupManager:
    """Один local grab только на время открытого меню, без topmost окон."""
    def __init__(self, root):
        self.root=root;self.active=None;self.previous_grab=None
        root.bind_all('<Escape>',lambda event:self.close(),add='+')
        root.bind_all('<ButtonPress>',self.outside,add='+')
        root.bind_all('<FocusOut>',lambda event:root.after_idle(self.check_focus),add='+')
        root.bind('<Destroy>',lambda event:self.close() if event.widget==root else None,add='+')

    def close(self):
        menu=self.active;self.active=None
        previous=self.previous_grab;self.previous_grab=None
        if menu:
            try:menu.grab_release();menu.unpost();self.root.after_idle(menu.destroy)
            except tk.TclError:pass
        if previous:
            try:
                if previous.winfo_exists():previous.grab_set()
            except tk.TclError:pass

    def outside(self,event):
        menu=self.active
        if menu and not (menu.winfo_rootx()<=event.x_root<menu.winfo_rootx()+menu.winfo_width() and menu.winfo_rooty()<=event.y_root<menu.winfo_rooty()+menu.winfo_height()):self.close()

    def check_focus(self):
        if self.active:
            try:
                if self.root.focus_displayof() is None:self.close()
            except tk.TclError:self.close()

    def show(self, menu, x, y, owner):
        self.close();self.previous_grab=self.root.grab_current();self.active=menu
        for index in range((menu.index('end') or 0)+1):
            if menu.type(index)=='command':
                command=menu.entrycget(index,'command')
                menu.entryconfigure(index,command=lambda cmd=command:self.invoke(cmd))
        owner.bind('<Destroy>',lambda event:self.close() if self.active==menu and event.widget==owner else None,add='+')
        # Native Menu <ButtonRelease> invokes/unposts for every button, including
        # release of the opening right click. This menu owns its mouse lifecycle.
        def right_press(event):
            if not (0<=event.x<menu.winfo_width() and 0<=event.y<menu.winfo_height()):self.close()
            return 'break'
        menu.bind('<ButtonPress-3>',right_press)
        menu.bind('<ButtonRelease-3>',lambda event:'break')
        def left_press(event):
            if not (0<=event.x<menu.winfo_width() and 0<=event.y<menu.winfo_height()):self.close()
            return 'break'
        def left_release(event):
            if self.active!=menu:return 'break'
            if 0<=event.x<menu.winfo_width() and 0<=event.y<menu.winfo_height():
                index=menu.index('@'+str(event.y))
                if index is not None and menu.type(index)=='command' and menu.entrycget(index,'state')!='disabled':
                    menu.invoke(index)
            else:self.close()
            return 'break'
        menu.bind('<ButtonPress-1>',left_press)
        menu.bind('<ButtonRelease-1>',left_release)
        menu.bind('<Escape>',lambda event:(self.close(),'break')[1])
        menu.post(x,y);menu.grab_set();menu.focus_set()
        menu.bind('<Unmap>',lambda event:self.close() if self.active==menu else None)
        menu.bind('<FocusOut>',lambda event:self.close() if self.active==menu else None)

    def invoke(self,command):
        # Tcl command остаётся зарегистрированным до завершения callback.
        menu=self.active
        try:
            if command:self.root.tk.call(command)
        finally:
            if self.active==menu:self.close()


def manager(root):
    root=root._root()
    if not hasattr(root,'_anima_popups'):root._anima_popups=PopupManager(root)
    return root._anima_popups

def editable(widget):
    return str(widget.cget('state')) not in ('readonly','disabled')


def content(widget):
    return widget.get('1.0','end-1c') if isinstance(widget,tk.Text) else widget.get()


def select_all(widget):
    if isinstance(widget,tk.Text):widget.tag_add('sel','1.0','end-1c')
    else:widget.selection_range(0,'end')
    return 'break'


def action(widget, name):
    if name=='all':return select_all(widget)
    if name=='copy_all':text=content(widget)
    elif name=='copy':
        try:text=widget.get('sel.first','sel.last') if isinstance(widget,tk.Text) else widget.selection_get()
        except tk.TclError:return 'break'
    else:
        if not editable(widget):return 'break'
        if name=='delete':
            try:
                if isinstance(widget,tk.Text):widget.delete('sel.first','sel.last')
                else:widget.delete(widget.index('sel.first'),widget.index('sel.last'))
            except tk.TclError:
                widget.delete('insert','insert+1c') if isinstance(widget,tk.Text) else widget.delete(widget.index('insert'))
        else:widget.event_generate({'cut':'<<Cut>>','paste':'<<Paste>>','undo':'<<Undo>>'}[name])
        return 'break'
    widget.clipboard_clear();widget.clipboard_append(text)
    return 'break'


def install(root):
    tag='AnimaTextActions'
    def attach(event=None):
        from .widget_events import resolve
        widget=resolve(root,event.widget if event else root)
        if widget is None:return
        if widget.winfo_class() in ('Entry','TEntry','Text','TCombobox') and tag not in widget.bindtags():
            widget.bindtags((tag,)+widget.bindtags())
    root.bind_all('<Map>',attach,add='+')
    def walk(widget):
        attach(type('Event',(),{'widget':widget})())
        for child in widget.winfo_children():walk(child)
    walk(root)
    for key,name in (('a','all'),('c','copy'),('v','paste'),('x','cut'),('z','undo')):
        root.bind_class(tag,'<Control-'+key+'>',lambda ev,n=name:action(ev.widget,n))
        root.bind_class(tag,'<Control-'+key.upper()+'>',lambda ev,n=name:action(ev.widget,n))
    root.bind_class(tag,'<Delete>',lambda ev:action(ev.widget,'delete'))
    def popup(event):
        widget=event.widget;widget.focus_set();menu=tk.Menu(root,tearoff=False)
        for label,name in (('Выделить всё','all'),('Копировать','copy'),('Копировать всё','copy_all'),('Вырезать','cut'),('Вставить','paste'),('Удалить','delete'),('Отменить','undo')):
            if name in ('cut','paste','delete','undo') and not editable(widget):continue
            if name=='undo' and (not isinstance(widget,tk.Text) or not widget.cget('undo')):continue
            menu.add_command(label=label,command=lambda n=name:action(widget,n))
        manager(root).show(menu,event.x_root,event.y_root,widget)
        return 'break'
    root.bind_class(tag,'<Button-3>',popup)


def table_menu(root, table, row_at, actions, revision, on_select=None):
    def popup(event):
        item=table.identify_row(event.y)
        if not item:
            table.selection_remove(*table.selection())
            if on_select:on_select()
            return 'break'
        table.focus_set();table.selection_set(item)
        if on_select:on_select()
        row=dict(row_at(item));epoch=revision();menu=tk.Menu(root,tearoff=False)
        for label,fn,allowed in actions(row):
            def run(callback=fn):
                try:
                    if revision()==epoch and table.selection()==(item,) and row_at(item).get('directory')==row.get('directory'):callback(row)
                except (KeyError, IndexError, tk.TclError):pass
            menu.add_command(label=label,command=run,state='normal' if allowed else 'disabled')
        manager(root).show(menu,event.x_root,event.y_root,table)
        return 'break'
    table.bind('<Button-3>',popup)


def run_actions(app, row, report, primary):
    valid=not row.get('diagnostic') and row.get('status') not in ('UNKNOWN','NON_RUN_AGGREGATE') and row.get('kind','REGISTERED')=='REGISTERED'
    def copy(key):
        def run(value):app.root.clipboard_clear();app.root.clipboard_append(str(value.get(key,'UNKNOWN')))
        return run
    from .presentation import run_summary
    return [('Открыть отчёт',lambda value:report(value['directory']),valid),
            ('Первичные результаты',lambda value:primary(value['directory']),valid),
            ('Копировать Run ID',copy('run_id'),True),('Копировать SHA',copy('sha'),True),
            ('Копировать путь',copy('directory'),True),
            ('Подробности',lambda value:app.error(run_summary(value),str(value)),True)]
