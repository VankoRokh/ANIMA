"""Audit workspace: bounded dispatcher, independent selections, existing A4 authority."""
import copy
import json
import tkinter as tk
from tkinter import ttk,filedialog
from . import packaging as api
from .browser_views import BrowserViews


class AuditViews:
    def __init__(self,app):
        self.app=app;self.generation=0;self.callbacks={};self.spec=api.draft();self.selected=None;self.rows=[];self.offset=0;self.active_operations=0
        self.allowed_sources=[];self.allowed_runs=[];self.target=None;self.result=None
        parent=app.manual_views['Аудит']
        for child in parent.winfo_children():child.destroy()
        self.adaptive_groups=[]
        self.notice=tk.StringVar();ttk.Label(parent,textvariable=self.notice,wraplength=600,style='Title.TLabel').pack(anchor='w',pady=4)
        tabs=ttk.Notebook(parent);tabs.pack(fill='both',expand=True)
        pages={}
        for title in ('Пакеты','Создание пакета','Проверка'):
            page=ttk.Frame(tabs);tabs.add(page,text=title);pages[title]=page if title=='Создание пакета' else BrowserViews.scroll_page(page)
        self.tabs=tabs
        page=pages['Пакеты'];toolbar=ttk.Frame(page);toolbar.pack(fill='x')
        for text,fn in (('Обновить',self.refresh),('Открыть package plan…',self.choose_plan),('Открыть ZIP…',self.choose_zip),('Собрать выбранный…',self.request_build),('Проверить выбранный ZIP',self.verify_selected)):
            ttk.Button(toolbar,text=text,command=fn).grid(row=0,column=len(toolbar.winfo_children()),sticky='w',padx=2)
        table_host=ttk.Frame(page);table_host.pack(fill='both',expand=True);table_host.columnconfigure(0,weight=1);table_host.rowconfigure(0,weight=1)
        self.table=ttk.Treeview(table_host,columns=('id','state','candidate'),show='headings',height=8)
        for key,label in (('id','Package ID'),('state','Состояние записи'),('candidate','Candidate SHA')):
            self.table.heading(key,text=label);self.table.column(key,width=180)
        self.table.grid(row=0,column=0,sticky='nsew')
        vertical=ttk.Scrollbar(table_host,orient='vertical',command=self.table.yview);vertical.grid(row=0,column=1,sticky='ns');self.table.configure(yscrollcommand=vertical.set)
        horizontal=ttk.Scrollbar(table_host,orient='horizontal',command=self.table.xview);horizontal.grid(row=1,column=0,sticky='ew');self.table.configure(xscrollcommand=horizontal.set)
        self.table.bind('<<TreeviewSelect>>',self.select_row)
        self.index_root=None
        self.table.bind('<Double-1>',self.enter_root)
        ttk.Button(toolbar,text='Корень пакетов',command=self.root_index).grid(row=1,column=0,sticky='w')
        self.adaptive_groups.append(list(toolbar.winfo_children()))
        pagination=ttk.Frame(page);pagination.pack(fill='x')
        self.previous=ttk.Button(pagination,text='Назад',command=lambda:self.turn(-1));self.previous.pack(side='left')
        self.next=ttk.Button(pagination,text='Далее',command=lambda:self.turn(1));self.next.pack(side='left')
        self.summary=tk.StringVar(value='Пакеты не загружены. ZIP не означает проверенную целостность.')
        ttk.Label(page,textvariable=self.summary,wraplength=500).pack(anchor='w',pady=8)
        package_actions=ttk.Frame(page);package_actions.pack(fill='x')
        for text,fn in (('Копировать путь ZIP',lambda:self.copy_value('zip')),('Копировать checksum',lambda:self.copy_value('sha256')),('Открыть локальный каталог',self.open_folder),('Технические подробности',self.details)):
            ttk.Button(package_actions,text=text,command=fn).grid(row=0,column=len(package_actions.winfo_children()),sticky='w')
        self.adaptive_groups.append(list(package_actions.winfo_children()))
        from .interactions import table_menu
        table_menu(app.root,self.table,lambda item:self.rows[int(item)],lambda row:[('Открыть вложенный индекс' if row['state']=='PACKAGE_ROOT' else 'Открыть package plan',lambda value:self.open_index(value['directory']) if value['state']=='PACKAGE_ROOT' else self.open_plan(value['directory']),row['state'] in ('PACKAGE_ROOT','PREPARED','PARTIAL','COMPLETE_RECORDED_UNVERIFIED')),('Копировать путь',lambda value:self.copy(str(value['directory'])),True)],lambda:(app.revision,self.generation),on_select=self.select_row)
        host=pages['Создание пакета']
        wizard=ttk.Frame(host);wizard.pack(fill='both',expand=True)
        self.wizard_title=tk.StringVar();ttk.Label(wizard,textvariable=self.wizard_title,style='Title.TLabel').pack(anchor='w',pady=6)
        controls=ttk.Frame(wizard);controls.pack(fill='x')
        self.wizard_controls=controls
        tools=ttk.Frame(wizard);tools.pack(fill='x')
        ttk.Button(tools,text='Импорт spec…',command=self.import_spec).pack(side='left',padx=2)
        ttk.Button(tools,text='Открыть immutable plan…',command=self.choose_plan).pack(side='left',padx=2)
        self.back_button=ttk.Button(controls,text='Назад',command=lambda:self.go_step(-1));self.back_button.pack(side='left')
        self.next_button=ttk.Button(controls,text='Далее',command=lambda:self.go_step(1));self.next_button.pack(side='left')
        self.prepare_button=ttk.Button(controls,text='Подготовить план',style='Primary.TButton',command=self.request_prepare);self.prepare_button.pack(side='left')
        self.build_button=ttk.Button(controls,text='Собрать пакет',style='Primary.TButton',command=self.request_build);self.build_button.pack(side='left')
        stack=ttk.Frame(wizard);stack.pack(fill='both',expand=True);stack.rowconfigure(0,weight=1);stack.columnconfigure(0,weight=1)
        self.steps=[];self.step_hosts=[];self.wizard_step=0;self.pending_json=False
        for index in range(4):
            frame=ttk.Frame(stack);frame.grid(row=0,column=0,sticky='nsew');self.step_hosts.append(frame);self.steps.append(BrowserViews.scroll_page(frame))
        self.fields={}
        for key,label in (('package_id','Package ID *'),('purpose','Назначение *'),('scope','Область аудита *'),('candidate','Candidate SHA *'),('reproduction','Инструкции воспроизведения *'),('implementation','Implementation bindings'),('historical','Historical bindings'),('preparation','Preparation bindings'),('required_roles','Дополнительные/отсутствующие обязательные роли')):
            container=self.steps[0] if key not in ('implementation','historical','preparation','required_roles') else self.steps[1] if key=='required_roles' else self.steps[0]
            if key=='implementation':
                advanced=ttk.LabelFrame(self.steps[0],text='Дополнительные bindings',padding=5)
                ttk.Button(self.steps[0],text='Дополнительные snapshots ▾',command=lambda:advanced.pack(fill='x') if not advanced.winfo_manager() else advanced.pack_forget()).pack(anchor='w')
            if key in ('implementation','historical','preparation'):container=advanced
            if key=='required_roles':
                extra_roles=ttk.LabelFrame(self.steps[1],text='Расширенный ввод всех обязательных ролей (IDs)',padding=5)
                ttk.Button(self.steps[1],text='Расширенный ввод ролей ▾',command=lambda:extra_roles.pack(fill='x') if not extra_roles.winfo_manager() else extra_roles.pack_forget()).pack(anchor='w')
                container=extra_roles
            ttk.Label(container,text=label).pack(anchor='w');var=tk.StringVar();self.fields[key]=var
            var.trace_add('write',lambda *args,name=key:self.form_changed(name));ttk.Entry(container,textvariable=var).pack(fill='x')
        self.role_frame=ttk.LabelFrame(self.steps[1],text='Выберите обязательные роли (ничего не выбрано автоматически)',padding=6);self.role_frame.pack(fill='x');self.role_vars={}
        for text,fn in (('Добавить материал…',self.material_dialog),('Выбрать run / report…',self.choose_run_report),('Импорт spec…',self.import_spec)):
            ttk.Button(self.steps[1],text=text,command=fn).pack(anchor='w',pady=2)
        self.material_summary=tk.StringVar();ttk.Label(self.steps[1],textvariable=self.material_summary,wraplength=550).pack(anchor='w',pady=8)
        self.preview=tk.StringVar();ttk.Label(self.steps[2],textvariable=self.preview,wraplength=550).pack(anchor='w',pady=8)
        tech=ttk.Frame(self.steps[2])
        ttk.Button(self.steps[2],text='Расширенный режим: JSON черновика ▾',command=lambda:tech.pack(fill='both',expand=True) if not tech.winfo_manager() else tech.pack_forget()).pack(anchor='w')
        self.editor=app.execution.text(tech,height=12);self.editor.configure(state='normal',undo=True);self.editor.bind('<<Modified>>',self.editor_changed)
        ttk.Button(tech,text='Применить изменения JSON',command=self.apply_json).pack(anchor='w')
        ttk.Button(tech,text='Отменить изменения JSON',command=self.sync_editor).pack(anchor='w')
        self.build_summary=tk.StringVar(value='Immutable plan ещё не подготовлен')
        ttk.Label(self.steps[3],textvariable=self.build_summary,wraplength=550).pack(anchor='w')
        ttk.Button(self.steps[3],text='Полный immutable plan — только чтение',command=self.details).pack(anchor='w',pady=8)
        self.set_step(0)
        page=pages['Проверка'];verify_actions=ttk.Frame(page);verify_actions.pack(fill='x')
        for text,fn in (('Выбрать ZIP…',self.choose_zip),('Выбрать documentary directory…',self.choose_documentary),('Разрешить конкретный external file…',self.allow_source),('Разрешить конкретный run…',self.allow_run),('Очистить разрешения',self.clear_permissions),('Проверить с указанным доступом…',self.request_verify)):
            ttk.Button(verify_actions,text=text,command=fn).grid(row=0,column=len(verify_actions.winfo_children()),sticky='w')
        self.adaptive_groups.append(list(verify_actions.winfo_children()))
        self.dependencies={};self.dependency_rows=[]
        self.dependency_list=tk.Listbox(page,height=5,exportselection=False);self.dependency_list.pack(fill='x')
        ttk.Button(page,text='Прочитать declarations выбранного пакета',command=self.load_dependencies).pack(anchor='w')
        ttk.Button(page,text='Разрешить выбранную зависимость…',command=self.allow_dependency).pack(anchor='w')
        self.permissions=tk.StringVar(value='Внешние источники не разрешены')
        ttk.Label(page,textvariable=self.permissions,wraplength=500).pack(anchor='w',pady=8)
        self.dimensions_frame=ttk.Frame(page);self.dimensions_frame.pack(fill='x');self.dimension_vars={}
        for index,title in enumerate(('Integrity','Completeness','Provenance','Authenticity')):
            group=ttk.LabelFrame(self.dimensions_frame,text=title,padding=6,style='Card.TLabelframe');group.grid(row=index//2,column=index%2,sticky='nsew',padx=3,pady=3);self.dimensions_frame.columnconfigure(index%2,weight=1)
            var=tk.StringVar(value='NOT_CHECKED');self.dimension_vars[title]=var;ttk.Label(group,textvariable=var,style='Card.TLabel').pack(anchor='w')
        self.verification=tk.StringVar(value='Проверка не выполнена')
        ttk.Label(page,textvariable=self.verification,wraplength=500).pack(anchor='w',pady=8)
        self.raw_payload=''
        ttk.Button(page,text='Технический JSON ▾',command=self.toggle_raw).pack(anchor='w',pady=5)
        self.raw=app.execution.text(page,height=16);self.raw.master.pack_forget()
        self.load_spec(self.spec)

    def fail(self,message,details=None):
        message=str(message or 'Неизвестная ошибка')
        self.notice.set('Ошибка: '+message.splitlines()[0][:240]+(' — полный список в diagnostics' if len(message.splitlines())>1 else ''));self.app.error('Ошибка: '+message.splitlines()[0][:240],details or message)

    def form_changed(self,key):
        if getattr(self,'loading',False):return
        if self.pending_json:
            self.fail('Сначала примените или отмените неприменённые JSON изменения')
            self.loading=True;value=self.field_value(key);self.fields[key].set(value);self.loading=False;return
        text=self.fields[key].get().strip()
        if key in ('implementation','historical','preparation'):self.spec['snapshots'][key]=[v.strip() for v in text.split(',') if v.strip()]
        elif key=='candidate':self.spec['snapshots'][key]=text
        elif key=='required_roles':self.spec[key]=[v.strip() for v in text.split(',') if v.strip()]
        else:self.spec[key]=text
        self.invalidate();self.sync_editor()

    def field_value(self,key):
        value=self.spec['snapshots'].get(key) if key in ('candidate','implementation','historical','preparation') else self.spec.get(key,'')
        return ','.join(value) if isinstance(value,list) else str(value)

    def sync_editor(self):
        self.loading=True;self.pending_json=False
        self.editor.delete('1.0','end');self.editor.insert('1.0',json.dumps(self.spec,ensure_ascii=False,indent=2));self.editor.edit_modified(False);self.loading=False
        self.refresh_roles()
        self.update_preview()

    def update_preview(self):
        self.preview.set('Пакет: '+self.spec['package_id']+'\nНазначение: '+self.spec['purpose']+'\nScope: '+self.spec['scope']+'\nCandidate: '+self.spec['snapshots']['candidate']+'\nОбязательные роли: '+', '.join(self.spec['required_roles'])+'\nМатериалов: '+str(len(self.spec['materials']))+'; точных отчётов: '+str(len(self.spec.get('report_selections',[]))))

    def refresh_roles(self):
        for child in self.role_frame.winfo_children():child.destroy()
        self.role_vars={}
        descriptions={'validation-receipt':'Квитанция проверки','technical-report':'Технический отчёт','report-completion':'Завершение отчёта','execution-plan':'Исходный план испытания','readme':'Описание пакета','checksums':'Контрольные суммы','reproduction-instructions':'Инструкции воспроизведения','package-plan':'План пакета','snapshot-bindings':'Привязки snapshots','evidence-manifest':'Реестр Evidence','evidence-index':'Оглавление материалов','missing-materials':'Перечень отсутствующих материалов'}
        for role in sorted(set(api.role_options(self.spec))|set(self.spec['required_roles'])):
            var=tk.BooleanVar(value=role in self.spec['required_roles']);self.role_vars[role]=var
            def select():self.fields['required_roles'].set(','.join(key for key,value in self.role_vars.items() if value.get()))
            ttk.Checkbutton(self.role_frame,text=descriptions.get(role,'Материал / документ')+' ('+role+')',variable=var,command=select).pack(anchor='w')

    def set_step(self,index):
        self.wizard_step=index;self.step_hosts[index].tkraise();self.wizard_title.set(str(index+1)+'/4 — '+('Область аудита','Материалы и роли','Предварительная проверка / plan','Подтверждение и сборка')[index])
        self.back_button.state(['disabled'] if index==0 else ['!disabled']);self.next_button.state(['disabled'] if index==3 else ['!disabled'])
        self.prepare_button.state(['!disabled'] if index==2 else ['disabled']);self.build_button.state(['!disabled'] if index==3 and self.selected else ['disabled'])

    @staticmethod
    def field_errors(errors):
        names={'package_id':'Package ID','purpose':'Назначение','scope':'Область аудита','candidate':'Candidate snapshot','reproduction':'Инструкции воспроизведения','required_roles':'Обязательные роли','materials':'Материалы'}
        return '\n'.join(names.get(e.split(':')[0],e.split(':')[0])+' ('+e.split(':')[0]+'):'+e.split(':',1)[1] if ':' in e else e for e in errors)

    def go_step(self,direction):
        if self.pending_json:self.fail('JSON изменения не применены');return
        errors=api.simple_errors(self.spec)
        if direction>0 and self.wizard_step==2 and self.selected is None:self.fail('Сначала выполните «Подготовить план»');return
        if direction>0:
            relevant=[e for e in errors if self.wizard_step>0 or not e.startswith(('required_roles','materials'))]
            if relevant:self.fail(self.field_errors(relevant));return
        self.notice.set('');self.set_step(max(0,min(3,self.wizard_step+direction)))

    def ask(self,title,summary,details):
        from .visual import confirm_action
        return confirm_action(self.app.root,title,summary,details)

    def invalidate(self):
        self.generation+=1;self.selected=None;self.result=None;self.row_selection=None
        if hasattr(self,'summary'):self.summary.set('Immutable plan не выбран; selection очищен')
        if hasattr(self,'build_summary'):self.build_summary.set('Immutable plan не выбран')
        if hasattr(self,'build_button'):self.build_button.state(['disabled'])

    def editor_changed(self,event=None):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            if not getattr(self,'loading',False):self.pending_json=True;self.invalidate();self.notice.set('JSON: неприменённые изменения; примените или отмените их')

    def token(self):return self.generation,self.app.revision
    def task(self,key,fn,callback,mutating=False):
        if self.active_operations or self.app.settings_busy:
            self.fail('BUSY: package operation выполняется; retry автоматически не запускается');return
        op=self.app.dispatcher.submit('audit:'+key,self.app.revision,fn)
        if op is None:self.fail('BUSY: dispatcher');return
        if mutating:self.active_operations+=1
        self.callbacks[op]=(callback,self.token(),mutating)
        self.app.status.set('RUNNING: Audit '+key)

    def deliver(self,result):
        callback,token,mutating=self.callbacks.pop(result.operation_id,(None,None,False))
        if mutating:self.active_operations=max(0,self.active_operations-1)
        if callback is None or token!=self.token():return
        if result.state=='FAILED':
            if getattr(result,'key',None)=='audit:open-plan':self.row_selection=None
            self.fail(result.error,result.details);return
        self.app.status.set('SUCCEEDED: package operation; не independent audit')
        callback(result.value)

    def reset(self):
        self.invalidate();self.rows=[];self.target=None;self.allowed_sources=[];self.allowed_runs=[]
        self.table.delete(*self.table.get_children());self.summary.set('Settings изменились; package selection очищен');self.clear_permissions()
        self.raw_payload='';self.dependencies={};self.dependency_rows=[];self.dependency_list.delete(0,'end')
        for var in self.dimension_vars.values():var.set('NOT_CHECKED')
        self.verification.set('NOT_CHECKED: settings/selection изменились');self.app.execution.set_text(self.raw,'');self.last_verification=None

    def load_spec(self,value):
        try:value=api.validate_draft(value)
        except ValueError as exc:self.fail('Draft: '+str(exc));return
        self.spec=copy.deepcopy(value);self.loading=True;self.pending_json=False
        self.material_summary.set('\n'.join(str(m.get('id'))+' — '+str(m.get('role'))+' — '+str(m.get('mode')) for m in value.get('materials',[]))+'\nТочных A3 selections: '+str(len(value.get('report_selections',[]))))
        for key,var in self.fields.items():
            item=value['snapshots'].get(key) if key in ('candidate','implementation','historical','preparation') else value.get(key,'')
            var.set(','.join(item) if isinstance(item,list) else str(item))
        self.editor.delete('1.0','end');self.editor.insert('1.0',json.dumps(value,ensure_ascii=False,indent=2));self.editor.edit_modified(False);self.loading=False;self.invalidate();self.refresh_roles();self.update_preview()

    def collect(self):
        if self.pending_json:raise ValueError('JSON изменения не применены')
        return copy.deepcopy(self.spec)

    def apply_json(self):
        try:self.load_spec(api.backend.runner.parse_json(self.editor.get('1.0','end')))
        except (ValueError,KeyError,TypeError) as exc:self.fail('Draft JSON: '+str(exc))

    def import_spec(self):
        if self.pending_json:self.fail('Примените или отмените JSON изменения');return
        path=filedialog.askopenfilename(parent=self.app.root,title='Явно выбранный package spec')
        if path:self.task('import-spec',lambda:api.read(path),self.load_spec)

    def material_dialog(self):
        if self.pending_json:self.fail('Примените или отмените JSON изменения');return
        dialog=tk.Toplevel(self.app.root);dialog.title('Материал — явный источник');dialog.transient(self.app.root);dialog.geometry('540x650')
        page=BrowserViews.scroll_page(dialog);fields={}
        for key,label in (('id','Material ID *'),('role','Роль *'),('source','Локальный источник (пусто для MISSING)'),('format','Формат'),('producer','Producer/source'),('snapshots','Явные SHA bindings, через запятую'),('dependencies','Dependencies IDs, через запятую'),('limitations','Ограничения, через ;')):
            ttk.Label(page,text=label).pack(anchor='w');fields[key]=tk.StringVar();ttk.Entry(page,textvariable=fields[key]).pack(fill='x')
        mode=tk.StringVar(value='EMBEDDED');ttk.Combobox(page,textvariable=mode,values=('EMBEDDED','EXTERNAL','MISSING'),state='readonly').pack(fill='x')
        required=tk.BooleanVar(value=True);ttk.Checkbutton(page,text='Обязательный материал',variable=required).pack(anchor='w')
        def choose():
            path=filedialog.askopenfilename(parent=dialog)
            if path:fields['source'].set(path)
        ttk.Button(page,text='Выбрать файл…',command=choose).pack(anchor='w')
        def add():
            if self.pending_json:self.fail('Примените или отмените JSON изменения');return
            values={k:v.get() for k,v in fields.items()};selected_mode=mode.get();mandatory=required.get();draft=self.collect()
            if not values['id'].strip() or not values['role'].strip():self.fail('Материал: обязательны Material ID и Роль');return
            if selected_mode!='MISSING' and not values['source'].strip():self.fail('Материал: выберите локальный источник либо режим MISSING');return
            def operation():
                item=api.backend.material(values['id'],None if selected_mode=='MISSING' else values['source'],values['role'],selected_mode,required=mandatory,format=values['format'] or 'original',producer=values['producer'] or 'owner-selected',snapshots=[v.strip() for v in values['snapshots'].split(',') if v.strip()],dependencies=[v.strip() for v in values['dependencies'].split(',') if v.strip()],limitations=[v.strip() for v in values['limitations'].split(';') if v.strip()])
                draft['materials'].append(item);return draft
            dialog.destroy();self.task('material',operation,self.load_spec)
        ttk.Button(page,text='Добавить явно выбранный материал',command=add).pack(anchor='w',pady=8)

    def choose_run_report(self):
        if self.pending_json:self.fail('Примените или отмените JSON изменения');return
        directory=filedialog.askdirectory(parent=self.app.root,title='Зарегистрированный run')
        if not directory:return
        from .reporting import reports
        settings=self.app.settings
        def choose(choices):
            if not choices:self.fail('Отчёт отсутствует');return
            dialog=tk.Toplevel(self.app.root);dialog.title('Конкретный A3 report');choice=tk.StringVar()
            ttk.Combobox(dialog,textvariable=choice,values=[v['relative'] for v in choices],state='readonly',width=55).pack(fill='x')
            def add():
                if not choice.get():return
                report=str(__import__('pathlib').Path(directory)/choice.get());dialog.destroy();self.add_report(directory,report)
            ttk.Button(dialog,text='Добавить выбранный report',command=add).pack()
        self.task('report-catalog',lambda:reports(settings,directory),choose)

    def add_report(self,directory,report):
        if self.pending_json:self.fail('Примените или отмените JSON изменения');return
        self.app.show_manual('Аудит');self.tabs.select(1);draft=self.collect();ident='report-'+str(len(draft.get('report_selections',[]))+1)
        self.task('add-report',lambda:api.add_report(draft,ident,report,directory),self.load_spec)

    def request_prepare(self):
        if self.pending_json:self.fail('JSON изменения не применены');return
        spec=self.collect();errors=api.simple_errors(spec)
        if errors:self.fail(self.field_errors(errors));return
        settings=self.app.settings;selection=self.token()
        if self.ask('Подготовка плана', 'Пакет: '+spec['package_id']+'\nНазначение: '+spec['purpose'][:160]+'\nCandidate: '+spec['snapshots']['candidate']+'\nМатериалов: '+str(len(spec['materials']))+'; A3 reports: '+str(len(spec.get('report_selections',[]))), 'Фактическая область чтения / записи:\n'+json.dumps({'package_id':spec['package_id'],'scope':spec['scope'],'required_roles':spec['required_roles'],'output_root':settings.packages_root,'materials':[m.get('source') for m in spec['materials']],'reports':spec.get('report_selections',[])},ensure_ascii=False,indent=2)):
            if selection!=self.token():self.fail('Stale draft/settings');return
            self.task('prepare',lambda:api.prepare(settings,spec),self.show_plan,True)

    def show_plan(self,item):
        self.selected=item;self.row_selection=item['directory'];self.summary.set(self.summary_text(item));self.build_summary.set(self.summary_text(item));self.pin(item)
        if self.tabs.index(self.tabs.select())==1:self.set_step(3)

    @staticmethod
    def summary_text(item):
        p=item['plan'];counts='; '.join(key+'='+str(value) for key,value in item['counts'].items());previous=item.get('last_verification');stored=('UTC '+str(previous.get('utc'))+'; '+str(previous.get('overall'))) if previous else 'отсутствует'
        return f"Пакет: {p['package_id']}\nНазначение: {p['purpose']}\nCandidate: {p['snapshots']['candidate']}\nСборка: {item['state']}\nМатериалы: {counts}\nZIP: {'сохранён (целостность не проверена)' if item['zip'] else 'отсутствует'}\nBytes: {item['bytes']}\nПроверка: NOT_CHECKED; локально, передача отдельно разрешается владельцем.\nStored verification (не текущая): {stored}"

    def request_build(self):
        if not self.selected:self.fail('Выберите immutable plan');return
        settings=self.app.settings;item=self.selected;revision=self.app.revision;selection=self.token()
        def approved(token):
            if self.ask('Сборка пакета','Пакет '+item['plan']['package_id']+'; scope: '+item['plan']['scope'],f"Package: {item['plan']['package_id']}\nScope: {item['plan']['scope']}\nPlan SHA256: {token.checksum}\nDirectory: {token.directory}\nImmutable plan (фактические sources/bindings):\n{json.dumps(item['plan'],ensure_ascii=False,indent=2)}\nСобрать локально без публикации?"):
                if selection!=self.token():self.fail('Stale package selection');return
                self.task('build',lambda:api.build(settings,token,revision),self.built,True)
        self.task('confirm-build',lambda:api.confirm(settings,item,revision),approved)

    def built(self,value):
        self.result=value;self.show_plan(value['item']);self.summary.set(self.summary.get()+'\nSHA256: '+value['sha256'])

    def pin(self,item):
        row=dict(id=item['plan']['package_id'],directory=item['directory'],state=item['state'],candidate=item['plan']['snapshots']['candidate'])
        self.rows=[r for r in self.rows if r['directory']!=item['directory']]+[row]
        self.render_rows()

    def render_rows(self):
        self.table.delete(*self.table.get_children())
        for index,row in enumerate(self.rows):
            self.table.insert('','end',iid=str(index),values=(row['id'],row['state'],row.get('candidate','UNKNOWN')))
            if self.selected and row['directory']==self.selected['directory']:
                self.table.selection_set(str(index));self.table.focus(str(index));self.table.see(str(index))

    def enter_root(self,event=None):
        item=self.table.identify_row(event.y) if event is not None else None
        if event is not None and not item:return
        selection=(item,) if item else self.table.selection()
        if selection:
            row=self.rows[int(selection[0])]
            if row['state']=='PACKAGE_ROOT':self.open_index(row['directory'])
    def open_index(self,directory):self.generation+=1;self.selected=None;self.index_root=directory;self.offset=0;self.refresh()
    def root_index(self):self.generation+=1;self.selected=None;self.index_root=None;self.offset=0;self.refresh()

    def refresh(self):
        settings=self.app.settings;offset=self.offset;root=self.index_root;directory=self.selected['directory'] if self.selected else None
        def observe():
            rows,more=api.index(settings,offset,root)
            selected=None;error=None
            if directory:
                try:selected=api.open_plan(settings,directory)
                except (ValueError,OSError,KeyError,TypeError) as exc:error=str(exc)
            return rows,more,selected,error
        def display(value):
            if offset!=self.offset or root!=self.index_root:return
            self.rows,more,selected,error=value
            self.previous.state(['!disabled'] if offset else ['disabled']);self.next.state(['!disabled'] if more else ['disabled'])
            self.selected=selected;self.row_selection=selected['directory'] if selected else None;self.result=None;self.render_rows()
            if selected:
                self.pin(selected);self.summary.set(self.summary_text(selected)+'\nВыбранный пакет закреплён независимо от страницы');self.build_summary.set(self.summary_text(selected))
            else:
                self.summary.set(f'Загружено {len(self.rows)}; offset={offset}; ещё={more}')
                if error:self.fail('Выбранный пакет больше не читается: '+error)
        self.task('index',observe,display)
    def turn(self,direction):self.generation+=1;self.offset=max(0,self.offset+direction*self.app.settings.page_limit);self.refresh()
    def select_row(self,event=None):
        selected=self.table.selection()
        if not selected:
            if self.selected is not None or getattr(self,'row_selection',None) is not None:self.invalidate()
            return
        row=self.rows[int(selected[0])]
        if getattr(self,'row_selection',None)==row['directory']:return
        if row['state'] not in ('PACKAGE_ROOT','UNREGISTERED','AGGREGATE','UNSUPPORTED','MALFORMED'):self.open_plan(row['directory'])
        else:
            self.invalidate();self.row_selection=row['directory'];self.summary.set(row.get('diagnostic','Нужен отдельный packages root для вложенных пакетов'))
    def choose_plan(self):
        directory=filedialog.askdirectory(parent=self.app.root,title='Registered package directory')
        if directory:self.open_plan(directory)
    def open_plan(self,directory):
        self.invalidate();self.row_selection=str(directory);self.summary.set('Выбранный каталог: '+str(directory)+'\nImmutable plan ещё не прочитан');settings=self.app.settings;self.task('open-plan',lambda:api.open_plan(settings,directory),self.show_plan)
    def set_target(self,target):
        self.notice.set('')
        self.generation+=1;self.target=str(target);self.allowed_sources=[];self.allowed_runs=[];self.dependencies={};self.dependency_rows=[];self.dependency_list.delete(0,'end')
        self.raw_payload='';self.app.execution.set_text(self.raw,'');self.last_verification=None
        for var in self.dimension_vars.values():var.set('NOT_CHECKED')
        self.verification.set('Новая цель; проверка не выполнена');self.permissions.set('Target: '+self.target+'\nРазрешения очищены');self.tabs.select(2);self.load_dependencies()

    def load_dependencies(self):
        if not self.target:return
        target=self.target
        def display(value):
            self.dependencies=value;self.dependency_rows=[];self.dependency_list.delete(0,'end')
            for row in value['embedded']:self.dependency_list.insert('end','Встроено: '+row['id']+' — '+row['role']);self.dependency_rows.append(None)
            for kind,key in (('Файл','external'),('Run','runs')):
                for path in value[key]:self.dependency_list.insert('end',kind+': '+path);self.dependency_rows.append((key,path))
            for ident in value['missing']:self.dependency_list.insert('end','Отсутствует: '+ident);self.dependency_rows.append(None)
        self.task('declarations',lambda:api.declarations(target),display)

    def choose_zip(self):
        target=filedialog.askopenfilename(parent=self.app.root,title='Выберите ZIP пакета',filetypes=[('ZIP','*.zip')])
        if target:self.set_target(target)
    def choose_documentary(self):
        target=filedialog.askdirectory(parent=self.app.root,title='Documentary directory')
        if target:self.set_target(target)
    def grant(self,kind,path):
        if not self.target:self.fail('Сначала выберите цель проверки');return
        token=self.token()
        if self.ask('Предоставление доступа','Разрешить только выбранный '+('run' if kind=='runs' else 'файл')+' для текущей цели?',str({'target':self.target,'path':path,'declaration':'Недоверенная ссылка не является разрешением'})):
            if token!=self.token():self.fail('Цель/settings изменились');return
            self.generation+=1
            values=self.allowed_runs if kind=='runs' else self.allowed_sources
            if path not in values:values.append(path)
            self.permissions.set('Текущие разрешения:\nФайлы: '+(', '.join(self.allowed_sources) or 'нет')+'\nRuns: '+(', '.join(self.allowed_runs) or 'нет'))
    def allow_dependency(self):
        selected=self.dependency_list.curselection()
        if selected:
            item=self.dependency_rows[selected[0]]
            if item:self.grant(*item)
    def allow_source(self):
        path=filedialog.askopenfilename(parent=self.app.root,title='Явно разрешаемый external file')
        if path:self.grant('external',path)
    def allow_run(self):
        path=filedialog.askdirectory(parent=self.app.root,title='Явно разрешаемый run')
        if path:self.grant('runs',path)
    def clear_permissions(self):self.generation+=1;self.allowed_sources=[];self.allowed_runs=[];self.permissions.set('Текущие разрешения: нет')
    def verify_selected(self):
        if self.selected and self.selected['zip']:self.set_target(self.selected['zip'])

    def request_verify(self):
        if not self.target:self.fail('Выберите directory/ZIP');return
        settings=self.app.settings;target=self.target;sources=tuple(self.allowed_sources);runs=tuple(self.allowed_runs);selection=self.token()
        extra_sources=set(sources)-set(self.dependencies.get('external',[]));extra_runs=set(runs)-set(self.dependencies.get('runs',[]))
        def preview(identity):
            if self.ask('Проверка пакета','Проверить текущую цель? '+('ВНИМАНИЕ: лишние разрешения: '+str(len(extra_sources)+len(extra_runs)) if extra_sources or extra_runs else 'Разрешения соответствуют declarations.'),f'Target: {target}\nTarget fingerprint: {identity}\nallow-source: {sources}\nallow-run: {runs}\nПроверить? Автоматического разрешения других путей нет.'):
                if selection!=self.token():self.fail('Stale target/settings/permissions');return
                self.task('verify',lambda:api.verify(settings,target,sources,runs,expected_identity=identity),self.verified,True)
        self.task('verify-preview',lambda:api.target_identity(target),preview)
    def verified(self,value):
        result=value['result']
        for key,var in self.dimension_vars.items():var.set(result['Authenticity']['status'] if key=='Authenticity' else result['checks'][key]['status'])
        lines=['Последнее наблюдение (не непрерывная проверка)','Target: '+value['target'],'Observation UTC: '+value['utc'],'Разрешения этого наблюдения: sources='+str(len(value['allowed_sources']))+', runs='+str(len(value['allowed_runs']))]+[f"{key}: {item['status']}" for key,item in result['checks'].items()]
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
        if self.selected and self.selected.get('zip'):
            if key=='zip':self.copy(self.selected['zip'])
            elif key=='sha256':
                item=self.selected;self.task('zip-checksum',lambda:api.zip_checksum(item),self.copy)
        else:self.fail('Значение ещё не установлено; выберите собранный пакет')
    def adapt(self,width):
        for group in self.adaptive_groups:
            columns=3 if width>=1050 else 2 if width>=850 else 1
            for index,button in enumerate(group):button.grid(row=index//columns,column=index%columns,sticky='w',padx=3,pady=2)
        buttons=(self.back_button,self.next_button,self.prepare_button,self.build_button)
        for button in buttons:button.pack_forget();button.grid_forget()
        for index,button in enumerate(buttons):
            button.grid(row=index//(4 if width>=1050 else 2),column=index%(4 if width>=1050 else 2),sticky='ew',padx=2,pady=2)

    def open_folder(self):
        if self.selected:
            directory=self.selected['directory']
            self.task('desktop-open',lambda:api.open_directory(directory),lambda value:None)
    def details(self):
        if self.selected:
            self.app.error('Immutable package plan',json.dumps(self.selected,ensure_ascii=False,indent=2));self.app.show_details()
