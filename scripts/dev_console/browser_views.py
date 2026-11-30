"""Независимые selection contexts Истории и Отчётов, доставка DTO только main thread."""
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import reporting as api
from .presentation import run_summary, report_details


class BrowserViews:
    def __init__(self, app):
        self.app=app;self.callbacks={};self.generation=0;self.report_generation=0
        self.page=0;self.rows=[];self.directory=None;self.choices=[];self.current=None
        history=app.manual_views['История'];report=app.manual_views['Отчёты']
        for frame in (history,report):
            for child in frame.winfo_children():child.destroy()
        history=self.scroll_page(history);report=self.scroll_page(report)
        bar=ttk.Frame(history);bar.pack(fill='x',pady=6)
        self.filters={key:tk.StringVar() for key in ('id','stage','state','snapshot','from','to')}
        self.mode=tk.StringVar(value='Run ID');self.query=tk.StringVar();self.status_query=tk.StringVar()
        self.modes={'Run ID':'id','Этап':'stage','Snapshot':'snapshot','Статус исполнения':'state','Дата / диапазон':'date','Все отображаемые поля':'any'}
        self.search_bar=bar
        selector=ttk.Combobox(bar,textvariable=self.mode,values=tuple(self.modes),state='readonly',width=23)
        selector.pack(fill='x')
        self.query_entry=ttk.Entry(bar,textvariable=self.query,width=24);self.query_entry.pack(fill='x',expand=True)
        self.status_entry=ttk.Combobox(bar,textvariable=self.status_query,values=('', 'PREPARED','RUNNING','COMPLETED','FAILED','INTERRUPTED','BLOCKED','UNKNOWN','NON_RUN_AGGREGATE'),state='readonly',width=20)
        def mode_changed(event=None):
            self.query_entry.pack_forget();self.status_entry.pack_forget()
            (self.status_entry if self.modes[self.mode.get()]=='state' else self.query_entry).pack(fill='x',expand=True)
        selector.bind('<<ComboboxSelected>>',lambda event:self.adapt(self.app.root.winfo_width()))
        self.selector=selector
        self.find=ttk.Button(bar,text='Найти',style='Primary.TButton',command=self.search);self.find.pack(fill='x')
        for widget in (selector,self.query_entry,self.status_entry):widget.bind('<Return>',lambda event:self.search())
        self.history_page=history
        actions=ttk.Frame(history);self.search_actions=actions;actions.pack(fill='x')
        ttk.Button(actions,text='Область индекса',command=lambda:self.app.error('Область индекса',getattr(self,'scope_detail','Индекс ещё не прочитан'))).pack(side='left')
        ttk.Button(actions,text='Сбросить',command=self.clear_filters).pack(side='left')
        advanced=ttk.LabelFrame(history,text='Расширенные фильтры',padding=5)
        ttk.Button(actions,text='Расширенные фильтры ▾',command=lambda:advanced.pack(fill='x',after=bar) if not advanced.winfo_manager() else advanced.pack_forget()).pack(side='left')
        for index,(key,title) in enumerate((('id','Run ID'),('stage','Этап'),('state','Статус'),('snapshot','SHA'),('from','С даты YYYY-MM-DD'),('to','По дату YYYY-MM-DD'))):
            row=index;col=0
            ttk.Label(advanced,text=title).grid(row=row,column=col,sticky='w')
            widget=ttk.Entry(advanced,textvariable=self.filters[key],width=20) if key!='state' else ttk.Combobox(advanced,textvariable=self.filters[key],values=self.status_entry['values'],state='readonly',width=20)
            widget.grid(row=row,column=col+1,sticky='ew');widget.bind('<Return>',lambda event:self.search())
            advanced.columnconfigure(col+1,weight=1)
        self.scope=tk.StringVar(value='Индекс ещё не загружен')
        ttk.Label(history,textvariable=self.scope,wraplength=500).pack(anchor='w')
        frame=ttk.Frame(history);frame.pack(fill='both',expand=True)
        self.table=ttk.Treeview(frame,columns=('id','stage','state','kind','utc'),show='headings')
        for key,label in zip(('id','stage','state','kind','utc'),('Run ID','Этап','Execution','Тип записи','UTC state')):
            self.table.heading(key,text=label);self.table.column(key,width=155)
        frame.columnconfigure(0,weight=1);frame.rowconfigure(0,weight=1)
        self.table.grid(row=0,column=0,sticky='nsew')
        horizontal=ttk.Scrollbar(frame,orient='horizontal',command=self.table.xview);horizontal.grid(row=1,column=0,sticky='ew');self.table.configure(xscrollcommand=horizontal.set)
        scrollbar=ttk.Scrollbar(frame,command=self.table.yview);scrollbar.grid(row=0,column=1,sticky='ns');self.table.configure(yscrollcommand=scrollbar.set)
        paging=ttk.Frame(history);paging.pack(fill='x',pady=6)
        self.previous=ttk.Button(paging,text='Предыдущая страница',command=lambda:self.turn(-1));self.previous.pack(side='left')
        self.page_label=tk.StringVar(value='Страница 1');ttk.Label(paging,textvariable=self.page_label).pack(side='left',padx=12)
        self.next=ttk.Button(paging,text='Следующая страница',command=lambda:self.turn(1));self.next.pack(side='left')
        selected_actions=ttk.Frame(history);selected_actions.pack(fill='x')
        ttk.Button(selected_actions,text='Открыть отчёт',command=self.to_report).pack(side='left')
        ttk.Button(selected_actions,text='Первичные результаты',command=self.to_process).pack(side='left')
        ttk.Button(selected_actions,text='В черновик пакета…',command=self.draft_history_report).pack(side='left')
        self.history_details=tk.StringVar(value='Выберите испытание; отрицательные записи не исключаются.')
        ttk.Label(history,textvariable=self.history_details,wraplength=500).pack(anchor='w')
        self.table.bind('<<TreeviewSelect>>',self.select_history)
        from .interactions import table_menu, run_actions
        def primary(directory):app.show_manual('Процессы');app.execution.select_process(directory)
        table_menu(app.root,self.table,lambda item:self.rows[int(item)],lambda row:run_actions(app,row,self.open_report,primary),lambda:(app.revision,self.generation))
        def double(event):
            item=self.table.identify_row(event.y)
            if not item:return 'break'
            self.table.selection_set(item)
            row=self.rows[int(item)]
            if row.get('kind')=='REGISTERED':self.open_report(row['directory'])
            else:app.error('Запись не является читаемым registered run',str(row))
            return 'break'
        self.table.bind('<Double-1>',double)
        controls=ttk.LabelFrame(report,text='Выбор испытания и версии');controls.pack(fill='x')
        ttk.Button(controls,text='Выбрать run…',command=self.choose_run).pack(side='left')
        self.version=tk.StringVar(value='2')
        ttk.Combobox(controls,textvariable=self.version,values=('1','2'),state='readonly',width=3).pack(side='left')
        self.choice=tk.StringVar();self.combo=ttk.Combobox(controls,textvariable=self.choice,state='readonly',width=18)
        self.combo.pack(side='left',fill='x',expand=True);self.combo.bind('<<ComboboxSelected>>',lambda ev:self.load_report())
        self.report_buttons=[]
        report_actions=ttk.LabelFrame(report,text='Действия над отчётом');report_actions.pack(fill='x',pady=5)
        for text,op in (('Сформировать','generate'),('Проверить источники','check'),('Восстановить partial…','recover')):
            button=ttk.Button(report_actions,text=text,command=lambda action=op:self.operate(action));button.pack(anchor='w',pady=2)
            self.report_buttons.append(button)
            if op=='check':button.configure(style='Primary.TButton')
            if op=='recover':button.state(['disabled'])
        ttk.Label(report,text='Recovery выбранного partial недоступно: точная цель не гарантируется A3.',wraplength=500).pack(anchor='w')
        ttk.Button(report,text='К первичным результатам',command=self.report_to_process).pack(anchor='w',pady=6)
        ttk.Button(report,text='Пути / fingerprints / ограничения',command=lambda:app.error('Технические ссылки',str({'directory':self.directory,'report':self.choice.get(),'recovery':'selected target identity unavailable'}))).pack(anchor='w')
        ttk.Button(report,text='Выбранный report в пакет',command=lambda:app.audit.add_report(self.directory,str(__import__('pathlib').Path(self.directory)/self.choice.get())) if self.directory and self.choice.get() else None).pack(anchor='w')
        self.identity=tk.StringVar(value='Run не выбран')
        ttk.Label(report,textvariable=self.identity,wraplength=500).pack(anchor='w')
        notebook=ttk.Notebook(report);self.report_notebook=notebook;self.raw_views={}
        notebook.bind('<<NotebookTabChanged>>',lambda event:self.show_technical())
        notebook.pack(fill='both',expand=True)
        self.texts={}
        for title in ('Результат','Метрики и диагностика','Markdown','JSON / источники'):
            frame=ttk.Frame(notebook);notebook.add(frame,text=title)
            if title=='Результат':self.result_frame=frame;self.result_fields={}
            else:self.texts[title]=app.execution.text(frame)

    def show_technical(self):
        try:title=self.report_notebook.tab(self.report_notebook.select(),'text')
        except tk.TclError:return
        if title in self.raw_views and title in self.texts:self.app.execution.set_text(self.texts[title],self.raw_views[title])

    def clear_result(self):
        for child in self.result_frame.winfo_children():
            child.destroy()
        ttk.Label(self.result_frame,text='Выберите испытание и конкретную версию отчёта.').pack(anchor='w',padx=10,pady=10)

    def render_result(self,obj,verification):
        from .visual import report_fields
        for child in self.result_frame.winfo_children():
            child.destroy()
        self.result_fields=report_fields(obj,verification)
        columns=4 if self.app.root.winfo_width()>=1200 else 2 if self.app.root.winfo_width()>=1050 else 1
        for index,(label,value) in enumerate(self.result_fields.items()):
            group=ttk.LabelFrame(self.result_frame,text=label,padding=10,style='Card.TLabelframe')
            group.grid(row=index//columns,column=index%columns,sticky='nsew',padx=5,pady=5)
            ttk.Label(group,text=value,wraplength=250 if columns==4 else 440,style='Metric.TLabel' if label in ('passed','failed','errors','skipped') else 'Card.TLabel').pack(anchor='w',fill='x')
        for column in range(columns):self.result_frame.columnconfigure(column,weight=1)

    def adapt(self,width):
        key=(width>=1200,width>=1050,self.mode.get(),self.app.root.winfo_height())
        if getattr(self,'_layout_key',None)==key:return
        self._layout_key=key
        self.search_actions.pack_forget()
        self.search_actions.pack(in_=self.search_bar,side='left') if width>=1050 else self.search_actions.pack(in_=self.history_page,after=self.search_bar,fill='x')
        for widget in (self.selector,self.query_entry,self.status_entry,self.find):widget.pack_forget()
        query=self.status_entry if self.modes[self.mode.get()]=='state' else self.query_entry
        for widget in (self.selector,query,self.find):widget.pack(side='left' if width>=1050 else 'top',fill='x',expand=widget==query,before=self.search_actions if width>=1050 else None)
        self.table.configure(height=max(4,min(18,(self.app.root.winfo_height()-400)//30)))
        for button in self.report_buttons:
            button.pack_forget();button.pack(side='left' if width>=1050 else 'top',anchor='w',padx=3,pady=2)
        columns=4 if width>=1200 else 2 if width>=1050 else 1
        if getattr(self,'result_columns',None)!=columns and self.current:
            self.result_columns=columns;self.render_result(self.current['receipt'],self.current['verification'])

    @staticmethod
    def scroll_page(parent):
        canvas=tk.Canvas(parent,highlightthickness=0)
        scroll=ttk.Scrollbar(parent,command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True)
        inner=ttk.Frame(canvas)
        window=canvas.create_window(0,0,window=inner,anchor='nw')
        inner.bind('<Configure>',lambda event:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda event:canvas.itemconfigure(window,width=event.width))
        return inner

    def task(self,key,fn,callback,token):
        op=self.app.dispatcher.submit('browser:'+key,self.app.revision,fn)
        if op is None:self.app.error('BUSY: повторите действие позже');return
        self.callbacks[op]=(callback,token)
        self.app.status.set('RUNNING: '+key)

    def deliver(self,result):
        callback,token=self.callbacks.pop(result.operation_id,(None,None))
        if callback is None or token!=(self.generation,self.report_generation,self.app.revision):return
        if result.state=='FAILED':self.app.error(result.error,result.details);return
        callback(result.value)

    def token(self):return (self.generation,self.report_generation,self.app.revision)

    def reset(self):
        self.generation+=1;self.report_generation+=1;self.callbacks.clear();self.directory=None;self.current=None;self.rows=[]
        self.clear_result()
        self.table.delete(*self.table.get_children());self.identity.set('Settings изменились; выберите run заново')
        for text in self.texts.values():self.app.execution.set_text(text,'Сведения не загружены')

    def search_filters(self):
        return compose_filters({key:var.get() for key,var in self.filters.items()},self.modes[self.mode.get()],self.status_query.get() if self.modes[self.mode.get()]=='state' else self.query.get())

    def clear_filters(self):
        for var in self.filters.values():var.set('')
        self.query.set('');self.status_query.set('');self.search()

    def search(self):self.page=0;self.load_history()
    def turn(self,direction):self.page=max(0,self.page+direction);self.load_history()

    def load_history(self):
        self.generation+=1;settings=self.app.settings;filters=self.search_filters();page=self.page
        def display(value):
            self.previous.state(['!disabled'] if page>0 else ['disabled']);self.next.state(['!disabled'] if value['more'] else ['disabled']);self.page_label.set('Страница '+str(page+1))
            self.rows=value['rows'];self.table.delete(*self.table.get_children())
            for i,row in enumerate(self.rows):self.table.insert('','end',iid=str(i),values=(row['run_id'],row['stage'],row['status'],row['kind'],row['utc']))
            self.scope_detail=value['scope']
            self.scope.set(f"Найдено: {value['matched']} · В индексе: {value['indexed']} · Область: {'частичная' if value['partial'] else 'все доступные записи'}")
        self.task('history',lambda:api.history(settings,filters,page),display,self.token())

    def select_history(self,event=None):
        selection=self.table.selection()
        if selection:self.history_details.set(run_summary(self.rows[int(selection[0])]))

    def history_directory(self):
        selection=self.table.selection();return self.rows[int(selection[0])]['directory'] if selection else None
    def to_report(self):
        directory=self.history_directory()
        if directory:self.open_report(directory)
    def to_process(self):
        directory=self.history_directory()
        if directory:self.app.show_manual('Процессы');self.app.execution.select_process(directory)
    def report_to_process(self):
        if self.directory:self.app.show_manual('Процессы');self.app.execution.select_process(self.directory)
    def draft_history_report(self):
        directory=self.history_directory()
        if directory:self.open_report(directory)
        self.app.error('Выберите конкретную версию отчёта, затем «Выбранный report в пакет»')

    def choose_run(self):
        directory=filedialog.askdirectory(parent=self.app.root,title='Run directory')
        if directory:self.open_report(directory)

    def open_report(self,directory,relative=None):
        self.report_generation+=1;self.directory=directory;self.current=None;self.choice.set('');self.choices=[]
        self.clear_result()
        self.identity.set('Отчёт загружается; проверка источников не выполнена')
        for text in self.texts.values():self.app.execution.set_text(text,'Загрузка / исходы неизвестны')
        self.app.show_manual('Отчёты');settings=self.app.settings
        def loaded(value):
            self.choices=value;self.combo.configure(values=[v['relative'] for v in value])
            if relative is not None:
                if relative not in [v['relative'] for v in value]:
                    self.identity.set('Exact report отсутствует: '+relative);return
                self.choice.set(relative);self.load_report()
            elif value:self.choice.set(value[0]['relative']);self.load_report()
            else:self.identity.set('Run: '+directory+' — отчёт отсутствует')
        self.task('reports',lambda:api.reports(settings,directory),loaded,self.token())

    def load_report(self):
        self.report_generation+=1;self.current=None
        self.clear_result()
        for widget in self.texts.values():self.app.execution.set_text(widget,'Загрузка выбранного отчёта; прежние данные скрыты')
        relative=self.choice.get();settings=self.app.settings;directory=self.directory
        if not relative:return
        selected=next(item for item in self.choices if item['relative']==relative)
        self.version.set(selected['version'])
        self.identity.set('Испытание: '+__import__('pathlib').Path(directory).name+' · normalization '+selected['version']+' · COMPLETE '+str(selected['complete']))
        def display(value):
            self.current=value;obj=value['receipt'];execution=obj.get('execution',{});validation=obj.get('validation',{})
            summary=f"Run: {obj.get('run',{}).get('run_id','UNKNOWN')}\\nExecution: {execution.get('status','UNKNOWN')}\\nValidation: {validation.get('status','UNKNOWN')}\\nNormalization: {obj.get('normalization',{})}\\nAdoption: {obj.get('adoption_decision')}\\nIndependent audit: {obj.get('independent_audit_verdict')}\\n{value['verification']}"
            counts=obj.get('counts',{})
            summary += '\nПоказатели (только зарегистрированные):\n' + '\n'.join(str(k)+': '+str(v) for k,v in counts.items())
            for step in obj.get('steps',[]):
                normalized=step.get('normalized',{})
                summary += '\nШаг '+str(step.get('id'))+': критерий '+str(normalized.get('status','UNKNOWN'))
                metrics=normalized.get('counts')
                summary += ('\nТесты: '+', '.join(str(k)+'='+str(v) for k,v in metrics.items())) if isinstance(metrics,dict) else '\nЧисло тестов: неизвестно / неприменимо'
            summary += '\nDuration: '+str(execution.get('duration','UNKNOWN'))
            self.render_result(obj,value['verification'])
            metrics={key:obj.get(key,'UNKNOWN: absent') for key in ('counts','execution_snapshot','steps','missing','unknown','unsupported','validation')}
            self.raw_views['Метрики и диагностика']=report_details(obj)
            self.raw_views['Markdown']=value['markdown']+('\n[УСЕЧЕНО]' if value['truncated'] else '')
            self.raw_views['JSON / источники']=json.dumps(obj,ensure_ascii=False,indent=2)
            self.show_technical()
        self.task('report-view',lambda:api.report_view(settings,directory,relative),display,self.token())

    def operate(self,operation):
        if not self.directory:return
        if operation=='recover':
            self.app.error('Recovery отключено: невозможно гарантировать выбранную target identity без расширения A3');return
        if operation=='recover' and not messagebox.askyesno('Явное recovery','Создать производный recovery report? Исходный partial сохраняется.',parent=self.app.root):return
        settings=self.app.settings;directory=self.directory;relative=self.choice.get();version=self.version.get()
        def done(value):
            self.identity.set('Испытание: '+directory+'\nПроверка источников: '+value['source_check']+'\nValidation: '+str(value['validation'].get('status','UNKNOWN'))+'; execution: '+value['execution'])
            self.app.error('A3 '+operation+' выполнен; validation/criterion отдельно',json.dumps(value,ensure_ascii=False,indent=2))
            if operation=='check' and self.current:
                self.current['verification']=value['source_check']+'; validation='+str(value['validation'])
                self.render_result(self.current['receipt'],value['source_check'])
            if operation!='check':self.open_report(directory)
        self.task('report-'+operation,lambda:api.report_operation(settings,directory,operation,version,relative),done,self.token())


def compose_filters(advanced, mode, query):
    result=dict(advanced);query=query.strip()
    if not query:return result
    if mode=='date':
        parts=query.split('..',1);result['from']=parts[0];result['to']=parts[-1]
    else:result[mode]=query
    return result
