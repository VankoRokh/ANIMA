"""Tk shell A6.1. Все widget updates и dispatcher management — в main thread."""
from dataclasses import asdict
from pathlib import Path
import tempfile
import time
import tkinter as tk
from tkinter import filedialog, font, messagebox, ttk

from . import services
from . import settings as config
from .tasks import Dispatcher

SECTIONS = ('Обзор', 'Испытания', 'Процессы', 'История', 'Отчёты', 'Аудит', 'Настройки')
FUTURE = {
    'Испытания': 'A6.2: подготовка/открытие immutable plan и подтверждённый самостоятельный запуск.',
    'Процессы': 'A6.2: состояние из records, bounded logs и явный reconciliation. Публичный cancel API отсутствует.',
    'История': 'A6.3: история runs, фильтры и совместимость lifecycle/normalization 1 и 2.',
    'Отчёты': 'A6.3: просмотр, формирование и проверка через A3. Diagnostic receipt не означает PASS.',
    'Аудит': 'A6.4: package plan, сборка и раздельная проверка через A4. Без автоматической публикации.',
}
LABELS = {
    'repository_path': 'Репозиторий', 'evidence_root': 'Корень Evidence', 'runs_root': 'Каталог запусков',
    'workflows_root': 'Каталог заданий workflow', 'packages_root': 'Каталог пакетов', 'python_executable': 'Исполняемый Python', 'theme': 'Тема',
    'font_scale': 'Масштаб шрифта (0.75–2.0)', 'log_initial_bytes': 'Начальное чтение лога, bytes',
    'log_limit_bytes': 'Предел просмотра лога, bytes', 'page_limit': 'Записей на странице',
}


