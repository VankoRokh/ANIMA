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
        history=app.views['История'];report=app.views['Отчёты']
        for frame in (history,report):
            for child in frame.winfo_children():child.destroy()
        bar=ttk.Frame(history);bar.pack(fill='x')
        self.filters={}
        for key,title in (('id','Run ID'),('stage','Этап'),('state','Статус'),('snapshot','SHA'),('from','С даты YYYY-MM-DD'),('to','По дату')):
            group=ttk.Frame(bar);group.pack(side='left',fill='x',expand=True)
            ttk.Label(group,text=title).pack(anchor='w');var=tk.StringVar();self.filters[key]=var
            ttk.Entry(group,textvariable=var,width=13).pack(fill='x')
        actions=ttk.Frame(history);actions.pack(fill='x',pady=8)
        for text,fn in (('Найти / обновить',self.search),('Назад',lambda:self.turn(-1)),('Далее',lambda:self.turn(1)),('Открыть отчёт',self.to_report),('Первичные результаты',self.to_process)):
            ttk.Button(actions,text=text,command=fn).pack(side='left',padx=3)
        self.scope=tk.StringVar(value='Индекс ещё не загружен')
        ttk.Label(history,textvariable=self.scope,wraplength=750).pack(anchor='w')
        frame=ttk.Frame(history);frame.pack(fill='both',expand=True)
        self.table=ttk.Treeview(frame,columns=('id','stage','state','kind','utc'),show='headings')
        for key,label in zip(('id','stage','state','kind','utc'),('Run ID','Этап','Execution','Тип записи','UTC state')):
            self.table.heading(key,text=label);self.table.column(key,width=155)
        self.table.pack(side='left',fill='both',expand=True)
        scrollbar=ttk.Scrollbar(frame,command=self.table.yview);scrollbar.pack(side='right',fill='y');self.table.configure(yscrollcommand=scrollbar.set)
        self.history_details=tk.StringVar(value='Выберите испытание; отрицательные записи не исключаются.')
        ttk.Label(history,textvariable=self.history_details,wraplength=750).pack(anchor='w')
        self.table.bind('<<TreeviewSelect>>',self.select_history)
        controls=ttk.Frame(report);controls.pack(fill='x')
        ttk.Button(controls,text='Выбрать run…',command=self.choose_run).pack(side='left')
        self.version=tk.StringVar(value='2')
        ttk.Combobox(controls,textvariable=self.version,values=('1','2'),state='readonly',width=3).pack(side='left')
        self.choice=tk.StringVar();self.combo=ttk.Combobox(controls,textvariable=self.choice,state='readonly',width=38)
        self.combo.pack(side='left',fill='x',expand=True);self.combo.bind('<<ComboboxSelected>>',lambda ev:self.load_report())
        for text,op in (('Сформировать','generate'),('Проверить источники','check'),('Восстановить partial…','recover')):
            ttk.Button(controls,text=text,command=lambda action=op:self.operate(action)).pack(side='left')
        ttk.Button(report,text='К первичным результатам',command=self.report_to_process).pack(anchor='w',pady=6)
        self.identity=tk.StringVar(value='Run не выбран')
        ttk.Label(report,textvariable=self.identity,wraplength=800).pack(anchor='w')
        notebook=ttk.Notebook(report);notebook.pack(fill='both',expand=True)
        self.texts={}
        for title in ('Результат','Метрики и диагностика','Markdown','JSON / источники'):
            frame=ttk.Frame(notebook);notebook.add(frame,text=title)
            self.texts[title]=app.execution.text(frame)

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
        self.table.delete(*self.table.get_children());self.identity.set('Settings изменились; выберите run заново')
        for text in self.texts.values():self.app.execution.set_text(text,'Сведения не загружены')

    def search(self):self.page=0;self.load_history()
    def turn(self,direction):self.page=max(0,self.page+direction);self.load_history()

    def load_history(self):
        self.generation+=1;settings=self.app.settings;filters={key:var.get() for key,var in self.filters.items()};page=self.page
        def display(value):
            self.rows=value['rows'];self.table.delete(*self.table.get_children())
            for i,row in enumerate(self.rows):self.table.insert('','end',iid=str(i),values=(row['run_id'],row['stage'],row['status'],row['kind'],row['utc']))
            self.scope.set(f"Индекс: {value['indexed']}; частичный: {value['partial']}; совпадений: {value['matched']}; страница {page+1}; ещё: {value['more']}. "+value['scope'])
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
        if directory:self.app.show('Процессы');self.app.execution.select_process(directory)
    def report_to_process(self):
        if self.directory:self.app.show('Процессы');self.app.execution.select_process(self.directory)
    def choose_run(self):
        directory=filedialog.askdirectory(parent=self.app.root,title='Run directory')
        if directory:self.open_report(directory)

    def open_report(self,directory):
        self.report_generation+=1;self.directory=directory;self.current=None;self.choice.set('');self.choices=[]
        self.identity.set('Run: '+directory+' — отчёт не проверен')
        for text in self.texts.values():self.app.execution.set_text(text,'Загрузка / исходы неизвестны')
        self.app.show('Отчёты');settings=self.app.settings
        def loaded(value):
            self.choices=value;self.combo.configure(values=[v['relative'] for v in value])
            if value:self.choice.set(value[0]['relative']);self.load_report()
            else:self.identity.set('Run: '+directory+' — отчёт отсутствует')
        self.task('reports',lambda:api.reports(settings,directory),loaded,self.token())

    def load_report(self):
        self.report_generation+=1;self.current=None
        for widget in self.texts.values():self.app.execution.set_text(widget,'Загрузка выбранного отчёта; прежние данные скрыты')
        relative=self.choice.get();settings=self.app.settings;directory=self.directory
        if not relative:return
        selected=next(item for item in self.choices if item['relative']==relative)
        self.version.set(selected['version'])
        self.identity.set('Run: '+str(directory)+'\nReport: '+relative+'; COMPLETE: '+str(selected['complete'])+'; source check: NOT_CHECKED')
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
            self.app.execution.set_text(self.texts['Результат'],summary.replace('\\n','\n'))
            metrics={key:obj.get(key,'UNKNOWN: absent') for key in ('counts','execution_snapshot','steps','missing','unknown','unsupported','validation')}
            self.app.execution.set_text(self.texts['Метрики и диагностика'],report_details(obj))
            self.app.execution.set_text(self.texts['Markdown'],value['markdown']+('\n[УСЕЧЕНО]' if value['truncated'] else ''))
            self.app.execution.set_text(self.texts['JSON / источники'],json.dumps(obj,ensure_ascii=False,indent=2))
        self.task('report-view',lambda:api.report_view(settings,directory,relative),display,self.token())

    def operate(self,operation):
        if not self.directory:return
        if operation=='recover' and not messagebox.askyesno('Явное recovery','Создать производный recovery report? Исходный partial сохраняется.',parent=self.app.root):return
        settings=self.app.settings;directory=self.directory;relative=self.choice.get();version=self.version.get()
        def done(value):
            self.identity.set('Run: '+directory+'\n'+json.dumps(value,ensure_ascii=False))
            self.app.error('A3 '+operation+' выполнен; validation/criterion отдельно',json.dumps(value,ensure_ascii=False,indent=2))
            if operation=='check' and self.current:
                widget=self.texts['Результат']
                text=widget.get('1.0','end').replace(self.current['verification'],value['source_check']+'; validation='+str(value['validation']))
                self.app.execution.set_text(widget,text)
                self.current['verification']=value['source_check']+'; validation='+str(value['validation'])
            if operation!='check':self.open_report(directory)
        self.task('report-'+operation,lambda:api.report_operation(settings,directory,operation,version,relative),done,self.token())
