"""Семантическое оформление стандартных Tk/ttk widgets, без runtime зависимостей."""
import tkinter as tk
from tkinter import ttk, font

PALETTES={
 'light':dict(bg='#EEF1F5',panel='#FFFFFF',text='#1E293B',accent='#2563EB',selected='#DBEAFE',muted='#475569'),
 'dark':dict(bg='#14181F',panel='#222933',text='#E2E8F0',accent='#60A5FA',selected='#334E70',muted='#A8B4C5'),
 'graphite':dict(bg='#252525',panel='#333333',text='#EEEEEE',accent='#E0B06C',selected='#55442C',muted='#C4C4C4')}


class VisualSystem:
    def __init__(self,root):
        self.root=root;self.style=ttk.Style(root);self.system=self.style.theme_use();self.mode='system';self.original={};self.painted={}
        self.title_font=font.Font(root=root,name='AnimaTitleFont',family='Sans',size=14,weight='bold')
        for name,p in PALETTES.items():
            theme='anima-'+name
            if theme not in self.style.theme_names():self.style.theme_create(theme,parent='clam')
            self.style.theme_use(theme)
            self.style.configure('.',background=p['bg'],foreground=p['text'],font='TkDefaultFont')
            for kind in ('TFrame','TLabelframe','TLabel','TCheckbutton','TNotebook','TPanedwindow'):self.style.configure(kind,background=p['bg'],foreground=p['text'])
            self.style.configure('TLabelframe.Label',foreground=p['muted'],background=p['bg'])
            for kind in ('TButton','TEntry','TCombobox','Treeview','Treeview.Heading','TNotebook.Tab','Vertical.TScrollbar','Horizontal.TScrollbar'):
                self.style.configure(kind,background=p['panel'],foreground=p['text'],fieldbackground=p['panel'],bordercolor=p['muted'],padding=6)
                self.style.map(kind,background=[('selected',p['selected']),('active',p['selected']),('disabled',p['bg'])],foreground=[('disabled',p['muted']),('selected',p['text'])],fieldbackground=[('readonly',p['panel'])])
            self.style.configure('Card.TLabelframe',background=p['panel'])
            self.style.configure('Card.TLabelframe.Label',background=p['panel'],foreground=p['muted'])
            self.style.configure('Card.TLabel',background=p['panel'],foreground=p['text'])
            self.style.configure('Metric.TLabel',background=p['panel'],foreground=p['text'],font='AnimaTitleFont')
            self.style.configure('Treeview',rowheight=30)
            self.style.configure('Primary.TButton',background=p['accent'],foreground='#14181F' if name!='light' else '#FFFFFF')
            self.style.map('Primary.TButton',background=[('disabled',p['bg']),('pressed',p['accent']),('active',p['accent'])],foreground=[('disabled',p['muted']),('pressed','#14181F' if name!='light' else '#FFFFFF'),('active','#14181F' if name!='light' else '#FFFFFF')])
            self.style.configure('NavActive.TButton',background=p['selected'],foreground=p['text'])
            self.style.configure('Title.TLabel',font='AnimaTitleFont')
        self.style.theme_use(self.system)
        self.style.configure('NavActive.TButton',font='TkHeadingFont',background='#DBEAFE',foreground='#1E293B')
        self.style.configure('Title.TLabel',font='AnimaTitleFont')
        root.bind_all('<Map>',lambda event:self.paint(event.widget,False),add='+')

    def paint(self,widget,recursive=True):
        from .widget_events import resolve
        widget=resolve(self.root,widget)
        if widget is None:return
        try:
            if not recursive and self.painted.get(str(widget))==self.mode:return
            self.painted[str(widget)]=self.mode
            if isinstance(widget,(tk.Text,tk.Listbox,tk.Canvas,tk.Menu,tk.Toplevel,tk.Tk)):
                config={'background':widget.cget('background')}
                if isinstance(widget,(tk.Text,tk.Menu,tk.Listbox)):config['foreground']=widget.cget('foreground')
                if isinstance(widget,tk.Listbox):
                    config.update({key:widget.cget(key) for key in ('selectbackground','selectforeground','disabledforeground')})
                key=str(widget)
                if key not in self.original:self.original[key]=config
                if self.mode in PALETTES:
                    p=PALETTES[self.mode];widget.configure(background=p['panel'] if isinstance(widget,(tk.Text,tk.Menu,tk.Listbox)) else p['bg'])
                    if isinstance(widget,(tk.Text,tk.Menu,tk.Listbox)):widget.configure(foreground=p['text'])
                    if isinstance(widget,tk.Text):widget.configure(insertbackground=p['text'],selectbackground=p['selected'],selectforeground=p['text'],padx=10,pady=8)
                    if isinstance(widget,tk.Listbox):widget.configure(selectbackground=p['selected'],selectforeground=p['text'],disabledforeground=p['muted'])
                    if isinstance(widget,tk.Menu):widget.configure(activebackground=p['selected'],activeforeground=p['text'],disabledforeground=p['muted'])
                else:widget.configure(**self.original[key])
            if recursive:
                for child in widget.winfo_children():self.paint(child)
        except tk.TclError:pass

    def apply(self,mode):
        if getattr(self,'applied_mode',None)==mode:return
        self.applied_mode=mode
        self.mode=mode
        self.style.theme_use('anima-'+mode if mode in PALETTES else self.system if mode=='system' else mode)
        self.paint(self.root)


