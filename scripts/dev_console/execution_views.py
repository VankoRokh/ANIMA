"""Views A6.2: все callbacks/widgets только в Tk thread."""
import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from . import execution as api


class ExecutionViews:
    def __init__(self, app):
        self.app = app
        self.selection = 0
        self.callbacks = {}
        self.selected = None
        self.rows = []
        self.offset = 0
        self.cursor = None
        self.buffer = b''
        self.log_generation = 0
        self.tail_id = None
        tests = app.views['Испытания']
        processes = app.views['Процессы']
        for frame in (tests, processes):
            for child in frame.winfo_children():
                child.destroy()
        actions = ttk.Frame(tests)
        actions.pack(fill='x')
        self.profile = tk.StringVar(value='documentation')
        ttk.Combobox(actions, textvariable=self.profile, values=('documentation',), state='readonly', width=18).pack(side='left')
        ttk.Button(actions, text='Подготовить', command=self.prepare).pack(side='left', padx=3)
        ttk.Button(actions, text='Открыть run', command=self.open_run).pack(side='left', padx=3)
        ttk.Button(actions, text='Импорт JSON', command=self.import_plan).pack(side='left', padx=3)
        self.preview = self.text(tests)
        ttk.Button(tests, text='Подтвердить и запустить…', command=self.confirm).pack(anchor='w', pady=8)
        ttk.Label(tests, text='Plan только для чтения. Импорт не запускает workload. Дорогой scope требует отдельного согласования.', wraplength=650).pack(anchor='w')
        toolbar = ttk.Frame(processes)
        toolbar.pack(fill='x')
        for title, callback in (('Обновить статус', self.refresh), ('Предыдущие', lambda: self.page(-1)), ('Следующие', lambda: self.page(1)), ('Reconcile…', self.reconcile)):
            ttk.Button(toolbar, text=title, command=callback).pack(side='left', padx=2)
        self.table = ttk.Treeview(processes, columns=('run', 'stage', 'sha', 'state', 'report'), show='headings', height=5)
        for key, title in zip(('run', 'stage', 'sha', 'state', 'report'), ('Run ID', 'Stage', 'SHA', 'Saved state', 'Reporting')):
            self.table.heading(key, text=title)
            self.table.column(key, width=135, minwidth=60, stretch=True)
        self.table.pack(fill='x')
        self.table.bind('<<TreeviewSelect>>', self.select_row)
        self.process_details = tk.StringVar(value='Saved RUNNING не означает ACTIVE. Cancel API не реализован.')
        ttk.Label(processes, textvariable=self.process_details, wraplength=650).pack(anchor='w', pady=4)
        logs = ttk.Frame(processes)
        logs.pack(fill='x')
        self.step = tk.StringVar()
        self.steps = ttk.Combobox(logs, textvariable=self.step, state='readonly', width=18)
        self.steps.pack(side='left')
        self.stream = tk.StringVar(value='stdout')
        chooser = ttk.Combobox(logs, textvariable=self.stream, values=('stdout', 'stderr'), state='readonly', width=9)
        chooser.pack(side='left')
        for widget in (self.steps, chooser):
            widget.bind('<<ComboboxSelected>>', lambda event: self.reset_logs())
        ttk.Button(logs, text='Обновить лог', command=self.read_log).pack(side='left')
        self.live = tk.BooleanVar(value=False)
        ttk.Checkbutton(logs, text='Live tail', variable=self.live, command=self.schedule_tail).pack(side='left')
        self.pause = tk.BooleanVar(value=False)
        ttk.Checkbutton(logs, text='Pause', variable=self.pause).pack(side='left')
        ttk.Button(logs, text='Копировать', command=self.copy_log).pack(side='left')
        self.log_status = tk.StringVar(value='Лог не выбран; чтение ограничено settings.')
        ttk.Label(processes, textvariable=self.log_status, wraplength=650).pack(anchor='w')
        self.log_text = self.text(processes, height=9)

    def text(self, parent, height=18):
        frame = ttk.Frame(parent)
        frame.pack(fill='both', expand=True)
        text = tk.Text(frame, height=height, wrap='word', state='disabled')
        scroll = ttk.Scrollbar(frame, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        text.pack(side='left', fill='both', expand=True)
        return text

    def set_text(self, widget, value):
        widget.configure(state='normal')
        widget.delete('1.0', 'end')
        widget.insert('1.0', value)
        widget.configure(state='disabled')

    def task(self, key, function, callback, selection=None):
        op = self.app.dispatcher.submit('execution:' + key, self.app.revision, function)
        if op is None:
            self.app.status.set('BUSY: операция уже выполняется; автоматического retry нет.')
            return
        self.callbacks[op] = (callback, selection)
        self.app.status.set(f'RUNNING #{op}: {key}')

    def deliver(self, result):
        callback, selection = self.callbacks.pop(result.operation_id, (None, None))
        if callback is None or selection is not None and selection != self.selection:
            return
        if result.state == 'FAILED':
            self.app.error(f'FAILED: {result.error}', result.details)
        else:
            self.app.status.set(f'SUCCEEDED #{result.operation_id}: операция; не test PASS')
            callback(result.value)

    def reset(self):
        self.selection += 1
        self.selected = None
        self.callbacks.clear()
        self.rows = []
        self.table.delete(*self.table.get_children())
        self.set_text(self.preview, 'Настройки изменились; выберите run заново.')
        self.reset_logs(read=False)

    def prepare(self, source=None):
        settings = self.app.settings
        self.selection += 1
        self.selected = None
        selection = self.selection
        self.task('prepare', lambda: api.prepare(settings, source), self.show_plan, selection)

    def import_plan(self):
        source = filedialog.askopenfilename(parent=self.app.root, title='Импорт JSON через A2 prepare', filetypes=[('JSON', '*.json')])
        if source:
            self.prepare(source)

    def open_run(self):
        directory = filedialog.askdirectory(parent=self.app.root, title='Зарегистрированный run в выбранном runs root')
        if directory:
            self.open(directory)

    def open(self, directory):
        self.selection += 1
        self.selected = None
        settings = self.app.settings
        self.set_text(self.preview, 'Загрузка/проверка plan… Предыдущее подтверждение недействительно.')
        self.task('preview', lambda: api.preview(settings, directory), self.show_plan, self.selection)

    def show_plan(self, value):
        self.selected = value
        self.set_text(self.preview, json.dumps(value, ensure_ascii=False, indent=2))
        self.steps.configure(values=[step['id'] for step in value['plan']['steps']])
        self.step.set(value['plan']['steps'][0]['id'])
        self.reset_logs(read=False)

    def confirm(self):
        if self.selected is None:
            self.app.error('Сначала откройте/подготовьте plan.')
            return
        settings, revision, selected = self.app.settings, self.app.revision, self.selected
        selection = self.selection
        def approved(token):
            if messagebox.askyesno('Подтверждение конкретного immutable plan',
                    f'Запустить {token.directory}?\nSHA-256: {token.checksum}\nSettings revision: {revision}\n'
                    'Проверьте полный argv/scope в preview. Произвольный plan — доверенная программа, не sandbox. '
                    'Дорогой scope должен быть отдельно согласован.', parent=self.app.root):
                if self.selection != selection or self.app.revision != revision:
                    self.app.error('Подтверждение устарело.')
                    return
                self.task('launch', lambda: api.launch(settings, token, revision),
                          lambda result: self.app.error('DISPATCHED_NOT_ACCEPTED: обновите status; backend acceptance ещё не подтверждён.', json.dumps(result, ensure_ascii=False)), selection)
        self.task('confirm', lambda: api.confirm(settings, selected, revision), approved, selection)

    def refresh(self):
        settings, offset = self.app.settings, self.offset
        def display(value):
            if offset != self.offset:
                return
            self.rows, more = value
            self.table.delete(*self.table.get_children())
            for index, row in enumerate(self.rows):
                self.table.insert('', 'end', iid=str(index), values=(row['run_id'], row['stage'], row['sha'][:12], row['status'], row['reporting']))
            self.process_details.set(f'Страница offset={offset}; ещё записи: {more}. RUNNING: живость не проверена. Выберите строку для diagnostics/UTC/duration.')
        self.task('runs', lambda: api.list_runs(settings, offset), display)

    def page(self, direction):
        self.offset = max(0, self.offset + direction * self.app.settings.page_limit)
        self.refresh()

    def select_row(self, event=None):
        selected = self.table.selection()
        if not selected:
            return
        row = self.rows[int(selected[0])]
        self.process_details.set(json.dumps(row, ensure_ascii=False)[:8192])
        self.open(row['directory'])

    def reconcile(self):
        if self.selected and messagebox.askyesno('Reconciliation', 'Явно выполнить A2 reconcile? Может обновить state по контракту runner.', parent=self.app.root):
            settings, directory = self.app.settings, self.selected['directory']
            self.task('reconcile', lambda: api.reconcile(settings, directory), lambda result: (self.app.error('Reconciliation observation', json.dumps(result, ensure_ascii=False)), self.refresh()))

    def reset_logs(self, read=True):
        self.log_generation += 1
        self.cursor = None
        self.buffer = b''
        self.set_text(self.log_text, '')
        if read:
            self.read_log()

    def read_log(self):
        if not self.selected or not self.step.get() or self.pause.get():
            return
        settings, directory = self.app.settings, self.selected['directory']
        step, stream, cursor = self.step.get(), self.stream.get(), self.cursor
        generation = self.log_generation
        def display(value):
            if generation != self.log_generation or self.pause.get():
                return
            self.cursor = value['cursor']
            self.buffer = ((b'' if value['reset'] else self.buffer) + value['data'])[-settings.log_limit_bytes:]
            self.set_text(self.log_text, self.buffer.decode('utf-8', errors='replace'))
            self.log_status.set(f'{step}.{stream}: bounded view; УСЕЧЕНИЕ/окно bytes <= {settings.log_limit_bytes}; offset {self.cursor["offset"]}. Полнота не проверена.')
        self.task('log', lambda: api.log_chunk(settings, directory, step, stream, cursor), display, self.selection)

    def schedule_tail(self):
        if self.tail_id:
            self.app.root.after_cancel(self.tail_id)
            self.tail_id = None
        if self.live.get() and not self.app.closed:
            def tick():
                self.tail_id = None
                if self.app.current_section == 'Процессы':
                    self.read_log()
                self.schedule_tail()
            self.tail_id = self.app.root.after(1000, tick)

    def copy_log(self):
        self.app.root.clipboard_clear()
        self.app.root.clipboard_append(self.buffer.decode('utf-8', errors='replace'))
