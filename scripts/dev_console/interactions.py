"""Переиспользуемые Tk bindings. Неизменяемые views никогда не редактируются."""
import tkinter as tk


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
        widget=event.widget if event else root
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
        menu.bind('<Unmap>',lambda event:menu.after_idle(menu.destroy))
        for label,name in (('Выделить всё','all'),('Копировать','copy'),('Копировать всё','copy_all'),('Вырезать','cut'),('Вставить','paste'),('Удалить','delete'),('Отменить','undo')):
            if name in ('cut','paste','delete','undo') and not editable(widget):continue
            if name=='undo' and (not isinstance(widget,tk.Text) or not widget.cget('undo')):continue
            menu.add_command(label=label,command=lambda n=name:action(widget,n))
        try:menu.tk_popup(event.x_root,event.y_root)
        finally:menu.grab_release()
        return 'break'
    root.bind_class(tag,'<Button-3>',popup)


def table_menu(root, table, row_at, actions, revision):
    def popup(event):
        item=table.identify_row(event.y)
        if not item:
            table.selection_remove(*table.selection());return 'break'
        table.focus_set();table.selection_set(item)
        row=dict(row_at(item));epoch=revision();menu=tk.Menu(root,tearoff=False)
        menu.bind('<Unmap>',lambda event:menu.after_idle(menu.destroy))
        for label,fn,allowed in actions(row):
            def run(callback=fn):
                try:
                    if revision()==epoch and table.selection()==(item,) and row_at(item).get('directory')==row.get('directory'):callback(row)
                except (KeyError, IndexError, tk.TclError):pass
            menu.add_command(label=label,command=run,state='normal' if allowed else 'disabled')
        try:menu.tk_popup(event.x_root,event.y_root)
        finally:menu.grab_release()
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