def confirmation(root,value,checksum):
    from .interactions import manager
    manager(root).close();previous=root.grab_current();dialog=tk.Toplevel(root);dialog.title('Подтверждение запуска');dialog.transient(root)
    dialog.geometry('560x520');dialog.minsize(400,380);accepted=[False]
    plan=value['plan'];body=ttk.Frame(dialog,padding=16);body.pack(fill='both',expand=True)
    ttk.Label(body,text='Подтверждение запуска',style='Title.TLabel').pack(anchor='w',pady=8)
    for text in (f"Испытание: {plan['stage']}",f"Snapshot: {plan['snapshot']['sha']}",f"Шагов: {len(plan['steps'])} · Timeout: {plan['timeout']} s",f"План: {value['state']['status']}", 'Доверенный локальный код, не sandbox. Дорогой scope требует отдельного согласования.'):
        ttk.Label(body,text=text,wraplength=490).pack(anchor='w',pady=4,fill='x')
    details=tk.Text(body,height=7,wrap='word');details.insert('1.0',__import__('json').dumps(value,ensure_ascii=False,indent=2));details.configure(state='disabled')
    ttk.Button(body,text='Технические подробности / полный argv ▾',command=lambda:details.pack(fill='both',expand=True) if not details.winfo_manager() else details.pack_forget()).pack(anchor='w',pady=5)
    def copy():dialog.clipboard_clear();dialog.clipboard_append(checksum)
    ttk.Button(body,text='Копировать полный checksum',command=copy).pack(anchor='w')
    buttons=ttk.Frame(body);buttons.pack(side='bottom',fill='x',pady=10)
    ttk.Button(buttons,text='Отмена',command=dialog.destroy).pack(side='right',padx=4)
    def approve():accepted[0]=True;dialog.destroy()
    ttk.Button(buttons,text='Запустить',style='Primary.TButton',command=approve).pack(side='right',padx=4)
    dialog.bind('<Escape>',lambda event:dialog.destroy());dialog.protocol('WM_DELETE_WINDOW',dialog.destroy)
    dialog.update_idletasks();dialog.grab_set();dialog.focus_set();root.wait_window(dialog)
    if previous is not None and previous.winfo_exists() and previous.winfo_viewable():previous.grab_set()
    return accepted[0]


def report_fields(obj,verification):
    result={'Испытание':obj.get('stage','UNKNOWN'),'Snapshot':(obj.get('execution_snapshot') or {}).get('sha','UNKNOWN'),
            'Исполнение':obj.get('execution',{}).get('status','UNKNOWN'),'Validation':obj.get('validation',{}).get('status','UNKNOWN'),
            'Проверка источников':verification,'Подлинность':'Не устанавливается source check'}
    duration=obj.get('execution',{}).get('duration');result['Продолжительность']=f'{duration:.2f} s' if isinstance(duration,(int,float)) else 'UNKNOWN'
    for key in ('passed','failed','errors','skipped'):
        counts=[step.get('normalized',{}).get('counts') for step in obj.get('steps',[])]
        result[key]=str(sum(c[key] for c in counts)) if counts and all(isinstance(c,dict) and type(c.get(key)) is int for c in counts) else 'UNKNOWN'
    result['Критерии']=', '.join(str(step.get('normalized',{}).get('status','UNKNOWN')) for step in obj.get('steps',[])) or 'UNKNOWN'
    for key,label in (('adoption_decision','Решение владельца'),('independent_audit_verdict','Независимый аудит')):
        value=obj.get(key) or {};result[label]=str(value.get('value') or 'Не зарегистрировано')
    return result


def confirm_action(root,title,summary,details):
    from .interactions import manager
    manager(root).close();previous=root.grab_current();dialog=tk.Toplevel(root);dialog.title(title);dialog.transient(root);dialog.geometry('540x430');accepted=[False]
    body=ttk.Frame(dialog,padding=14);body.pack(fill='both',expand=True)
    ttk.Label(body,text=title,style='Title.TLabel').pack(anchor='w')
    ttk.Label(body,text=summary,wraplength=480).pack(anchor='w',fill='x',pady=12)
    text=tk.Text(body,height=8,wrap='word');text.insert('1.0',details);text.configure(state='disabled')
    ttk.Button(body,text='Область доступа / технические сведения ▾',command=lambda:text.pack(fill='both',expand=True) if not text.winfo_manager() else text.pack_forget()).pack(anchor='w')
    bar=ttk.Frame(body);bar.pack(side='bottom',fill='x',pady=8)
    ttk.Button(bar,text='Отмена',command=dialog.destroy).pack(side='right')
    def approve():accepted[0]=True;dialog.destroy()
    ttk.Button(bar,text='Подтвердить',style='Primary.TButton',command=approve).pack(side='right',padx=8)
    dialog.bind('<Escape>',lambda event:dialog.destroy());dialog.grab_set();dialog.focus_set();root.wait_window(dialog)
    if previous is not None and previous.winfo_exists() and previous.winfo_viewable():previous.grab_set()
    return accepted[0]
