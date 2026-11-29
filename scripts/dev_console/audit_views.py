"""Audit workspace: bounded dispatcher, independent selections, existing A4 authority."""
import copy
import json
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from . import packaging as api
from .browser_views import BrowserViews


class AuditViews:
    def __init__(self,app):
        self.app=app;self.generation=0;self.callbacks={};self.spec=api.draft();self.selected=None;self.rows=[];self.offset=0;self.active_operations=0
        self.allowed_sources=[];self.allowed_runs=[];self.target=None;self.result=None
        parent=app.views['Аудит']
        for child in parent.winfo_children():child.destroy()
        tabs=ttk.Notebook(parent);tabs.pack(fill='both',expand=True)
        pages={}
        for title in ('Пакеты','Создание пакета','Проверка'):
            page=ttk.Frame(tabs);tabs.add(page,text=title);pages[title]=BrowserViews.scroll_page(page)
        self.tabs=tabs
        page=pages['Пакеты'];toolbar=ttk.Frame(page);toolbar.pack(fill='x')
        for text,fn in (('Обновить',self.refresh),('Открыть package plan…',self.choose_plan),('Открыть ZIP…',self.choose_zip)):
            ttk.Button(toolbar,text=text,command=fn).pack(anchor='w',pady=2)
        self.table=ttk.Treeview(page,columns=('id','state','candidate'),show='headings',height=8)
        for key,label in (('id','Package ID'),('state','Состояние записи'),('candidate','Candidate SHA')):
            self.table.heading(key,text=label);self.table.column(key,width=180)
        self.table.pack(fill='both',expand=True)
        horizontal=ttk.Scrollbar(page,orient='horizontal',command=self.table.xview);horizontal.pack(fill='x');self.table.configure(xscrollcommand=horizontal.set)
        self.table.bind('<<TreeviewSelect>>',self.select_row)
        pagination=ttk.Frame(page);pagination.pack(fill='x')
        self.previous=ttk.Button(pagination,text='Назад',command=lambda:self.turn(-1));self.previous.pack(side='left')
        self.next=ttk.Button(pagination,text='Далее',command=lambda:self.turn(1));self.next.pack(side='left')
        self.summary=tk.StringVar(value='Пакеты не загружены. ZIP не означает проверенную целостность.')
        ttk.Label(page,textvariable=self.summary,wraplength=500).pack(anchor='w',pady=8)
        for text,fn in (('Подтвердить и собрать…',self.request_build),('Проверить выбранный ZIP',self.verify_selected),('Копировать путь ZIP',lambda:self.copy_value('zip')),('Копировать checksum',lambda:self.copy_value('sha256')),('Открыть локальный каталог',self.open_folder),('Технические подробности',self.details)):
            ttk.Button(page,text=text,command=fn).pack(anchor='w',pady=2)
        from .interactions import table_menu
        table_menu(app.root,self.table,lambda item:self.rows[int(item)],lambda row:[('Открыть package plan',lambda value:self.open_plan(value['directory']),row['state'] not in ('MALFORMED','UNSUPPORTED')),('Копировать путь',lambda value:self.copy(str(value['directory'])),True)],lambda:(app.revision,self.generation))
        page=pages['Создание пакета']
        ttk.Label(page,text='1. Область → 2. Материалы → 3. Plan → 4. Подтверждённая сборка',wraplength=500,style='Title.TLabel').pack(anchor='w',pady=8)
        self.fields={}
        for key,label in (('package_id','Package ID'),('purpose','Назначение'),('scope','Scope'),('candidate','Candidate SHA (явно)'),('implementation','Implementation SHA, через запятую'),('historical','Historical SHA, через запятую'),('preparation','Preparation SHA, через запятую'),('required_roles','Обязательные роли, через запятую'),('reproduction','Инструкции воспроизведения')):
            ttk.Label(page,text=label).pack(anchor='w');var=tk.StringVar();self.fields[key]=var
            var.trace_add('write',lambda *args:self.invalidate())
            ttk.Entry(page,textvariable=var).pack(fill='x')
        actions=ttk.Frame(page);actions.pack(fill='x',pady=8)
        for text,fn in (('Добавить материал…',self.material_dialog),('Выбрать run / report…',self.choose_run_report),('Импорт spec…',self.import_spec),('Применить JSON draft',self.apply_json),('Подготовить immutable plan…',self.request_prepare)):
            ttk.Button(actions,text=text,command=fn).pack(anchor='w',pady=2)
        ttk.Label(page,text='Материалы / точные reports / bindings / dependencies — JSON draft. Без публикации.',wraplength=500).pack(anchor='w')
        self.material_summary=tk.StringVar(value='Материалы ещё не выбраны')
        ttk.Label(page,textvariable=self.material_summary,wraplength=500).pack(anchor='w',pady=6)
        self.editor=app.execution.text(page,height=18);self.editor.configure(state='normal',undo=True)
        self.editor.bind('<<Modified>>',self.editor_changed)
        page=pages['Проверка']
        for text,fn in (('Выбрать ZIP…',self.choose_zip),('Выбрать documentary directory…',self.choose_documentary),('Разрешить конкретный external file…',self.allow_source),('Разрешить конкретный run…',self.allow_run),('Очистить разрешения',self.clear_permissions),('Проверить с указанным доступом…',self.request_verify)):
            ttk.Button(page,text=text,command=fn).pack(anchor='w',pady=3)
        self.permissions=tk.StringVar(value='Внешние источники не разрешены')
        ttk.Label(page,textvariable=self.permissions,wraplength=500).pack(anchor='w',pady=8)
        self.verification=tk.StringVar(value='Проверка не выполнена')
        ttk.Label(page,textvariable=self.verification,wraplength=500).pack(anchor='w',pady=8)
        self.raw_payload=''
        ttk.Button(page,text='Технический JSON ▾',command=self.toggle_raw).pack(anchor='w',pady=5)
        self.raw=app.execution.text(page,height=16);self.raw.master.pack_forget()
        self.load_spec(self.spec)

    def invalidate(self):
        self.generation+=1;self.selected=None;self.result=None

    def editor_changed(self,event=None):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            if not getattr(self,'loading',False):self.invalidate()

    def token(self):return self.generation,self.app.revision
    def task(self,key,fn,callback,mutating=False):
        if self.active_operations or self.app.settings_busy:
            self.app.error('BUSY: package operation выполняется; retry автоматически не запускается');return
        op=self.app.dispatcher.submit('audit:'+key,self.app.revision,fn)
        if op is None:self.app.error('BUSY: dispatcher');return
        if mutating:self.active_operations+=1
        self.callbacks[op]=(callback,self.token(),mutating)
        self.app.status.set('RUNNING: Audit '+key)

    def deliver(self,result):
        callback,token,mutating=self.callbacks.pop(result.operation_id,(None,None,False))
        if mutating:self.active_operations=max(0,self.active_operations-1)
        if callback is None or token!=self.token():return
        if result.state=='FAILED':self.app.error(result.error,result.details);return
        self.app.status.set('SUCCEEDED: package operation; не independent audit')
        callback(result.value)

    def reset(self):
        self.invalidate();self.rows=[];self.target=None;self.allowed_sources=[];self.allowed_runs=[]
        self.table.delete(*self.table.get_children());self.summary.set('Settings изменились; package selection очищен');self.clear_permissions()
        self.verification.set('NOT_CHECKED: settings/selection изменились');self.app.execution.set_text(self.raw,'');self.last_verification=None

    def load_spec(self,value):
        if not isinstance(value,dict) or not isinstance(value.get('snapshots'),dict) or not all(key in value for key in ('package_id','purpose','scope','required_roles','materials','reproduction')):
            raise ValueError('Неверная структура draft spec; требуется A4 spec object')
        self.spec=copy.deepcopy(value);self.loading=True
        self.material_summary.set('\n'.join(str(m.get('id'))+' — '+str(m.get('role'))+' — '+str(m.get('mode')) for m in value.get('materials',[]))+'\nТочных A3 selections: '+str(len(value.get('report_selections',[]))))
        for key,var in self.fields.items():
            item=value['snapshots'].get(key) if key in ('candidate','implementation','historical','preparation') else value.get(key,'')
            var.set(','.join(item) if isinstance(item,list) else str(item))
        self.editor.delete('1.0','end');self.editor.insert('1.0',json.dumps(value,ensure_ascii=False,indent=2));self.editor.edit_modified(False);self.loading=False;self.invalidate()

    def collect(self):
        value=copy.deepcopy(self.spec)
        for key,var in self.fields.items():
            text=var.get().strip()
            if key in ('implementation','historical','preparation'):value['snapshots'][key]=[v.strip() for v in text.split(',') if v.strip()]
            elif key=='candidate':value['snapshots'][key]=text
            elif key=='required_roles':value[key]=[v.strip() for v in text.split(',') if v.strip()]
            else:value[key]=text
        return value

    def apply_json(self):
        try:self.load_spec(api.backend.runner.parse_json(self.editor.get('1.0','end')))
        except (ValueError,KeyError,TypeError) as exc:self.app.error('Draft JSON: '+str(exc))

    def import_spec(self):
        path=filedialog.askopenfilename(parent=self.app.root,title='Явно выбранный package spec')
        if path:self.task('import-spec',lambda:api.read(path),self.load_spec)

    def material_dialog(self):
        dialog=tk.Toplevel(self.app.root);dialog.title('Материал — явный источник');dialog.transient(self.app.root);dialog.geometry('540x650')
        page=BrowserViews.scroll_page(dialog);fields={}
        for key,label in (('id','Material ID'),('role','Роль'),('source','Локальный источник (пусто для MISSING)'),('format','Формат'),('producer','Producer/source'),('snapshots','Явные SHA bindings, через запятую'),('dependencies','Dependencies IDs, через запятую'),('limitations','Ограничения, через ;')):
            ttk.Label(page,text=label).pack(anchor='w');fields[key]=tk.StringVar();ttk.Entry(page,textvariable=fields[key]).pack(fill='x')
        mode=tk.StringVar(value='EMBEDDED');ttk.Combobox(page,textvariable=mode,values=('EMBEDDED','EXTERNAL','MISSING'),state='readonly').pack(fill='x')
        required=tk.BooleanVar(value=True);ttk.Checkbutton(page,text='Обязательный материал',variable=required).pack(anchor='w')
        def choose():
            path=filedialog.askopenfilename(parent=dialog)
            if path:fields['source'].set(path)
        ttk.Button(page,text='Выбрать файл…',command=choose).pack(anchor='w')
        def add():
            values={k:v.get() for k,v in fields.items()};selected_mode=mode.get();mandatory=required.get();draft=self.collect()
            def operation():
                item=api.backend.material(values['id'],None if selected_mode=='MISSING' else values['source'],values['role'],selected_mode,required=mandatory,format=values['format'] or 'original',producer=values['producer'] or 'owner-selected',snapshots=[v.strip() for v in values['snapshots'].split(',') if v.strip()],dependencies=[v.strip() for v in values['dependencies'].split(',') if v.strip()],limitations=[v.strip() for v in values['limitations'].split(';') if v.strip()])
                draft['materials'].append(item);return draft
            dialog.destroy();self.task('material',operation,self.load_spec)
        ttk.Button(page,text='Добавить явно выбранный материал',command=add).pack(anchor='w',pady=8)

    def choose_run_report(self):
        directory=filedialog.askdirectory(parent=self.app.root,title='Зарегистрированный run')
        if not directory:return
        from .reporting import reports
        settings=self.app.settings
        def choose(choices):
            if not choices:self.app.error('Отчёт отсутствует');return
            dialog=tk.Toplevel(self.app.root);dialog.title('Конкретный A3 report');choice=tk.StringVar()
            ttk.Combobox(dialog,textvariable=choice,values=[v['relative'] for v in choices],state='readonly',width=55).pack(fill='x')
            def add():
                if not choice.get():return
                report=str(__import__('pathlib').Path(directory)/choice.get());dialog.destroy();self.add_report(directory,report)
            ttk.Button(dialog,text='Добавить выбранный report',command=add).pack()
        self.task('report-catalog',lambda:reports(settings,directory),choose)

    def add_report(self,directory,report):
        self.app.show('Аудит');self.tabs.select(1);draft=self.collect();ident='report-'+str(len(draft.get('report_selections',[]))+1)
        self.task('add-report',lambda:api.add_report(draft,ident,report,directory),self.load_spec)

    def request_prepare(self):
        spec=self.collect();settings=self.app.settings;selection=self.token()
        if messagebox.askyesno('Подготовка immutable plan', 'A4 прочитает явно выбранные paths:\n'+json.dumps({'materials':[m.get('source') for m in spec['materials']],'reports':spec.get('report_selections',[])},ensure_ascii=False)+'\nПроверьте scope/roles/draft. Подготовить?' ,parent=self.app.root):
            if selection!=self.token():self.app.error('Stale draft/settings');return
            self.task('prepare',lambda:api.prepare(settings,spec),self.show_plan,True)

    def show_plan(self,item):
        self.selected=item;self.summary.set(self.summary_text(item));self.tabs.select(0)

    @staticmethod
    def summary_text(item):
        p=item['plan'];return f"Пакет: {p['package_id']}\nНазначение: {p['purpose']}\nCandidate: {p['snapshots']['candidate']}\nСборка: {item['state']}\nМатериалы: {item['counts']}\nZIP: {item['zip'] or 'отсутствует'}\nBytes: {item['bytes']}\nПроверка: NOT_CHECKED; локально, передача отдельно разрешается владельцем.\nStored verification (не текущая): {item.get('last_verification') or 'отсутствует'}"

    def request_build(self):
        if not self.selected:self.app.error('Выберите immutable plan');return
        settings=self.app.settings;item=self.selected;revision=self.app.revision;selection=self.token()
        def approved(token):
            if messagebox.askyesno('Подтверждение сборки',f"Package: {item['plan']['package_id']}\nScope: {item['plan']['scope']}\nPlan SHA256: {token.checksum}\nDirectory: {token.directory}\nСобрать локально без публикации?",parent=self.app.root):
                if selection!=self.token():self.app.error('Stale package selection');return
                self.task('build',lambda:api.build(settings,token,revision),self.built,True)
        self.task('confirm-build',lambda:api.confirm(settings,item,revision),approved)

    def built(self,value):
        self.result=value;self.show_plan(value['item']);self.target=value['zip'];self.summary.set(self.summary.get()+'\nSHA256: '+value['sha256'])

    def refresh(self):
        settings=self.app.settings;offset=self.offset
        def display(value):
            self.rows,more=value;self.table.delete(*self.table.get_children())
            for index,row in enumerate(self.rows):self.table.insert('','end',iid=str(index),values=(row['id'],row['state'],row.get('candidate','UNKNOWN')))
            self.previous.state(['!disabled'] if offset else ['disabled']);self.next.state(['!disabled'] if more else ['disabled'])
            self.summary.set(f'Загружено {len(self.rows)}; offset={offset}; ещё={more}. Только выбранный packages root, без recursive Evidence scan.')
        self.task('index',lambda:api.index(settings,offset),display)
    def turn(self,direction):self.offset=max(0,self.offset+direction*self.app.settings.page_limit);self.refresh()
    def select_row(self,event=None):
        selected=self.table.selection()
        if selected:self.open_plan(self.rows[int(selected[0])]['directory'])
    def choose_plan(self):
        directory=filedialog.askdirectory(parent=self.app.root,title='Registered package directory')
        if directory:self.open_plan(directory)
    def open_plan(self,directory):
        self.invalidate();settings=self.app.settings;self.task('open-plan',lambda:api.open_plan(settings,directory),self.show_plan)
    def choose_zip(self):
        target=filedialog.askopenfilename(parent=self.app.root,title='Явно выбранный ZIP',filetypes=[('ZIP','*.zip')])
        if target:self.generation+=1;self.target=target;self.verification.set('NOT_CHECKED: новый target');self.app.execution.set_text(self.raw,'');self.tabs.select(2);self.permissions.set('Target: '+target+'\nExternal доступ не добавлен автоматически')
    def choose_documentary(self):
        target=filedialog.askdirectory(parent=self.app.root,title='Documentary package directory')
        if target:self.generation+=1;self.target=target;self.verification.set('NOT_CHECKED: новый target');self.app.execution.set_text(self.raw,'');self.permissions.set('Target: '+target)
    def allow_source(self):
        path=filedialog.askopenfilename(parent=self.app.root,title='Разрешить ТОЛЬКО этот external source')
        if path:self.generation+=1;self.allowed_sources.append(path);self.permissions.set(str({'allow-source':self.allowed_sources,'allow-run':self.allowed_runs}))
    def allow_run(self):
        path=filedialog.askdirectory(parent=self.app.root,title='Разрешить ТОЛЬКО этот run')
        if path:self.generation+=1;self.allowed_runs.append(path);self.permissions.set(str({'allow-source':self.allowed_sources,'allow-run':self.allowed_runs}))
    def clear_permissions(self):self.generation+=1;self.allowed_sources=[];self.allowed_runs=[];self.permissions.set('External доступ не разрешён')
    def verify_selected(self):
        if self.selected and self.selected['zip']:self.target=self.selected['zip'];self.tabs.select(2);self.permissions.set('Target: '+self.target+'; проверьте explicit allowlists');self.request_verify()
    def request_verify(self):
        if not self.target:self.app.error('Выберите directory/ZIP');return
        settings=self.app.settings;target=self.target;sources=tuple(self.allowed_sources);runs=tuple(self.allowed_runs);selection=self.token()
        if messagebox.askyesno('Область проверки',f'Target: {target}\nallow-source: {sources}\nallow-run: {runs}\nПроверить? Автоматического разрешения других путей нет.',parent=self.app.root):
            if selection!=self.token():self.app.error('Stale target/settings/permissions');return
            self.task('verify',lambda:api.verify(settings,target,sources,runs),self.verified,True)
    def verified(self,value):
        result=value['result'];lines=['Последнее наблюдение (не непрерывная проверка)','Target: '+value['target'],'Observation UTC: '+value['utc'],'Разрешения этого наблюдения: sources='+str(len(value['allowed_sources']))+', runs='+str(len(value['allowed_runs']))]+[f"{key}: {item['status']}" for key,item in result['checks'].items()]
        lines += ['Authenticity: '+result['Authenticity']['status']+' (независимое подтверждение отсутствует)','Internal integrity: '+result['internal_integrity']['status'],'Overall: '+result['overall'],'External: '+('; '.join(item['id']+': '+item['status'] for item in result['external']) or 'нет'),'A3 sources: '+('; '.join(item['id']+': derived='+item['derived_files']+', primary='+item['primary_sources'] for item in result['report_source_checks']) or 'не заявлены'),'Findings: '+('; '.join(finding for dimension in result['checks'].values() for finding in dimension['findings']) or 'нет'),'Наличие согласованного пакета не означает PASS всех испытаний или разрешение передачи.']
        self.verification.set('\n'.join(lines));self.raw_payload=json.dumps(value,ensure_ascii=False,indent=2)
        if self.raw.master.winfo_manager():self.app.execution.set_text(self.raw,self.raw_payload)
        self.last_verification=value
    def toggle_raw(self):
        if self.raw.master.winfo_manager():self.raw.master.pack_forget()
        else:
            self.raw.master.pack(fill='both',expand=True);self.app.execution.set_text(self.raw,self.raw_payload)

    def copy(self,value):self.app.root.clipboard_clear();self.app.root.clipboard_append(value)
    def copy_value(self,key):
        if self.result and self.result.get(key):self.copy(str(self.result[key]))
        elif key=='zip' and self.selected and self.selected['zip']:self.copy(self.selected['zip'])
        elif key=='sha256' and self.selected and self.selected.get('zip_sha256'):self.copy(self.selected['zip_sha256'])
        else:self.app.error('Значение ещё не установлено; выполните build/verify')
    def open_folder(self):
        if self.selected:
            directory=self.selected['directory']
            self.task('desktop-open',lambda:api.open_directory(directory),lambda value:None)
    def details(self):
        if self.selected:self.app.error('Immutable package plan',json.dumps(self.selected,ensure_ascii=False,indent=2))
