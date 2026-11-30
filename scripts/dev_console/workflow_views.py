"""A7.4 Tk views. Selections per section; no execution or evidence algorithms."""
import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog

from . import workflows as api
from .browser_views import BrowserViews
from .visual import confirm_action

SECTIONS=('Испытания','Процессы','История','Отчёты','Аудит')
SUMMARY_LABELS={'NOT_STARTED':'Испытание ещё не запущено','EXECUTION_PENDING':'Ожидается исполнение / A3', 'PENDING':'Summary ожидается',
 'READY':'Сводка сформирована','NOTICE':'Диагностическое workflow notice','ERROR':'Ошибка формирования summary','PARTIAL':'Частичная summary',
 'CORRUPT':'Повреждённая summary','UNAVAILABLE':'Records недоступны / повреждены','LEGACY_NO_SUMMARY':'Исторический v1 — summary не предусмотрена'}


class WorkflowPanel:
    def __init__(self, owner, section, host):
        self.owner=owner;self.app=owner.app;self.section=section;self.generation=0;self.page=0;self.rows=[];self.directory=None;self.value=None
        self.log=None;self.dispatched=False;self.refreshes=0;self.busy=False;self.selected_revision=0;self.index_revision=0;self.needs_observation=False
        self.host=host;self.list_override=None
        selector=ttk.Frame(host);selector.pack(fill='x')
        self.list_button=ttk.Button(selector,text='Список заданий ▾',command=self.toggle_list);self.list_button.grid(row=0,column=0,sticky='w')
        ttk.Button(selector,text='Открыть задание…',command=self.choose).grid(row=0,column=1,sticky='w')
        self.result_button=ttk.Button(selector,text='Результат выбранного',command=self.hide_list)
        self.index_header=ttk.Frame(host);self.index_header.pack(fill='x')
        bar=ttk.Frame(self.index_header);bar.pack(fill='x',pady=4)
        self.query=tk.StringVar();self.filter=tk.StringVar()
        self.entry=ttk.Entry(bar,textvariable=self.query,width=22);self.entry.grid(row=0,column=0,sticky='ew',padx=2)
        chooser=ttk.Combobox(bar,textvariable=self.filter,state='readonly',width=16,values=('', 'PREPARED','APPROVED','RUNNING','WAITING','BLOCKED','COMPLETED','PARTIAL','CORRUPT','UNSUPPORTED','UNREGISTERED'));chooser.grid(row=0,column=1,padx=2)
        bar.columnconfigure(0,weight=1)
        self.find=ttk.Button(bar,text='Найти',command=lambda:self.search());self.find.grid(row=0,column=2,padx=2)
        self.entry.bind('<Return>',lambda event:self.search());chooser.bind('<<ComboboxSelected>>',lambda event:self.search())
        tools=ttk.Frame(self.index_header);tools.pack(fill='x')
        ttk.Button(tools,text='Открыть задание…',command=self.choose).pack(side='left',padx=2)
        ttk.Button(tools,text='Обновить',command=self.refresh).pack(side='left',padx=2)
        self.count=tk.StringVar(value='Индекс не прочитан');ttk.Label(self.index_header,textvariable=self.count,wraplength=580).pack(anchor='w')
        panes=ttk.Panedwindow(host,orient='vertical');self.panes=panes;panes.pack(fill='both',expand=True)
        table=ttk.Frame(panes);detail=ttk.Frame(panes);self.table_frame=table;self.detail_frame=detail;panes.add(table,weight=1);panes.add(detail,weight=3)
        table.columnconfigure(0,weight=1);table.rowconfigure(0,weight=1)
        self.table=ttk.Treeview(table,columns=('title','id','state','summary','package'),show='headings',height=3)
        for key,title,width in [('title','Задание',210),('id','Workflow ID',230),('state','Saved state',120),('summary','Summary',100),('package','Package',100)]:
            self.table.heading(key,text=title);self.table.column(key,width=width,minwidth=70,stretch=True)
        self.table.grid(row=0,column=0,sticky='nsew')
        for orient,key,position in [('vertical','y',(0,1)),('horizontal','x',(1,0))]:
            scrollbar=ttk.Scrollbar(table,orient=orient,command=getattr(self.table,key+'view'));scrollbar.grid(row=position[0],column=position[1],sticky='ns' if key=='y' else 'ew');self.table.configure(**{key+'scrollcommand':scrollbar.set})
        self.table.bind('<<TreeviewSelect>>',self.select_row)
        def double(event):
            item=self.table.identify_row(event.y)
            if item:self.open(item)
        self.table.bind('<Double-1>',double)
        paging=ttk.Frame(table);paging.grid(row=2,column=0,sticky='ew')
        self.previous=ttk.Button(paging,text='Назад',command=lambda:self.turn(-1));self.previous.pack(side='left')
        self.page_info=tk.StringVar(value='Страница 1');ttk.Label(paging,textvariable=self.page_info).pack(side='left',padx=8)
        self.next=ttk.Button(paging,text='Далее',command=lambda:self.turn(1));self.next.pack(side='left')
        self.notice=tk.StringVar(value='Выберите подготовленное задание. Открытие не запускает операции.')
        label=ttk.Label(detail,textvariable=self.notice,wraplength=580);label.pack(anchor='w',fill='x',pady=3);self.notice_label=label
        self.actions=ttk.Frame(detail);self.actions.pack(fill='x')
        self.buttons={}
        for text,key,callback in [('Подтвердить и запустить…','start',lambda:self.confirm('start')),('Продолжить…','continue',lambda:self.confirm('continue')),
                                  ('Обновить результат','observe',self.observe),('Технический A3','report',self.open_report),('Первичные результаты','run',self.open_run),
                                  ('Каталог пакета','folder',self.open_folder),('Копировать ZIP','copy',self.copy_zip),('Копировать SHA-256','checksum',self.copy_checksum),('Проверить явно…','verify',self.verify),('Operation log','log',self.show_log)]:
            button=ttk.Button(self.actions,text=text,command=callback,style='Primary.TButton' if key=='start' else 'TButton');self.buttons[key]=button
        self.material_button=ttk.Button(self.actions,text='Материалы и действия ▾',command=self.material_menu)
        self.tabs=ttk.Notebook(detail);self.tabs.pack(fill='both',expand=True,pady=4)
        pages={}
        for name in ('Результат','Задание','Этапы и пакет','Технические данные'):
            page=ttk.Frame(self.tabs);self.tabs.add(page,text=name);pages[name]=page
        result=BrowserViews.scroll_page(pages['Результат']);self.result_body=result;self.result_fields={};self.result_labels=[];self.result_groups={}
        for key in ('Название','Область','Проблемы','Исполнение','Критерии','Тесты','Продолжительность','Ограничения','Доставка','Integrity','Completeness','Provenance','Authenticity','Дальнейшие действия'):
            group=ttk.LabelFrame(result,text=key,padding=5);self.result_groups[key]=group;group.pack(fill='x',pady=3)
            var=tk.StringVar(value='—');self.result_fields[key]=var
            widget=ttk.Label(group,textvariable=var,wraplength=550,justify='left');widget.pack(anchor='w',fill='x');self.result_labels.append(widget)
        self.preview_text=self.text(pages['Задание']);self.stage_text=self.text(pages['Этапы и пакет']);self.technical=self.text(pages['Технические данные'])
        from .interactions import table_menu
        table_menu(self.app.root,self.table,lambda item:next(r for r in self.rows if r['directory']==item),
                   lambda row:[('Открыть точное задание',lambda value:self.open(value['directory']),True),('Копировать Workflow ID',lambda value:self.copy(value['id']),True)],
                   self.token,on_select=self.select_row)
        self.detail_frame.bind('<Configure>',lambda event:self.adapt())
        self.adapt()

    def text(self,host):
        text=tk.Text(host,wrap='word',state='disabled',height=8)
        bar=ttk.Scrollbar(host,command=text.yview);bar.pack(side='right',fill='y');text.configure(yscrollcommand=bar.set);text.pack(fill='both',expand=True);return text

    def put(self,widget,value):
        limit=self.app.settings.log_limit_bytes;raw=str(value).encode('utf-8');message=raw[:limit].decode('utf-8',errors='replace')
        if len(raw)>limit:message+='\n[УСЕЧЕНО: увеличьте лимит отображения; запуск требует полностью доступного preview]'
        self.app.execution.set_text(widget,message)

    def index_token(self):return self.app.revision,self.index_revision

    def token(self):return self.app.revision,self.generation,self.directory

    def fail(self,message,details=None):
        self.notice.set('Ошибка: '+message);self.app.error(message,details)

    def search(self):self.page=0;self.index_revision+=1;self.refresh()
    def turn(self,delta):self.page=max(0,self.page+delta);self.index_revision+=1;self.refresh()
    def choose(self):
        path=filedialog.askdirectory(parent=self.app.root,initialdir=self.app.settings.workflows_root,title='Зарегистрированное workflow задание',mustexist=True)
        if path:self.open(path)

    def refresh(self):
        settings=self.app.settings;page=self.page;query=self.query.get();status=self.filter.get()
        if self.directory:self.observe()
        self.owner.task(self,'index',lambda:api.index(settings,query,status,page),self.show_index)

    def show_index(self,value):
        self.rows=value['rows'];self.scope=value['scope'];self.table.delete(*self.table.get_children())
        for row in self.rows:self.table.insert('','end',iid=row['directory'],values=(row['title'],row['id'],row['status'],row['summary'],row['package']))
        if self.directory in self.table.get_children():
            self.table.selection_set(self.directory)
            if self.value and 'state' in self.value:
                task=self.value['preview']['preview']['task'];state=self.value['state'];available=self.value['summary']
                self.table.item(self.directory,values=(task['title'],task['workflow_id'],state['status'],available['status'],state['stages'].get('build',{}).get('status','PENDING')))
        self.count.set(f"Найдено {value['matched']} из {value['indexed']} в ограниченном индексе"+(' · ЧАСТИЧНЫЙ' if value['partial'] else ''))
        self.page_info.set(f"Страница {value['page']+1}")
        self.previous.state(['!disabled'] if value['page'] else ['disabled']);self.next.state(['!disabled'] if value['more'] else ['disabled'])
        if self.directory and self.directory not in self.table.get_children():self.notice.set('Выбранное exact задание вне страницы/фильтра: '+self.directory)

    def select_row(self,event=None):
        choice=self.table.selection()
        if choice and choice[0]!=self.directory:self.open(choice[0])

    def open(self,directory):
        self.generation+=1;self.directory=str(directory);self.list_override=None;self.needs_observation=False;self.value=None;self.log=None;self.dispatched=False;self.refreshes=0
        for v in self.result_fields.values():v.set('Загрузка; прежний результат скрыт')
        for t in (self.preview_text,self.stage_text,self.technical):self.put(t,'Загрузка точного задания…')
        self.tabs.select(1 if self.section=='Испытания' else 0)
        self.notice.set('Загрузка: '+str(directory));self.enable();self.refresh()

    def observe(self):
        if not self.directory:return
        settings=self.app.settings;directory=self.directory
        self.owner.task(self,'observe',lambda:api.observe(settings,directory),self.render)

    def render(self,value):
        self.value=value;self.refreshes+=1;self.enable()
        if 'preview' not in value:
            for v in self.result_fields.values():v.set('Не подтверждено')
            self.fail(value.get('diagnostic','Records недоступны'));return
        p=value['preview']['preview'];task=p['task'];state=value['state'];available=value['summary'];payload=available.get('payload')
        self.notice.set(f"{task['title']} · {task['workflow_id']} · {state['status']}\n"+SUMMARY_LABELS[available['status']]+(' · DISPATCHED_NOT_ACCEPTED: ожидается backend observation' if self.dispatched and state['status'] in ('PREPARED','APPROVED') else ''))
        self.result_fields['Название'].set(task['title']+'\n'+task['inputs']['purpose']);self.result_fields['Область'].set(task['inputs']['scope'])
        self.result_fields['Исполнение'].set((state['run_observation'].get('saved_state',{}).get('status','UNKNOWN'))+' · живость NOT_CHECKED')
        self.result_groups['Проблемы'].pack_configure(before=self.result_groups['Название'] if payload and payload['problems'] else self.result_groups['Исполнение'])
        if payload:
            self.result_fields['Исполнение'].set(payload['execution']['status']+' · snapshot '+payload['execution_snapshot']['sha'][:12]+' · живость NOT_CHECKED')
            self.result_fields['Критерии'].set('\n'.join(g['label']+': '+g['criterion']['normalized']+' · trusted='+str(g['criterion']['trusted']) for g in payload['groups']) or 'Неизвестны / A3 notice')
            counts=payload['testcase_counts'];self.result_fields['Тесты'].set(', '.join(k+': '+str(counts[k]) for k in ('passed','failed','errors','skipped')) if counts is not None else 'Общий count неизвестен / группы не суммируются')
            duration=payload['durations']['execution_wall'];self.result_fields['Продолжительность'].set(f'{duration:.3f} с (execution wall)' if duration is not None else 'Неизвестна')
            self.result_fields['Проблемы'].set('\n'.join(x['code']+(' · '+str(x.get('step')) if x.get('step') else '')+(' · '+str(x['reason'].get('reason',x['reason'].get('code','UNKNOWN')) if isinstance(x['reason'],dict) else x['reason']) if x.get('reason') else '') for x in payload['problems']) or 'Не зарегистрированы')
            self.result_fields['Ограничения'].set('\n'.join(payload['limitations']));self.result_fields['Дальнейшие действия'].set('\n'.join(payload['next_actions']) or 'Открыть A3/пакет при необходимости; передача — отдельное решение владельца')
            if payload['problems']:
                self.result_fields['Проблемы'].set('ТРЕБУЕТ ВНИМАНИЯ\n'+self.result_fields['Проблемы'].get())
        else:
            for key in ('Критерии','Тесты','Продолжительность'):self.result_fields[key].set('Неизвестно; '+SUMMARY_LABELS[available['status']])
            self.result_fields['Проблемы'].set(available['reason'] if available['status'] in ('ERROR','PARTIAL','CORRUPT','UNAVAILABLE') else 'Ошибка не установлена; '+available['reason'])
            self.result_fields['Ограничения'].set('Stored state не доказывает живость. Нет automatic retry/recovery.')
            self.result_fields['Дальнейшие действия'].set((state.get('diagnostic') or {}).get('next_action') or 'Обновить результат; для новых задач не требуется ручной перенос metadata')
        delivery=state['delivery'];package=delivery['package_record'];verification=delivery['verification_observation']
        dimensions={k:v.get('status','UNKNOWN') for k,v in (verification or {}).get('raw',{}).get('checks',{}).items()}
        if verification:dimensions['Authenticity']=verification['raw'].get('Authenticity',{}).get('status','UNVERIFIED')
        for key in ('Integrity','Completeness','Provenance','Authenticity'):
            self.result_fields[key].set(dimensions.get(key,'Сохранённой verification нет')+(' · подлинность независимо не подтверждена' if key=='Authenticity' and dimensions.get(key)=='UNVERIFIED' else ''))
        if state['diagnostic']:
            self.result_fields['Проблемы'].set(self.result_fields['Проблемы'].get()+'\nWorkflow '+state['status']+': '+state['diagnostic']['reason'])
            self.result_fields['Дальнейшие действия'].set(self.result_fields['Дальнейшие действия'].get()+'\n'+state['diagnostic']['next_action'])
        self.result_fields['Доставка'].set('A3: '+('зарегистрирован exact report' if delivery['exact_report'] else 'ожидается / недоступен')+'\nSummary delivery revision: '+available.get('delivery','отсутствует')+'\nПакет: '+('сохранён build record' if package else 'не собран')+'\n'+' · '.join(k+': '+v for k,v in dimensions.items())+ ('\nVerification: сохранённое наблюдение '+verification['observed_utc'] if verification else '\nVerification ещё не зарегистрирована'))
        steps=[]
        for step in task['plan']['steps']:
            steps.append(dict(id=step['id'],producer=step['producer'],argv=step['argv'],cwd=step['cwd'],timeout=step['timeout'],grace=task['plan']['grace'],inputs=task['plan']['inputs'],artifacts=step['expected_artifacts'],resources=task['plan']['resources'],preconditions=step['preconditions']))
        preview=dict(title=task['title'],purpose=task['inputs']['purpose'],scope=task['inputs']['scope'],snapshots=task['inputs']['snapshots'],execution=task['plan']['snapshot'],criteria=task['criteria'],steps=steps,limits=task['limits'],profile=task['profile_binding'],access=task['access'],operations=api.backend.approved_operations(task),recovery=task['recovery'],checksum=p['task_sha256'],directory=value['directory'])
        lines=[task['title'],task['inputs']['purpose'],'Область: '+task['inputs']['scope'],
               'Candidate: '+task['inputs']['snapshots']['candidate']['sha'],'Execution: '+task['plan']['snapshot']['sha'],
               'Профиль: '+task['profile_binding']['profile_id']+' / '+str(task['profile_binding']['revision']),
               'Критерии (ссылки на immutable plan/inputs): '+', '.join(v['id']+' → '+v['input_ref'] for v in task['criteria']),
               'Операции: '+', '.join(preview['operations'])]
        for step in steps:lines += ['\nШаг '+step['id']+' · producer '+str(step['producer']['kind']), 'Полный argv: '+json.dumps(step['argv'],ensure_ascii=False),'cwd: '+step['cwd'],'Timeout: '+str(step['timeout'])+' с; grace: '+str(step['grace'])+' с','Artifacts: '+json.dumps(step['artifacts'],ensure_ascii=False)]
        lines+=['\nЗапрашиваемый доступ (даётся только подтверждением):']
        for kind,paths in task['access'].items():lines += [kind+':']+list(paths)
        lines+=['Recovery: '+json.dumps(task['recovery'],ensure_ascii=False),'Task SHA-256: '+p['task_sha256'],'Полные resources/preconditions/snapshot bases/timeouts и JSON — техническая вкладка и confirmation scope.']
        self.put(self.preview_text,'\n'.join(lines))
        stage_lines=['Saved workflow: '+state['status'],'Живость coordinator: NOT_CHECKED','DISPATCHED_NOT_ACCEPTED — отправка не является acceptance.']
        acceptance=(state['delivery']['execution'] or {}).get('acceptance');stage_lines+=['A2 recorded acceptance: '+str((acceptance or {}).get('status','UNKNOWN'))]
        for stage in ('execution','reporting','summary','resolver','prepare','build','verify'):stage_lines.append(stage+': '+state['stages'].get(stage,{}).get('status','NOT_RECORDED'))
        stage_lines += ['\nPackage identity: '+task['inputs']['package_id'], 'ZIP: '+str((package or {}).get('zip')), 'SHA-256: '+str((package or {}).get('zip_sha256')), 'Bytes: '+str((package or {}).get('zip_bytes')),
                        'Verification observation: '+str((verification or {}).get('observed_utc')),'Dimensions: '+str(dimensions),'Findings: '+str((verification or {}).get('raw',{}).get('checks')),
                        'Диагностика: '+str(state['diagnostic']), 'Нет automatic retry/reconciliation/cleanup.']
        self.put(self.stage_text,'\n'.join(stage_lines));self.put(self.technical,json.dumps(value,ensure_ascii=False,indent=2))
        for row in self.rows:
            if row['directory']==self.directory:row.update(status=state['status'],summary=available['status'],package=state['stages'].get('build',{}).get('status','PENDING'))
        if self.directory in self.table.get_children():
            self.table.item(self.directory,values=(task['title'],task['workflow_id'],state['status'],available['status'],state['stages'].get('build',{}).get('status','PENDING')))
        self.adapt()

    def enable(self):
        valid=self.value and 'preview' in self.value;modern=valid and self.value['preview']['preview']['task']['schema'].endswith('/2')
        for key in self.buttons:self.buttons[key].state(['!disabled'] if valid else ['disabled'])
        state=self.value.get('status') if valid else None
        self.buttons['start'].state(['!disabled'] if modern and not self.busy and state in ('PREPARED','APPROVED') else ['disabled'])
        self.buttons['continue'].state(['!disabled'] if modern and not self.busy and state not in ('PREPARED','APPROVED') else ['disabled'])
        self.buttons['log'].state(['!disabled'] if self.log else ['disabled'])

    def confirm(self,operation):
        if not self.value or 'preview' not in self.value:return
        item=self.value;settings=self.app.settings;revision=self.app.revision;token=self.token()
        def prepared(binding):
            task=item['preview']['preview']['task']
            message=(task['title']+'\n'+task['inputs']['purpose']+'\n'+('Один workflow: A2 → A3 → summary → A4. Код плана выполняется как доверенный локальный код.' if operation=='start' else 'Постобработка: A2 повторно не запускается. Busy/UNKNOWN сохраняются без retry.'))
            details=json.dumps(item['preview'],ensure_ascii=False,indent=2)
            accepted=confirm_action(self.app.root,'Запуск workflow' if operation=='start' else 'Продолжение workflow',message,details)
            if not accepted:return
            if self.token()!=token:self.fail('Selection/settings изменились; обновите preview');return
            self.busy=True;self.enable()
            self.owner.task(self,'dispatch',lambda:api.dispatch(settings,binding,revision),self.sent)
        self.owner.task(self,'confirmation',lambda:api.confirmation(settings,item,revision,operation),prepared)

    def sent(self,value):
        self.busy=False;self.log=value['operation_log'];self.dispatched=True;self.refreshes=0;self.tabs.select(0)
        self.notice.set('DISPATCHED_NOT_ACCEPTED — команда отправлена; backend acceptance ещё не подтверждён')
        self.enable();self.observe()

    def show_log(self):
        if self.log:self.owner.task(self,'log',lambda:api.operation_log(self.log),lambda v:(self.put(self.technical,v['text']),self.tabs.select(3)))

    def exact(self):
        if not self.value or 'state' not in self.value:return None
        return self.value['state']['delivery']

    def open_report(self):
        value=self.exact();ref=value['exact_report'] if value else None
        if ref:
            run=self.value['preview']['preview']['task']['inputs']['run']['directory']
            try:relative=str(Path(ref['directory']).relative_to(run))
            except (ValueError,TypeError):self.fail('Exact report path вне зарегистрированного run');return
            self.app.browser.open_report(run,relative)
        else:self.fail('Exact A3 report отсутствует')
    def open_run(self):
        if not self.value or 'preview' not in self.value:return
        self.app.show_manual('Процессы');self.app.execution.select_process(self.value['preview']['preview']['task']['inputs']['run']['directory'])
    def copy(self,value):self.app.root.clipboard_clear();self.app.root.clipboard_append(value)
    def copy_zip(self):
        value=self.exact();package=value['package_record'] if value else None
        if package and package.get('ready'):self.copy(package['zip'])
        else:self.fail('Завершённый build record отсутствует')
    def copy_checksum(self):
        value=self.exact();package=value['package_record'] if value else None
        if package and package.get('ready'):self.copy(package['zip_sha256'])
        else:self.fail('Нет завершённого build record')
    def open_folder(self):
        value=self.exact();package=value['package_record'] if value else None
        if package:
            from .packaging import open_directory
            self.owner.task(self,'folder',lambda:open_directory(package['directory']),lambda value:None)
    def verify(self):
        value=self.exact();package=value['package_record'] if value else None
        if not package or not package.get('ready'):self.fail('Нет завершённого build record');return
        self.app.show_manual('Аудит');self.app.audit.set_target(package['zip'])
    def material_menu(self):
        from .interactions import manager
        token=self.token();menu=tk.Menu(self.app.root,tearoff=False)
        for key in ('report','run','folder','copy','checksum','verify','log','continue'):
            button=self.buttons[key]
            def perform(k=key):
                if token==self.token():self.buttons[k].invoke()
            menu.add_command(label=button.cget('text'),command=perform,state='disabled' if button.instate(['disabled']) else 'normal')
        manager(self.app.root).show(menu,self.material_button.winfo_rootx(),self.material_button.winfo_rooty()+self.material_button.winfo_height(),self.material_button)

    def hide_list(self):self.list_override=False;self.adapt()

    def toggle_list(self):
        self.list_override=not bool(self.index_header.winfo_manager());self.adapt()

    def adapt(self):
        width=max(400,self.app.root.winfo_width()-(220 if self.app.navigation.winfo_ismapped() else 60))
        compact=self.app.root.winfo_width()<1100
        visible=self.list_override if self.list_override is not None else not(compact and self.directory)
        if visible:
            if not self.index_header.winfo_manager():self.index_header.pack(fill='x',before=self.panes)
            if str(self.table_frame) not in self.panes.panes():self.panes.insert(0,self.table_frame,weight=1)
        else:
            self.index_header.pack_forget()
            if str(self.table_frame) in self.panes.panes():self.panes.forget(self.table_frame)
        show_detail=not(compact and visible)
        if compact and visible and self.directory:self.result_button.grid(row=1,column=0,columnspan=2,sticky='w')
        else:self.result_button.grid_remove()
        if show_detail and str(self.detail_frame) not in self.panes.panes():self.panes.add(self.detail_frame,weight=3)
        elif not show_detail and str(self.detail_frame) in self.panes.panes():self.panes.forget(self.detail_frame)
        self.list_button.configure(text='Скрыть список ▴' if visible else 'Список заданий ▾')
        width=max(360,self.detail_frame.winfo_width()-20) if self.detail_frame.winfo_width()>50 else width
        for key,button in self.buttons.items():
            if key not in ('start','continue','observe'):button.grid_remove()
        self.buttons['continue'].grid_remove()
        controls=([self.buttons['start']] if not self.value or self.value.get('status') in ('PREPARED','APPROVED') else [])+[self.buttons['observe'],self.material_button]
        if self.value and self.value.get('status') in ('WAITING','BLOCKED','RUNNING'):controls.insert(0,self.buttons['continue'])
        elif self.value and self.value.get('status') not in ('PREPARED','APPROVED'):self.buttons['start'].grid_remove()
        for index,button in enumerate(controls):button.grid(row=index//2,column=index%2,sticky='ew',padx=2,pady=2)
        for col in range(3):self.actions.columnconfigure(col,weight=1)
        self.notice_label.configure(wraplength=width-35)
        for label in self.result_labels:label.configure(wraplength=width-70)


class WorkflowViews:
    def __init__(self,app):
        self.app=app;self.callbacks={};self.panels={}
        self.timer=app.root.after(1500,self.watch)
    def task(self,panel,key,function,callback):
        context=panel.index_token if key=='index' else panel.token
        token=context()
        def guarded():
            if token!=context():raise ValueError('Stale selection/settings; queued operation not executed')
            return function()
        operation=self.app.dispatcher.submit('workflow:'+panel.section+':'+key+':'+str(panel.index_revision if key=='index' else panel.generation),self.app.revision,guarded)
        if operation is None:
            if key=='observe':panel.needs_observation=True
            if key=='dispatch':panel.busy=False;panel.enable()
            panel.notice.set('BUSY: bounded очередь занята; повторите явное действие позже');return
        if key=='observe':panel.needs_observation=False
        self.callbacks[operation]=(panel,token,callback)
    def deliver(self,result):
        panel,token,callback=self.callbacks.pop(result.operation_id,(None,None,None))
        if panel is None:return
        context=panel.index_token if ':index:' in getattr(result,'key','') else panel.token
        if token!=context():return
        if result.state=='FAILED':
            if ':dispatch:' in getattr(result,'key',''):panel.busy=False
            panel.refreshes+=1;panel.enable();panel.fail(result.error,result.details)
        else:callback(result.value)
    def flush_reads(self):
        name=self.app.current_section;panel=self.panels.get(name)
        if panel and panel.needs_observation and self.app.mode_tabs[name].index('current')==0:panel.observe()

    def reset(self):
        self.callbacks.clear()
        for panel in self.panels.values():
            panel.generation+=1;panel.index_revision+=1;panel.needs_observation=False;panel.directory=None;panel.value=None;panel.log=None;panel.busy=False;panel.rows=[];panel.table.delete(*panel.table.get_children())
            for variable in panel.result_fields.values():variable.set('Выберите задание в текущих settings')
            for text in (panel.preview_text,panel.stage_text,panel.technical):panel.put(text,'Прежний selection инвалидирован')
            panel.notice.set('Settings изменились; выберите задание заново');panel.enable()
    def shown(self,name):
        if name in SECTIONS and self.app.mode_tabs[name].index('current')==0:
            if name not in self.panels:self.panels[name]=WorkflowPanel(self,name,self.app.workflow_hosts[name])
            self.panels[name].refresh()
    def watch(self):
        if self.app.closed:return
        name=self.app.current_section;panel=self.panels.get(name)
        if panel and self.app.mode_tabs[name].index('current')==0 and panel.directory and panel.value:
            value=panel.value
            if 'state' in value:
                state=value['state'];pending=state['status'] in ('RUNNING','WAITING','BLOCKED','APPROVED') or panel.dispatched and state['status']=='PREPARED'
                signature=(state['last_hash'],value['summary']['status'],value['summary'].get('delivery'))
                panel.stable_count=(getattr(panel,'stable_count',0)+1) if getattr(panel,'signature',None)==signature else 0
                panel.signature=signature
                pending=pending or (state['status']=='COMPLETED' and value['summary'].get('delivery')=='PENDING')
                if state['status'] in ('BLOCKED','WAITING') and panel.stable_count>=3:pending=False
                if pending and panel.refreshes<120:panel.observe()  # selected only; max three minutes, manual refresh remains
        self.timer=self.app.root.after(1500,self.watch)
    def adapt(self):
        for panel in self.panels.values():panel.adapt()