class Console:
    def __init__(self, root, *, smoke=False, settings_path=None, initial_settings=None, strict_callbacks=False):
        self.root = root
        self.strict_callbacks=strict_callbacks
        self.smoke = smoke
        root.report_callback_exception=self.callback_exception
        self.exit_code = 0
        self.closed = False
        self.revision = 0
        self.initial_defaults=initial_settings or config.defaults()
        self.settings = self.initial_defaults
        self._temporary = tempfile.TemporaryDirectory(prefix='anima-console-smoke-') if smoke else None
        self.settings_path = Path(settings_path or (Path(self._temporary.name) / 'settings.json'
                                                   if smoke else config.config_path()))
        self.dispatcher = Dispatcher()
        self.details = ''
        self.full_sha = None
        self.overview_count = 0
        self.settings_busy = False
        self.settings_warning = tk.StringVar(value='')
        self.style = ttk.Style(root)
        self.system_theme = self.style.theme_use()
        self.gui_environment = {
            'Tcl/Tk': str(root.tk.call('info', 'patchlevel')) + ' / ' + str(root.tk.call('package', 'require', 'Tk')),
            'Tk backend': str(root.tk.call('tk', 'windowingsystem')),
        }
        self.base_fonts = {name: font.nametofont(name).cget('size') for name in font.names()}
        from .visual import VisualSystem
        self.visual=VisualSystem(root)
        self.nav_override=None
        self.nav_buttons={}
        root.title('ANIMA Development Console')
        width, height = root.winfo_screenwidth(), root.winfo_screenheight()
        usable_w, usable_h = max(640, width - 40), max(480, height - 80)
        root.geometry(f'{min(1440, usable_w)}x{min(900, usable_h)}')
        root.minsize(min(760, usable_w), min(540, usable_h))
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        self.header = tk.StringVar(value='Repository: сведения ещё не получены')
        top=ttk.Frame(root,padding=8);top.grid(row=0,column=0,sticky='ew')
        ttk.Button(top,text='☰',width=3,command=self.toggle_navigation).pack(side='left')
        self.nav_choice=tk.StringVar(value='Обзор')
        combo=ttk.Combobox(top,textvariable=self.nav_choice,values=SECTIONS,state='readonly',width=12);combo.pack(side='left',padx=6)
        combo.bind('<<ComboboxSelected>>',lambda event:self.show(self.nav_choice.get()))
        ttk.Label(top,textvariable=self.header,wraplength=420).pack(side='left',fill='x',expand=True)
        body = ttk.Frame(root, padding=(8, 0))
        body.grid(row=1, column=0, sticky='nsew')
        body.rowconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        navigation = ttk.Frame(body, padding=8)
        self.navigation=navigation
        navigation.grid(row=0, column=0, sticky='ns')
        self.content = ttk.Frame(body, padding=12)
        self.content.grid(row=0, column=1, sticky='nsew')
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)
        self.views = {}
        for section in SECTIONS:
            button=ttk.Button(navigation,text=section,width=17,command=lambda name=section:self.show(name))
            button.pack(fill='x',pady=4);self.nav_buttons[section]=button
            view = ttk.Frame(self.content)
            view.grid(row=0, column=0, sticky='nsew')
            self.views[section] = view
            if section in FUTURE:
                ttk.Label(view, text=f'{section} — NOT_IMPLEMENTED', font='TkHeadingFont').pack(anchor='w', pady=12)
                ttk.Label(view, text=FUTURE[section], wraplength=650, justify='left').pack(anchor='w')
        self.manual_views={};self.workflow_hosts={};self.mode_tabs={}
        for section in ('Испытания','Процессы','История','Отчёты','Аудит'):
            host=self.views[section]
            for child in host.winfo_children():child.destroy()
            tabs=ttk.Notebook(host);tabs.pack(fill='both',expand=True);self.mode_tabs[section]=tabs
            auto=ttk.Frame(tabs);manual=ttk.Frame(tabs)
            tabs.add(auto,text='Подготовленные workflow');tabs.add(manual,text='Ручные A2 / A3 / A4')
            self.manual_views[section]=manual;self.workflow_hosts[section]=auto
        self._build_overview()
        self._build_settings()
        from .execution_views import ExecutionViews
        self.execution = ExecutionViews(self)
        from .browser_views import BrowserViews
        self.browser = BrowserViews(self)
        from .audit_views import AuditViews
        self.audit=AuditViews(self)
        from .workflow_views import WorkflowViews
        self.workflows=WorkflowViews(self)
        for name,tabs in self.mode_tabs.items():tabs.bind('<<NotebookTabChanged>>',lambda event,section=name:self.show(section) if hasattr(self,'current_section') and self.current_section==section else None)
        from .interactions import install
        install(root)
        from .widget_events import install_wheel
        install_wheel(root)
        bottom = ttk.Frame(root, padding=8)
        bottom.grid(row=2, column=0, sticky='ew')
        bottom.columnconfigure(0, weight=1)
        self.status = tk.StringVar(value='IDLE')
        ttk.Label(bottom, textvariable=self.status, wraplength=780).grid(row=0, column=0, sticky='w')
        ttk.Button(bottom, text='Подробности', command=self.show_details).grid(row=0, column=1, padx=4)
        root.bind('<Configure>',self.resize_event,add='+')
        self.show('Обзор')
        self._populate_settings()
        self._settings_task('load')
        self.after_id = root.after(50, self._pump)
        if smoke:
            self.smoke_deadline = time.monotonic() + 15
            self.smoke_id = root.after(100, self._smoke_tick)

    def _build_overview(self):
        view = self.views['Обзор']
        ttk.Label(view, text='Обзор проекта', font='TkHeadingFont').pack(anchor='w', pady=8)
        ttk.Label(view, textvariable=self.settings_warning, wraplength=650).pack(anchor='w', pady=4)
        notebook = ttk.Notebook(view); notebook.pack(fill='both', expand=True)
        dashboard_host = ttk.Frame(notebook); text_frame = ttk.Frame(notebook)
        from .browser_views import BrowserViews
        dashboard=BrowserViews.scroll_page(dashboard_host)
        notebook.add(dashboard_host, text='Состояние проекта'); notebook.add(text_frame, text='Технические данные')
        self.dashboard = {};self.overview_labels=[]
        for title in ('Repository и Git', 'Рабочая среда', 'Хранилища', 'Результаты'):
            group = ttk.LabelFrame(dashboard, text=title, padding=8); group.pack(fill='x', pady=5)
            variable = tk.StringVar(value='Сведения ещё не получены')
            self.dashboard[title] = variable
            label=ttk.Label(group, textvariable=variable, wraplength=700);label.pack(anchor='w',fill='x')
            self.overview_labels.append(label)
        ttk.Button(dashboard, text='Подготовить испытание', command=lambda:self.show('Испытания')).pack(anchor='w', pady=5)
        ttk.Button(dashboard, text='История и отчёты', command=lambda:self.show('История')).pack(anchor='w', pady=5)
        quick=ttk.Frame(dashboard);quick.pack(fill='x',pady=3)
        self.workflow_choice=tk.StringVar();self.overview_workflows={}
        self.workflow_chooser=ttk.Combobox(quick,textvariable=self.workflow_choice,state='readonly',width=30);self.workflow_chooser.pack(fill='x')
        ttk.Button(quick,text='Открыть выбранное задание и результат',command=lambda:self.open_workflow(self.overview_workflows[self.workflow_choice.get()]) if self.workflow_choice.get() in self.overview_workflows else None).pack(anchor='w')
        self.overview_text = tk.Text(text_frame, height=17, wrap='word', state='disabled', takefocus=True)
        scroll = ttk.Scrollbar(text_frame, command=self.overview_text.yview)
        self.overview_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.overview_text.pack(side='left', fill='both', expand=True)
        actions = ttk.Frame(view)
        actions.pack(fill='x', pady=8)
        ttk.Button(actions, text='Обновить', command=self.refresh).pack(side='left', padx=4)
        self.copy_button = ttk.Button(actions, text='Копировать полный SHA', command=self.copy_sha, state='disabled')
        self.copy_button.pack(side='left', padx=4)
        ttk.Label(view, text='A5 ACCEPTED_SCOPED — документированное решение владельца, '
                  'не гарантия текущего checkout. Запуск требует отдельного подтверждения immutable plan.',
                  wraplength=650).pack(anchor='w', pady=8)

    def _build_settings(self):
        panel = self.views['Настройки']
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)
        canvas = tk.Canvas(panel, highlightthickness=0, takefocus=False)
        scrollbar = ttk.Scrollbar(panel, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')
        horizontal=ttk.Scrollbar(panel,orient='horizontal',command=canvas.xview)
        horizontal.grid(row=1,column=0,sticky='ew');canvas.configure(xscrollcommand=horizontal.set)
        view = ttk.Frame(canvas)
        window = canvas.create_window(0, 0, window=view, anchor='nw')
        view.bind('<Configure>', lambda event: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda event: canvas.itemconfigure(window, width=max(event.width,view.winfo_reqwidth())))
        view.columnconfigure(1, weight=1)
        self.settings_canvas = canvas
        self.settings_form = view
        ttk.Label(view, text='Локальные настройки', font='TkHeadingFont').grid(row=0, column=0, columnspan=3, sticky='w', pady=8)
        ttk.Label(view, text=str(self.settings_path), wraplength=650).grid(row=1, column=0, columnspan=3, sticky='w', pady=6)
        self.fields = {}
        categories = [('Рабочая среда', ('repository_path','python_executable')),
                      ('Хранилища', ('evidence_root','runs_root','packages_root','workflows_root')),
                      ('Внешний вид', ('theme','font_scale')),
                      ('Ограничения отображения', ('log_initial_bytes','log_limit_bytes','page_limit'))]
        for group_row, (category, keys) in enumerate(categories, start=2):
            group=ttk.LabelFrame(view,text=category,padding=8)
            group.grid(row=group_row,column=0,columnspan=3,sticky='ew',pady=5)
            group.columnconfigure(1,weight=1)
            for row,key in enumerate(keys):
                ttk.Label(group,text=LABELS[key]).grid(row=row,column=0,sticky='w',padx=4,pady=4)
                variable=tk.StringVar();self.fields[key]=variable
                widget=(ttk.Combobox(group,textvariable=variable,state='readonly',values=('system','light','dark','graphite')+tuple(name for name in self.style.theme_names() if not name.startswith('anima-')))
                        if key=='theme' else ttk.Entry(group,textvariable=variable,width=28))
                widget.grid(row=row,column=1,sticky='ew',padx=4,pady=4)
                if key.endswith('_path') or key.endswith('_root') or key=='python_executable':
                    ttk.Button(group,text='Выбрать…',command=lambda name=key:self.choose_path(name)).grid(row=row,column=2,padx=4)
        actions = ttk.Frame(view)
        actions.grid(row=24, column=0, columnspan=3, sticky='w', pady=12)
        self.settings_buttons = []
        for text, action in (('Сохранить', 'save'), ('Перечитать', 'load'), ('Восстановить defaults', 'restore')):
            button = ttk.Button(actions, text=text, command=lambda mode=action: self._settings_task(mode))
            button.pack(side='left', padx=4)
            self.settings_buttons.append(button)
        ttk.Label(view, textvariable=self.settings_warning, wraplength=650).grid(row=26, column=0, columnspan=3, sticky='w', pady=6)
        ttk.Label(view, text='Save применяет настройки. Restore defaults сохраняет исходный файл в backup. '
                  'Выбор пути не создаёт каталоги Evidence.', wraplength=650).grid(row=25, column=0, columnspan=3, sticky='w')
        def bind_focus(parent):
            for child in parent.winfo_children():
                child.bind('<FocusIn>', lambda event: self._reveal_setting(event.widget))
                bind_focus(child)
        bind_focus(view)

    def _reveal_setting(self, widget):
        canvas = self.settings_canvas
        height = max(1, self.settings_form.winfo_height())
        y = widget.winfo_rooty() - self.settings_form.winfo_rooty()
        top, bottom = canvas.yview()
        if y < top * height or y + widget.winfo_height() > bottom * height:
            canvas.yview_moveto(max(0, y - 20) / height)

    def show(self, name):
        from .interactions import manager
        manager(self.root).close()
        self.views[name].tkraise()
        self.current_section = name
        self.nav_choice.set(name)
        for section,button in self.nav_buttons.items():button.configure(text=('▸ ' if section==name else '')+section,style='NavActive.TButton' if section==name else 'TButton')
        if hasattr(self,'workflows') and name in self.mode_tabs and self.mode_tabs[name].index('current')==0:
            self.workflows.shown(name)
            return
        if name == 'Аудит' and hasattr(self,'audit'):self.audit.refresh()
        if name == 'История' and hasattr(self, 'browser'):
            self.browser.load_history()
        if name == 'Процессы' and hasattr(self, 'execution'):
            self.execution.refresh()

    def show_manual(self,name):
        if name in self.mode_tabs:self.mode_tabs[name].select(1)
        self.show(name)

    def open_workflow(self,directory,section='Испытания'):
        self.mode_tabs[section].select(0);self.show(section);self.workflows.panels[section].open(directory)

    def resize_event(self,event):
        if event.widget!=self.root or getattr(self,'_resize_pending',False):return
        self._resize_pending=True
        def apply():
            self._resize_pending=False
            if not self.closed:self.adapt()
        self.root.after(80,apply)

    def toggle_navigation(self):
        self.nav_override=not self.navigation.winfo_ismapped();self.adapt()

    def adapt(self):
        layout=(self.root.winfo_width(),self.root.winfo_height(),self.nav_override)
        if getattr(self,'_last_layout',None)==layout:return
        self._last_layout=layout
        visible=self.nav_override if self.nav_override is not None else self.root.winfo_width()>=1050
        if visible:self.navigation.grid()
        else:self.navigation.grid_remove()
        for label in self.overview_labels:label.configure(wraplength=max(260,self.root.winfo_width()-(280 if visible else 90)))
        if hasattr(self,'workflows'):self.workflows.adapt()
        if hasattr(self,'browser'):self.browser.adapt(self.root.winfo_width())
        if hasattr(self,'audit'):self.audit.adapt(self.root.winfo_width())

    def choose_path(self, key):
        value = (filedialog.askopenfilename(parent=self.root, title='Python executable')
                 if key == 'python_executable' else filedialog.askdirectory(parent=self.root, title=LABELS[key], mustexist=True))
        if value:
            self.fields[key].set(value)

    def _populate_settings(self):
        for key, variable in self.fields.items():
            variable.set(str(getattr(self.settings, key)))

    def _form_settings(self):
        value = asdict(self.settings)
        for key, variable in self.fields.items():
            raw = variable.get()
            try:
                value[key] = float(raw) if key == 'font_scale' else int(raw) if key in (
                    'log_initial_bytes', 'log_limit_bytes', 'page_limit') else raw
            except ValueError as exc:
                raise config.SettingsError(f'{key}: неверное число.') from exc
        return config.validate(value)

    def _settings_task(self, action):
        if hasattr(self,'audit') and self.audit.active_operations:
            self.error('BUSY: дождитесь package operation перед изменением settings');return
        if self.settings_busy:
            return
        try:
            selected = self._form_settings() if action == 'save' else config.defaults()
        except config.SettingsError as exc:
            self.error(str(exc))
            return
        if action == 'restore' and not messagebox.askyesno('Restore defaults',
                'Сохранить существующий файл в backup и записать defaults?', parent=self.root):
            return

        def operation():
            if action == 'load':
                try:
                    value = config.load(self.settings_path)
                except config.SettingsError:
                    if self.settings_path.exists():
                        raise
                    value = self.initial_defaults
                return value, None
            backup = config.save(self.settings_path, selected, restore=action == 'restore')
            return selected, backup

        operation_id = self.dispatcher.submit('settings', self.revision, operation)
        if operation_id is None:
            self.status.set('IDLE: очередь занята; повторите действие позже.')
            return
        self.settings_busy = True
        for button in self.settings_buttons:
            button.state(['disabled'])
        self.status.set(f'RUNNING #{operation_id}: settings {action}')

    def _apply(self, settings):
        self.settings = settings
        self.revision += 1  # результаты предыдущего workspace больше не применимы
        self.full_sha = None
        self.copy_button.state(['disabled'])
        self.header.set('Repository: обновление после изменения settings…')
        self._populate_settings()
        self.execution.reset()
        self.browser.reset()
        self.audit.reset()
        self.workflows.reset()
        theme = settings.theme
        if theme not in ('system','light','dark','graphite') and theme not in self.style.theme_names():
            self.error(f'Theme {theme} недоступна; используется system.')
            self.settings_warning.set(f'Theme {theme} недоступна; используется system.')
            theme = 'system'
        self.visual.apply(theme)
        for name, size in self.base_fonts.items():
            font.nametofont(name).configure(size=round(size * settings.font_scale))
        self.refresh()

    @staticmethod
    def overview_data(settings):
        value=services.overview(settings)
        try:
            from .reporting import history
            value['recent']=history(settings,limit=20)['rows'][:5]
        except Exception as exc:
            value['recent_error']=str(exc)
        try:
            from .workflows import index
            value['workflow_index']=index(settings,limit=20)
        except Exception as exc:value['workflow_error']=str(exc)
        return value

    def refresh(self):
        selected = self.settings
        operation_id = self.dispatcher.submit('overview', self.revision, lambda: self.overview_data(selected))
        if operation_id is not None:
            self.status.set(f'RUNNING #{operation_id}: обзор')
        else:
            self.status.set('RUNNING: обновление уже выполняется или очередь занята.')

    def _render_overview(self, value):
        self.overview_count += 1
        git_value = value['git']
        self.dashboard['Repository и Git'].set(f'{git_value.repository}\n{git_value.branch} | {git_value.sha} | {git_value.status}' if git_value else 'UNKNOWN: ' + str(value['git_error']))
        paths = value.get('paths') or {}
        self.dashboard['Рабочая среда'].set(str(paths.get('python', {}).get('version') or 'Python недоступен') + '\nTcl/Tk: ' + self.gui_environment['Tcl/Tk'] + '; backend: ' + self.gui_environment['Tk backend'])
        self.dashboard['Хранилища'].set('\n'.join(f'{key}: {item["status"]}' for key,item in paths.items() if key != 'python'))
        self.dashboard['Результаты'].set('Последние по UTC state в первых 20 каталогах (частичная область):\n' + ('\n'.join(row['run_id']+' — '+row['status'] for row in value.get('recent',[])) or value.get('recent_error','Записей нет')))
        workflow_index=value.get('workflow_index')
        if workflow_index:
            rows=workflow_index['rows'][:5]
            self.overview_workflows={row['id']:row['directory'] for row in rows}
            self.workflow_chooser.configure(values=tuple(self.overview_workflows))
            if self.workflow_choice.get() not in self.overview_workflows:self.workflow_choice.set(rows[0]['id'] if rows else '')
            self.dashboard['Результаты'].set('Workflow: первые 20 каталогов (частичная область; сохранённые states):\n'+'\n'.join(row['id']+' — '+row['status']+' · summary '+row['summary']+' · report '+row['report']+' · package '+row['package'] for row in rows))
        elif value.get('workflow_error'):self.dashboard['Результаты'].set('Workflow index: '+value['workflow_error'])
        lines = [f'{key}: {value}' for key, value in self.gui_environment.items()]
        git = value['git']
        if git:
            self.full_sha = git.sha
            self.copy_button.state(['!disabled'])
            self.header.set(f'Repository: {git.repository}\n{git.branch} | {git.short_sha} | {git.status}')
            lines.extend((f'Repository: {git.repository}', f'Branch: {git.branch}',
                          f'HEAD: {git.sha}', f'Short SHA: {git.short_sha}', f'Checkout: {git.status}'))
        else:
            self.full_sha = None
            self.copy_button.state(['disabled'])
            self.header.set('Git: UNKNOWN — сведения получить не удалось')
            lines.append('Git: UNKNOWN\n' + str(value['git_error']))
        if value['paths']:
            for key, observed in value['paths'].items():
                lines.append(f"{key}: {observed['status']} — {observed['path']}" +
                             (f" ({observed['version']})" if observed.get('version') else ''))
        if value['paths_error']:
            lines.append('Paths/Python: UNKNOWN — ' + value['paths_error'])
        self.overview_text.configure(state='normal')
        self.overview_text.delete('1.0', 'end')
        self.overview_text.insert('1.0', '\n\n'.join(lines))
        self.overview_text.configure(state='disabled')
        errors = [value[key] for key in ('git_error', 'paths_error') if value[key]]
        if errors:
            self.error('Обзор получен с диагностикой.', '\n'.join(errors))
        else:
            self.status.set('SUCCEEDED: read-only обзор обновлён; это не test PASS.')

    def _pump(self):
        if self.closed:
            return
        results=self.dispatcher.drain(self.revision)
        for result in results:
            if self.closed:return
            if result.revision != self.revision:
                continue
            if result.key == 'settings':
                self.settings_busy = False
                for button in self.settings_buttons:
                    button.state(['!disabled'])
            if result.key.startswith('workflow:'):
                self.workflows.deliver(result)
                continue
            if result.key.startswith('audit:'):
                self.audit.deliver(result)
                continue
            if result.key.startswith('browser:'):
                self.browser.deliver(result)
                continue
            if result.key.startswith('execution:'):
                self.execution.deliver(result)
                continue
            if result.state == 'FAILED':
                self.error(f'FAILED #{result.operation_id}: {result.error}', result.details)
                if result.key == 'settings':
                    self.settings_warning.set('Settings: ERROR — ' + str(result.error)[:250] + '\nОригинал не изменён; доступны Reload и явный Restore defaults.')
                if result.key == 'settings' and self.overview_count == 0:
                    self.refresh()  # defaults in memory; corrupted original remains untouched
            elif result.key == 'settings':
                selected, backup = result.value
                self.settings_warning.set('')
                self._apply(selected)
                if backup:
                    self.details = f'Оригинальные settings сохранены: {backup}'
            elif result.key == 'overview':
                self._render_overview(result.value)
        if results and not self.closed:self.workflows.flush_reads()
        if not self.closed:self.after_id = self.root.after(50, self._pump)

    def callback_exception(self, kind, value, traceback):
        import traceback as trace
        detail=''.join(trace.format_exception(kind,value,traceback))
        print(detail,file=__import__('sys').stderr,flush=True)
        self.callback_failure=detail
        self.exit_code=1
        if hasattr(self,'status') and not self.closed:self.error('Ошибка Tk callback: '+str(value),detail)
        # Self-tests must fail immediately; an assertion must not become a timeout.
        if (self.smoke or self.strict_callbacks) and not self.closed:self.close()

    def error(self, message, details=None):
        self.status.set(message[:300])
        self.details = (details or message)[:16384]

    def show_details(self):
        dialog = tk.Toplevel(self.root)
        dialog.title('Локальные diagnostics')
        text = tk.Text(dialog, wrap='word', width=90, height=22)
        text.pack(fill='both', expand=True)
        text.insert('1.0', self.details or 'Диагностических подробностей нет. Сведения не публикуются.')
        text.configure(state='disabled')
        ttk.Button(dialog, text='Закрыть', command=dialog.destroy).pack(pady=8)

    def copy_sha(self):
        if self.full_sha:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.full_sha)
            self.status.set('SUCCEEDED: полный SHA скопирован.')

    def _smoke_tick(self):
        if self.overview_count == 1 and not getattr(self, 'smoke_refreshed', False):
            for name in SECTIONS:
                self.show(name)
                self.root.update_idletasks()
            self.show('Обзор')
            self.smoke_refreshed = True
            self.smoke_id = self.root.after(100, self._smoke_tick)
        elif self.overview_count == 1 and self.smoke_refreshed and not getattr(self,'smoke_final_refresh',False) and self.dispatcher.pending==0:
            self.smoke_final_refresh=True
            self.refresh()
            self.smoke_id=self.root.after(100,self._smoke_tick)
        elif self.overview_count >= 2:
            if len(self.views) != 7 or not self.full_sha:
                self.exit_code = 1
                print('GUI smoke: FAILED: navigation/HEAD', flush=True)
            else:
                print('GUI smoke: seven views, navigation, asynchronous Git overview, close: PASS', flush=True)
            self.close()
        elif time.monotonic() > self.smoke_deadline:
            self.exit_code = 1
            print('GUI smoke: FAILED: timeout обзора', flush=True)
            self.close()
        else:
            self.smoke_id = self.root.after(100, self._smoke_tick)

    def close(self):
        if self.closed:
            return
        if self.settings_busy and not self.smoke and not self.strict_callbacks and not messagebox.askyesno(
                'Фоновая операция', 'Настройки ещё обрабатываются. Закрыть без ожидания? '
                'Изменения могут не сохраниться.', parent=self.root):
            return
        from .interactions import manager
        manager(self.root).close()
        if hasattr(self,'audit') and self.audit.active_operations and not self.smoke and not self.strict_callbacks:
            if not self.audit.ask('Закрытие во время package operation','Возможен partial package. Закрыть без ожидания?', 'Detached packaging не гарантируется. Reopen восстановит actual records; операция не повторяется автоматически.'):return
        self.closed = True
        if hasattr(self,'workflows'):self.root.after_cancel(self.workflows.timer)
        self.dispatcher.close()  # без join и без сигналов subprocess
        self.root.after_cancel(self.after_id)
        if self.smoke and hasattr(self, 'smoke_id'):
            self.root.after_cancel(self.smoke_id)
        self.root.destroy()
        if self._temporary:
            self._temporary.cleanup()
