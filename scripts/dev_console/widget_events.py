"""Safe Python widget resolution; Tcl-created native controls retain Tk bindings."""
import tkinter as tk


def resolve(root,target):
    if isinstance(target,str):
        try:target=root.nametowidget(target)
        except KeyError:return None  # valid native Tcl widget, no Python wrapper
    if not isinstance(target,tk.Misc):return None
    try:return target if target.winfo_exists() else None
    except tk.TclError:return None  # destruction race


def install_wheel(root):
    tag='AnimaWheel'
    def attach(event):
        widget=resolve(root,event.widget)
        if widget is not None and tag not in widget.bindtags():widget.bindtags((tag,)+widget.bindtags())
    def route(event):
        widget=resolve(root,event.widget)
        if widget is None:return
        if widget.winfo_class() in ('TCombobox','Listbox'):return  # native dropdown behavior
        delta=-1 if getattr(event,'num',None)==4 else 1 if getattr(event,'num',None)==5 else (-1 if getattr(event,'delta',0)>0 else 1)
        while widget is not None:
            if widget.winfo_class() in ('Text','Treeview','Canvas'):
                try:
                    if widget.yview()!=(0.0,1.0):widget.yview_scroll(delta,'units');return 'break'
                except tk.TclError:return
            widget=getattr(widget,'master',None)
    root.bind_all('<Map>',attach,add='+')
    def walk(widget):
        attach(type('Event',(),{'widget':widget})())
        for child in widget.winfo_children():walk(child)
    walk(root)
    for event in ('<Button-4>','<Button-5>','<MouseWheel>'):root.bind_class(tag,event,route)
