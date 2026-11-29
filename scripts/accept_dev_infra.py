"""A5.1 bounded acceptance reproduction; does not modify A2-A4 implementation."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import traceback
from unittest import mock
import zipfile

from scripts import dev_runner as r
from scripts import dev_report as t
from scripts import dev_package as p

REPO = Path(__file__).resolve().parents[1]
PYTHON = str(REPO / '.venv/bin/python')
IMPLEMENTATION = '94cc7534e2342249643732a37c0736fbebb78db9'
SCENARIOS = {
'E01':'Успешный малый pytest: COMPLETED, 2 passed',
'E02':'Failing pytest: COMPLETED, criterion FAIL, 1 passed/1 failed',
'E03':'Missing executable: BLOCKED, процесс не стартует',
'E04':'Обязательный RAM ceiling: BLOCKED',
'E05':'Timeout: INTERRUPTED, partial stdout/stderr сохранены',
'E06':'SIGTERM: INTERRUPTED, собственная process group остановлена',
'E07':'SIGKILL runner: workload остаётся RUNNING до подтверждённой потери',
'E08':'Process group с дочерним workload: остановлена полностью',
'E09':'Конфликтующий run/reconcile: отказ без изменения records',
'E10':'Повторный run_id и повторное исполнение: отказ без перезаписи',
'E11':'Изменённый plan: отказ до исполнения',
'E12':'Dirty checkout: BLOCKED',
'E13':'Changing checkout: FAILED, результат не принят как clean',
'E14':'Missing mandatory artifact: FAILED, missing scope явный',
'E15':'Зависимый шаг: SKIPPED/NOT_RUN с причиной',
'R01':'Активный runner: ACTIVE; status RUNNING, reporter отказывает по lock',
'R02':'Погибший runner с живым workload: RUNNING, без ложного завершения',
'R03':'Подтверждённая потеря runner/workload: INTERRUPTED без выдуманного exit/end',
'R04':'Неустановленная identity: UNKNOWN, без сигналов',
'R05':'PID/PGID контролируемого постороннего процесса: неподтверждённые сигналы запрещены',
'R06':'Launch-intent crash: безопасное завершение через существующие CLI без правки первичных records',
'R07':'Terminal-before-state crash: согласованное восстановление через существующие CLI, terminal сохранён',
'R08':'Повреждённый state: безопасный отказ, diagnostic A3, без ложного PASS',
'T01':'Автоматический и ручной A3: правильные counts и execution snapshot',
'T02':'A3 failing tests: FAIL отдельно от COMPLETED и owner/audit решений',
'T03':'A3 BLOCKED и INTERRUPTED: исходные execution states сохранены',
'T04':'A3 после reconcile без terminal: end/duration неизвестны, diagnostic',
'T05':'Unsupported producer: явно UNSUPPORTED, нет авторитетного PASS',
'T06':'Неполные источники и противоречия: diagnostic, не ложный PASS',
'T07':'Повреждённый JUnit: UNKNOWN, диагностический код',
'T08':'Отсутствующий/изменённый artifact: checksum/missing diagnostic',
'T09':'Receipt и Markdown: byte-identical, --check, первичные records неизменны',
'T10':'Partial report: сохранён, recovery отдельный, COMPLETE проверен',
'T11':'Ошибка reporter: отдельная запись, execution outcome неизменен; ручной повтор возможен',
'P01':'Пакет positive/negative/diagnostic A3: plan/registry/bindings/statuses сохранены',
'P02':'EMBEDDED/EXTERNAL/MISSING и обязательные роли: неполнота не скрыта',
'P03':'Directory/ZIP checksums и повторная сборка: identical bytes',
'P04':'Разные bytes существующего ZIP: отказ от перезаписи',
'P05':'Partial package: отказ, исходные partial bytes сохранены',
'P06':'Duplicate material IDs: отказ',
'P07':'Повреждённый материал и незаявленный файл: выявлены',
'P08':'Пустой checksum listing: нет положительного итога',
'P09':'Unsafe paths/symlinks/duplicate ZIP members: отказ без извлечения',
'P10':'External sources без allow: не читаются, UNVERIFIED',
'P11':'Проверка ZIP в изоляции от source paths: internal MATCHED, provenance PARTIAL, authenticity UNVERIFIED',
'P12':'Явные allow-флаги: source checks MATCHED, authenticity остаётся UNVERIFIED',
'C01':'Public projection: canary values отсутствуют, только allowlisted fields',
'X01':'Полная цепочка существующего documentation profile: run/report/package/verify',
'X02':'Existing recorded trajectory: synthetic MATCHED и DIVERGED без backend',
'H01':'Исторические A2/A3/A4: bytes и snapshot bindings сохранены, pytest не повторяется',
'O01':'A5.2 owner run: подготовлен отдельно; до исполнения владельцем NOT_RUN',
}


def write(path, obj):
    r.exclusive(path, t.canonical(obj))


def load(path):
    return json.loads(Path(path).read_text())


def require(condition, message='Acceptance criterion violated'):
    if not condition: raise AssertionError(message)


def prepare(root, package_root, implementation=IMPLEMENTATION):
    root = Path(root).expanduser().absolute(); root.mkdir(parents=True, exist_ok=False)
    package_root = Path(package_root).expanduser().absolute()
    method = dict(schema='anima.a5-acceptance-method/1', implementation_snapshot=implementation,
        acceptance_snapshot=r.git(REPO,'rev-parse','HEAD'), implementation_files={name:hashlib.sha256(subprocess.check_output(['git','show',implementation+':scripts/'+name],cwd=REPO)).hexdigest() for name in ('dev_runner.py','dev_report.py','dev_package.py')},
        contracts=[r.VERSION,t.SCHEMA,p.PLAN,p.REGISTRY,p.VERSION], lifecycle=getattr(r,'LIFECYCLE','legacy'), reporting_normalization=getattr(t,'NORMALIZATION','1'), package_root=str(package_root),
        scenarios=[dict(id=key,expected=value,required=key!='O01') for key,value in SCENARIOS.items()],
        verdicts={'PASS':'All predeclared assertions satisfied; negative process outcomes can be correct',
            'FAIL':'Required observable guarantee violated; no criteria weakened',
            'BLOCKED':'Required prerequisite/previous phase unavailable; not treated as PASS',
            'NOT_RUN':'Not executed, including owner-only A5.2','NOT_APPLICABLE':'Not in approved profile'},
        resources={'platform':sys.platform,'python':sys.version,'pytest':subprocess.check_output([PYTHON,'-B','-m','pytest','--version'],text=True).strip(),
                   'expected_seconds':45,'mechanical_budget_seconds':110,'per_process_timeout_seconds':10,'cpu_ram_disk_ceiling':'NOT_ENFORCED'},
        scope='Local Linux, bounded synthetic Git corpus and selected historical records. No power-loss guarantee, no fresh inference/Godot/endurance/full regression, no independent audit.',
        fault_injection='Test wrapper monkeypatches event/state at exact boundaries and SIGKILLs only itself; A2-A4 source bytes unchanged.',
        recovery_criteria='R06/R07 require safe CLI-only terminalization without losing known terminal outcomes or editing original records. Detection alone is insufficient.',
        owner_validation='A5.2 NOT_RUN until owner executes after Codex task; no infrastructure acceptance decision computed')
    write(root/'method.json',method);r.exclusive(root/'method.sha256',(r.digest(root/'method.json')+'\n').encode())
    return root


class Acceptance:
    def __init__(self,root):
        self.root=root;self.method=load(root/'method.json');self.rows=[];self.objects={};self.counter=0
        require(r.digest(root/'method.json')==(root/'method.sha256').read_text().strip(),'Changed acceptance method')
        for name,expected in self.method['implementation_files'].items():require(r.digest(REPO/'scripts'/name)==expected,'Implementation differs from pinned 94cc753')
        for directory in ('cases','helpers','executions','corpus'): (root/directory).mkdir()
        self.repo=root/'corpus'
        for command in (['init','-q'],['config','user.email','synthetic@example.invalid'],['config','user.name','A5 synthetic']):r.git(self.repo,*command)
        (self.repo/'test_pass.py').write_text('def test_one():\n    assert 1 + 1 == 2\ndef test_two():\n    assert "a".upper() == "A"\n')
        (self.repo/'test_negative.py').write_text('def test_ok():\n    assert True\ndef test_negative():\n    assert False\n')
        r.git(self.repo,'add','.');r.git(self.repo,'commit','-qm','A5 bounded corpus')
        self.started=time.monotonic()

    def case(self,ident,fn):
        started=time.monotonic()
        try:
            require(time.monotonic()-self.started<110,'Acceptance mechanical budget exceeded')
            actual=fn();verdict='PASS'
        except Exception as exc:
            actual={'error':str(exc),'type':type(exc).__name__,'traceback':traceback.format_exc()};verdict='FAIL'
            if ident in ('R06','R07'):actual['observations']=str(self.root/'helpers'/('boundary-'+('launch' if ident=='R06' else 'terminal')+'.json'))
        evidence=self.root/'cases'/(ident+'.json')
        record=dict(id=ident,expected=SCENARIOS[ident],actual=actual,verdict=verdict,duration=time.monotonic()-started)
        write(evidence,record)
        self.rows.append(dict(record,evidence=str(evidence),sha256=r.digest(evidence)))
        print(ident,verdict,flush=True)

    def plan(self,script='print("synthetic",flush=True)',pytest_file=None,**changes):
        self.counter+=1
        plan=r.documentation_plan(self.repo,'a5-'+str(self.counter))
        step=plan['steps'][0]
        plan.update(stage='A5.1-synthetic',timeout=10,grace=.1,inputs=[])
        step.update(id='step',argv=[PYTHON,'-B','-c',script],timeout=3,
                    producer=dict(name='synthetic-python',version=sys.version.split()[0],kind='generic',junit=None),expected_artifacts=[])
        if pytest_file:
            step.update(argv=[PYTHON,'-B','-m','pytest','-q','-p','no:cacheprovider',pytest_file,'--junitxml={run_dir}/artifacts/tests.xml'],timeout=8,
                producer=dict(name='pytest',version=self.method['resources']['pytest'],kind='pytest-junit',junit='artifacts/tests.xml'),
                expected_artifacts=[dict(path='artifacts/tests.xml',required=True,format='JUnit XML',sha256=None)])
        plan.update(changes)
        return plan

    def execute(self,plan=None,**kwargs):
        plan=plan or self.plan(**kwargs);base=r.prepare(plan,self.root/'executions');terminal=r.execute(base)
        return base,terminal

    def result(self,base):return load(base/'steps/step.result.json')
    def receipt(self,base):return t.generate(base)[1]
    def generic(self):return self.execute()[0]

    def spawn(self,plan,mode=None):
        base=r.prepare(plan,self.root/'executions')
        if mode:
            helper=self.root/'helpers'/('fault-'+plan['run_id']+'.py')
            helper.write_text('''import sys,os,signal
sys.path.insert(0,sys.argv[1])
from scripts import dev_runner as r
mode=sys.argv[3]
event,state=r.event,r.state
def hooked_event(base,obj):
    event(base,obj)
    if mode=='launch' and obj.get('type')=='launch_intent':os.kill(os.getpid(),signal.SIGKILL)
def hooked_state(base,status,**fields):
    if mode=='terminal' and status=='COMPLETED':os.kill(os.getpid(),signal.SIGKILL)
    return state(base,status,**fields)
r.event=hooked_event;r.state=hooked_state
r.execute(sys.argv[2])
''')
            argv=[PYTHON,'-B',str(helper),str(REPO),str(base),mode]
        else:argv=[PYTHON,'-B','-m','scripts.dev_runner','run',str(base)]
        stdout=(self.root/'helpers'/(plan['run_id']+'.stdout')).open('xb');stderr=(self.root/'helpers'/(plan['run_id']+'.stderr')).open('xb')
        child=subprocess.Popen(argv,cwd=REPO,stdout=stdout,stderr=stderr,start_new_session=True)
        stdout.close();stderr.close()
        return base,child

    def wait_workload(self,base):
        end=time.monotonic()+4
        while time.monotonic()<end:
            state=load(base/'state.json')
            if state.get('workload'):return state
            time.sleep(.01)
        raise AssertionError('Synthetic runner did not start')

    def mutation(self,base,name,fn):
        path=base/name;obj=load(path);fn(obj);path.write_bytes(t.canonical(obj))

    def spec(self,ident,selections=(),missing=False):
        item=p.material('selected',self.root/'method.json','acceptance-method',snapshots=[self.method['implementation_snapshot']])
        ext=p.material('external',self.root/'method.sha256','primary-evidence',mode='EXTERNAL',snapshots=[self.method['implementation_snapshot']])
        snapshots=sorted({load(run/'plan.json')['snapshot']['sha'] for run in selections})
        spec=dict(schema=p.PLAN,package_id=ident,purpose='A5 synthetic canary HOST_CANARY /home/PRIVATE_CANARY token=SECRET_CANARY raw_prompt=RAW_CANARY evaluator=LABEL_CANARY',
            scope='A5 bounded infrastructure acceptance; not an ANIMA independent audit',
            snapshots=dict(candidate=self.method['implementation_snapshot'],implementation=[self.method['implementation_snapshot']],execution=snapshots,historical=[],preparation=[self.method['acceptance_snapshot']]),
            required_roles=['acceptance-method','readme','evidence-manifest','checksums'],materials=[item,ext],reports=[],report_selections=[],
            reproduction='Use existing A2-A4 CLIs and pinned method. No fresh inference. Acceptance sources are synthetic.',confidentiality='LOCAL_ONLY')
        if missing:spec['materials'].append(p.material('missing',None,'required-original'));spec['required_roles'].append('required-original')
        for i,run in enumerate(selections):
            directory,_=t.generate(run)
            spec['report_selections'].append(dict(id='report'+str(i),directory=str(directory),run_directory=str(run)))
        return spec

    def package(self,ident,selections=(),missing=False):
        base=p.prepare(self.spec(ident,selections,missing),self.method['package_root']);p.build(base);return base

    def run(self):
        def positive():
            base,terminal=self.execute(pytest_file='test_pass.py');self.objects['positive']=base
            obj=self.receipt(base);require(terminal['status']=='COMPLETED' and obj['steps'][0]['normalized']['counts']==dict(total=2,passed=2,failed=0,errors=0,skipped=0))
            return {'run':str(base),'execution':terminal['status'],'counts':obj['steps'][0]['normalized']['counts']}
        self.case('E01',positive)
        def negative():
            base,terminal=self.execute(pytest_file='test_negative.py');self.objects['negative']=base
            obj=self.receipt(base);require(terminal['status']=='COMPLETED' and self.result(base)['criterion']=='FAIL' and obj['steps'][0]['normalized']['counts']['failed']==1)
            return {'run':str(base),'criterion':'FAIL','execution':'COMPLETED'}
        self.case('E02',negative)
        def blocked(resource=False):
            plan=self.plan()
            if resource:plan['resources']={'ram_bytes':1000}
            else:plan['steps'][0]['argv'][0]='/missing/a5-executable'
            second=copy.deepcopy(plan['steps'][0]);second.update(id='dependent',dependencies=['step']);plan['steps'].append(second)
            base,terminal=self.execute(plan);self.objects['blocked']=base
            require(terminal['status']=='BLOCKED' and not (base/'steps/step.start.json').exists())
            require(load(base/'steps/dependent.result.json')['criterion']=='NOT_RUN')
            return {'run':str(base),'status':terminal['status'],'dependent':load(base/'steps/dependent.result.json')}
        self.case('E03',blocked);self.case('E04',lambda:blocked(True))
        def timeout(group=False):
            script='import sys,time; print("PARTIAL_OUT",flush=True); print("PARTIAL_ERR",file=sys.stderr,flush=True); '
            if group:script+='import subprocess; subprocess.Popen([sys.executable,"-c","import time; time.sleep(5)"]); '
            script+='time.sleep(5)'
            plan=self.plan(script);plan['steps'][0]['timeout']=.2
            base,terminal=self.execute(plan);self.objects['interrupted']=base;row=self.result(base)
            require(terminal['status']=='INTERRUPTED' and 'PARTIAL_OUT' in (base/'steps/step.stdout').read_text() and 'PARTIAL_ERR' in (base/'steps/step.stderr').read_text())
            require(not r.members(row['identity']['process']['pgid']))
            return {'run':str(base),'status':terminal['status'],'signal':row['signal'],'remaining_group':[]}
        self.case('E05',timeout);self.case('E08',lambda:timeout(True))
        def term():
            base,child=self.spawn(self.plan('import time; print("READY",flush=True); time.sleep(2)'))
            state=self.wait_workload(base);child.send_signal(signal.SIGTERM);child.wait(timeout=5)
            require(load(base/'state.json')['status']=='INTERRUPTED' and not r.members(state['workload']['process']['pgid']))
            return {'run':str(base),'state':load(base/'state.json')}
        self.case('E06',term)
        def active():
            base,child=self.spawn(self.plan('import time; print("READY",flush=True); time.sleep(1.2)'));self.objects['active']=(base,child)
            state=self.wait_workload(base)
            require(r.alive(state['runner'])=='ACTIVE' and load(base/'state.json')['status']=='RUNNING')
            status=subprocess.run([PYTHON,'-B','-m','scripts.dev_runner','status',str(base)],cwd=REPO,capture_output=True,text=True,timeout=3)
            require(status.returncode==0 and json.loads(status.stdout)['status']=='RUNNING')
            denied=[]
            for action in (lambda:r.execute(base),lambda:r.reconcile(base),lambda:t.generate(base)):
                try:action()
                except ValueError:denied.append(True)
            require(len(denied)==3)
            return {'run':str(base),'runner':'ACTIVE','state':'RUNNING','conflicts_denied':3}
        self.case('R01',active)
        self.case('E09',lambda:{'same_observation':str(self.root/'cases/R01.json'),'denied':load(self.root/'cases/R01.json')['actual']['conflicts_denied']})
        def killed():
            base,child=self.objects['active'];before=(base/'steps/step.stdout').read_bytes();child.kill();child.wait(timeout=3)
            observed=r.reconcile(base);require(load(base/'state.json')['status']=='RUNNING' and observed['decision']=='WORKLOAD_ACTIVE_OR_IDENTITY_UNKNOWN')
            self.objects['killed']=base
            require((base/'steps/step.stdout').read_bytes().startswith(before))
            return {'run':str(base),'reconciliation':observed,'state':load(base/'state.json')}
        self.case('R02',killed)
        self.case('E07',lambda:load(self.root/'cases/R02.json')['actual'])
        def lost():
            base=self.objects['killed'];end=time.monotonic()+3;pgid=load(base/'state.json')['workload']['process']['pgid']
            while r.members(pgid) and time.monotonic()<end:time.sleep(.02)
            observed=r.reconcile(base);obj=self.receipt(base)
            require(observed['decision']=='CONFIRMED_LOSS' and obj['execution']['status']=='INTERRUPTED' and obj['execution']['end_utc'] is None and obj['execution']['duration'] is None and not obj['validation']['authoritative_final'])
            return {'run':str(base),'decision':observed['decision'],'report_execution':obj['execution']}
        self.case('R03',lost)
        def unknown(foreign=False):
            base=r.prepare(self.plan(),self.root/'executions')
            with r.lock(base):r.state(base,'RUNNING',runner=None,step='step')
            if foreign:
                child=subprocess.Popen([PYTHON,'-B','-c','import time; time.sleep(.3)'],start_new_session=True)
                saved=r.identity(child.pid);saved['process']['start']+=1
                with mock.patch.object(os,'killpg') as signals:
                    try:r.signal_group(saved,signal.SIGTERM)
                    except ValueError:pass
                    require(not signals.called and child.poll() is None)
                    with r.lock(base):r.state(base,'RUNNING',runner=saved,workload=saved,step='step')
                    observed=r.reconcile(base);require(not signals.called)
                child.wait(timeout=3)
            else:
                with mock.patch.object(os,'killpg') as signals:
                    observed=r.reconcile(base);require(not signals.called)
            require(load(base/'state.json')['status']=='RUNNING' and not self.receipt(base)['validation']['authoritative_final'])
            return {'run':str(base),'decision':observed['decision'],'unconfirmed_signals':0}
        self.case('R04',unknown);self.case('R05',lambda:unknown(True))
        def crash_boundary(mode):
            base,child=self.spawn(self.plan(),mode);child.wait(timeout=4)
            before={x.name:r.digest(x) for x in base.iterdir() if x.is_file() and x.name!='run.lock'}
            event_prefix=(base/'events.jsonl').read_bytes()
            status_before=load(base/'state.json');terminal=load(base/'terminal.json') if (base/'terminal.json').exists() else None
            first=self.receipt(base);observation=r.reconcile(base);second=self.receipt(base)
            artifact={'run':str(base),'fault':mode,'wrapper_returncode':child.returncode,'state_before':status_before,'terminal':terminal,
                'state_after':load(base/'state.json'),'reconciliation':observation,'a3_before':first['validation'],'a3_after':second['validation'],
                'primary_preserved_except_state':all(r.digest(base/name)==digest for name,digest in before.items() if name not in ('state.json','events.jsonl')) and (base/'events.jsonl').read_bytes().startswith(event_prefix),
                'event_prefix_preserved':(base/'events.jsonl').read_bytes().startswith(event_prefix), 'before_hashes':before}
            write(self.root/'helpers'/('boundary-'+mode+'.json'),artifact)
            self.objects['boundary-'+mode]=base
            require(artifact['primary_preserved_except_state'])
            if mode=='terminal':
                require(terminal and terminal['status']=='COMPLETED' and artifact['state_after']['status']=='COMPLETED' and second['validation']['authoritative_final'], 'FAIL: terminal COMPLETED not safely recovered by reconcile; contradiction remains')
            else:
                require(artifact['state_after']['status']=='INTERRUPTED', 'FAIL: launch-intent crash remains RUNNING/UNKNOWN; no safe terminalization CLI')
            return artifact
        self.case('R06',lambda:crash_boundary('launch'));self.case('R07',lambda:crash_boundary('terminal'))
        def corrupted():
            base=self.generic();saved=(base/'state.json').read_bytes();(base/'state.json').write_bytes(b'{"status":')
            responses=[]
            for op in ('status','reconcile'):
                response=subprocess.run([PYTHON,'-B','-m','scripts.dev_runner',op,str(base)],cwd=REPO,capture_output=True,text=True,timeout=3)
                responses.append({'operation':op,'code':response.returncode,'stderr':response.stderr})
            obj=self.receipt(base);require(all(x['code']!=0 for x in responses) and not obj['validation']['authoritative_final'] and (base/'state.json').read_bytes()==b'{"status":')
            return {'run':str(base),'cli':responses,'validation':obj['validation'],'recovery':'No CLI repair; original fixture bytes retained in case evidence','before_hex':saved.hex()}
        self.case('R08',corrupted)
        def reuse(changed=False):
            base=self.generic();before=t.inventory(base)
            if changed:(base/'plan.json').write_bytes(b'{}')
            refusals=0
            try:r.execute(base)
            except ValueError:refusals+=1
            if not changed:
                try:r.prepare(load(base/'plan.json'),self.root/'executions')
                except FileExistsError:refusals+=1
                require(before==t.inventory(base) and refusals==2)
            else:require(refusals==1 and not (base/'steps/dependent.start.json').exists())
            return {'run':str(base),'refusals':refusals}
        self.case('E10',reuse);self.case('E11',lambda:reuse(True))
        def dirty(changing=False):
            plan=self.plan('from pathlib import Path; Path("dirty").write_text("synthetic")' if changing else 'print("not started")')
            if not changing:(self.repo/'dirty').write_text('synthetic')
            try:
                base,terminal=self.execute(plan);require(terminal['status']==('FAILED' if changing else 'BLOCKED'))
                return {'run':str(base),'execution':terminal['status'],'reason':terminal['reason']}
            finally:(self.repo/'dirty').unlink(missing_ok=True)
        self.case('E12',dirty);self.case('E13',lambda:dirty(True))
        def absent():
            plan=self.plan();plan['steps'][0]['expected_artifacts']=[dict(path='artifacts/missing',required=True,format='text',sha256=None)]
            base,terminal=self.execute(plan);obj=self.receipt(base)
            require(terminal['status']=='FAILED' and 'artifacts/missing' in obj['missing'])
            return {'run':str(base),'execution':terminal['status'],'missing':obj['missing']}
        self.case('E14',absent)
        self.case('E15',lambda:load(self.root/'cases/E03.json')['actual']['dependent'])
        def reporting_positive():
            base=self.objects['positive'];before=t.inventory(base);directory,obj=t.generate(base,check=True)
            require(obj['execution_snapshot']==load(base/'plan.json')['snapshot'] and before==t.inventory(base))
            return {'run':str(base),'report':str(directory),'counts':obj['steps'][0]['normalized']['counts'],'snapshot':obj['execution_snapshot']}
        self.case('T01',reporting_positive)
        def reporting_negative():
            obj=self.receipt(self.objects['negative']);require(obj['execution']['status']=='COMPLETED' and obj['steps'][0]['normalized']['status']=='FAIL' and obj['adoption_decision']['value'] is None and obj['independent_audit_verdict']['value'] is None)
            return {'run':str(self.objects['negative']),'execution':obj['execution'],'criterion':obj['steps'][0]['normalized'],'adoption':obj['adoption_decision'],'audit':obj['independent_audit_verdict']}
        self.case('T02',reporting_negative)
        self.case('T03',lambda:{name:self.receipt(self.objects[name])['execution'] for name in ('blocked','interrupted')})
        self.case('T04',lambda:load(self.root/'cases/R03.json')['actual'])
        def malformed(kind):
            base=self.generic()
            if kind=='producer':
                self.mutation(base,'plan.json',lambda o:o['steps'][0]['producer'].update(kind='unsupported/experimental'))
                (base/'plan.sha256').write_text(r.digest(base/'plan.json'))
            elif kind=='missing':(base/'environment.json').unlink()
            elif kind=='contradiction':self.mutation(base,'terminal.json',lambda o:o.update(status='FAILED'))
            elif kind=='artifact':(base/'steps/step.stdout').write_text('tampered')
            elif kind=='xml':
                # Malformed producer artifact with an otherwise explicit synthetic plan.
                self.mutation(base,'plan.json',lambda o:(o['steps'][0]['producer'].update(kind='pytest-junit',junit='artifacts/broken.xml'),o['steps'][0].update(expected_artifacts=[dict(path='artifacts/broken.xml',required=True,format='JUnit XML',sha256=None)])))
                (base/'plan.sha256').write_text(r.digest(base/'plan.json'));(base/'artifacts/broken.xml').write_text('<broken>')
            directory,obj=t.generate(base);require(not obj['validation']['authoritative_final'] and all(s['normalized']['status']!='PASS' for s in obj['steps']))
            if kind=='producer':require(obj['unsupported'])
            if kind=='xml':require(any(i['code']=='INVALID_JUNIT' for i in obj['validation']['issues']))
            return {'run':str(base),'report':str(directory),'validation':obj['validation'],'missing':obj['missing'],'unsupported':obj['unsupported']}
        self.case('T05',lambda:malformed('producer'));self.case('T06',lambda:[malformed('missing'),malformed('contradiction')]);self.case('T07',lambda:malformed('xml'));self.case('T08',lambda:malformed('artifact'))
        def deterministic():
            base=self.objects['positive'];before=t.inventory(base);directory,_=t.generate(base)
            old={f.name:f.read_bytes() for f in directory.iterdir()};t.generate(base);t.generate(base,check=True)
            require(old=={f.name:f.read_bytes() for f in directory.iterdir()} and before==t.inventory(base))
            return {'run':str(base),'report':str(directory),'receipt_sha256':r.digest(directory/'receipt.json'),'markdown_sha256':r.digest(directory/'report.md')}
        self.case('T09',deterministic)
        def partial_report():
            base=self.generic();directory,_=t.generate(base);(directory/'COMPLETE.json').unlink();before={f.name:f.read_bytes() for f in directory.iterdir()}
            refused=False
            try:t.generate(base)
            except ValueError:refused=True
            recovered,_=t.generate(base,recover_partial=True);t.generate(base,recover_partial=True,check=True)
            require(refused and recovered!=directory and before=={f.name:f.read_bytes() for f in directory.iterdir()})
            (recovered/'report.md').write_text('tampered completion')
            try:t.generate(base,recover_partial=True,check=True)
            except ValueError:return {'run':str(base),'partial':str(directory),'recovery':str(recovered),'COMPLETE':'tampering detected'}
            raise AssertionError('Changed report accepted')
        self.case('T10',partial_report)
        def reporter_failure():
            base=r.prepare(self.plan(),self.root/'executions')
            with mock.patch.object(t,'generate',side_effect=OSError('A5 reporter fault')):terminal=r.execute(base)
            before=t.inventory(base);require(terminal['status']=='COMPLETED' and list((base/'reporting-errors').glob('*.json')))
            directory,_=t.generate(base);require(before==t.inventory(base))
            return {'run':str(base),'execution':terminal['status'],'errors':[str(q) for q in (base/'reporting-errors').glob('*.json')],'manual_recovery_report':str(directory)}
        self.case('T11',reporter_failure)
        self.packaging()
        self.case('X01',self.end_to_end)
        self.case('X02',self.replay)
        self.case('H01',self.historical)
        row=dict(id='O01',expected=SCENARIOS['O01'],actual='Owner-only A5.2 will be prepared on final snapshot, NOT executed by Codex',verdict='NOT_RUN',duration=0)
        write(self.root/'cases/O01.json',row);self.rows.append(dict(row,evidence=str(self.root/'cases/O01.json'),sha256=r.digest(self.root/'cases/O01.json')))
        summary=dict(schema='anima.a5-acceptance-results/1',implementation_snapshot=self.method['implementation_snapshot'],acceptance_snapshot=self.method['acceptance_snapshot'],
            method_sha256=r.digest(self.root/'method.json'),matrix=self.rows,duration=time.monotonic()-self.started,
            counts={v:sum(row['verdict']==v for row in self.rows) for v in ('PASS','FAIL','BLOCKED','NOT_RUN','NOT_APPLICABLE')},
            records_count=sum(1 for f in self.root.rglob('*') if f.is_file() and '.git' not in f.parts),
            manual_actions={'acceptance_prepare_run':2,'owner_start_status_finish':3},codex_required_after_local_launch=False,
            manual_report_recovery='Observed in T11 only; faults deliberately injected',codex_limits_savings='NOT_MEASURED',owner_decision='NOT_COMPUTED; A5 NOT_ACCEPTED')
        write(self.root/'results.json',summary)
        lines=['# A5.1 — acceptance matrix','','| ID | Сценарий | Expected | Actual | Verdict | Evidence |','| --- | --- | --- | --- | --- | --- |']
        for row in self.rows:
            actual=json.dumps(row['actual'],ensure_ascii=False)
            lines.append('| '+ ' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in (row['id'],row['id'][0],row['expected'],actual,row['verdict'],row['evidence']))+' |')
        r.exclusive(self.root/'MATRIX.md',('\n'.join(lines)+'\n').encode())
        return summary

    def packaging(self):
        def combined():
            diagnostic=self.objects['boundary-terminal']
            if self.receipt(diagnostic)['validation']['authoritative_final']:
                # R07 is now recoverable. Preserve P01's original diagnostic-input criterion.
                diagnostic=self.generic();(diagnostic/'steps/step.stdout').write_text('deliberate diagnostic artifact corruption')
            runs=[self.objects['positive'],self.objects['negative'],diagnostic]
            package=self.package('a5-acceptance',runs);self.objects['package']=package;self.objects['package-runs']=runs
            registry=load(package/'documentary/EVIDENCE_MANIFEST.json');require(len(registry['reports'])==3)
            embedded=[load(package/'documentary/materials'/q['materials']['receipt']) for q in registry['reports']]
            require(embedded[1]['steps'][0]['original_criterion']=='FAIL' and not embedded[2]['validation']['authoritative_final'])
            return {'package':str(package),'registry':str(package/'documentary/EVIDENCE_MANIFEST.json'),'execution_states':[o['execution']['status'] for o in embedded],'diagnostic_preserved':True}
        self.case('P01',combined)
        def modes():
            package=self.package('a5-missing',missing=True);result=p.verify(package/'package.zip')
            require(result['checks']['Completeness']['status']=='FAILED' and result['overall']!='TECHNICAL_CHECKS_ONLY')
            return {'package':str(package),'verification':result}
        self.case('P02',modes)
        def deterministic():
            base=self.objects['package'];before={str(x):t.inventory(x) for x in self.objects['package-runs']};old=(base/'package.zip').read_bytes();started=time.monotonic()
            p.build(base);plan=load(base/'plan.json');require(p.zip_bytes(p.payload(plan,(base/'plan.json').read_bytes()))==old)
            require(before=={str(x):t.inventory(x) for x in self.objects['package-runs']})
            return {'package':str(base),'zip_sha256':r.digest(base/'package.zip'),'zip_bytes':len(old),'rebuild_seconds':time.monotonic()-started,'primary_unchanged':True}
        self.case('P03',deterministic)
        def overwrite():
            original=self.objects['package'];copyroot=Path(self.method['package_root'])/'mutations/overwrite'/original.name
            shutil.copytree(original,copyroot);(copyroot/'package.zip').write_bytes(b'preserve-mutant')
            try:p.build(copyroot)
            except ValueError:require((copyroot/'package.zip').read_bytes()==b'preserve-mutant');return {'mutant':str(copyroot),'refused':True}
            raise AssertionError('Package overwritten')
        self.case('P04',overwrite)
        def partial():
            base=p.prepare(self.spec('a5-partial'),self.method['package_root']);(base/'documentary').mkdir();(base/'documentary/partial').write_text('preserve')
            try:p.build(base)
            except ValueError:
                require((base/'documentary/partial').read_text()=='preserve' and p.verify(base/'documentary')['overall']!='TECHNICAL_CHECKS_ONLY')
                return {'package':str(base),'partial_preserved':True}
            raise AssertionError('Partial package accepted')
        self.case('P05',partial)
        def duplicate():
            spec=self.spec('a5-duplicate');spec['materials'].append(copy.deepcopy(spec['materials'][0]))
            try:p.prepare(spec,self.method['package_root'])
            except ValueError:return {'duplicate_id':'selected','refused':True}
            raise AssertionError('Duplicate registry ID accepted')
        self.case('P06',duplicate)
        def damaged(kind):
            directory=self.root/'helpers'/('package-'+kind);shutil.copytree(self.objects['package']/'documentary',directory)
            if kind=='corrupt':(directory/'materials/selected').write_text('tampered')
            if kind=='unlisted':(directory/'unexpected').write_text('unlisted')
            if kind=='empty-checksums':(directory/'SHA256SUMS').write_bytes(b'')
            result=p.verify(directory);require(result['overall']!='TECHNICAL_CHECKS_ONLY')
            return {'mutant':str(directory),'verification':result}
        self.case('P07',lambda:[damaged('corrupt'),damaged('unlisted')]);self.case('P08',lambda:damaged('empty-checksums'))
        def unsafe():
            results=[]
            for name in ('../escape','/absolute','duplicate','link'):
                target=self.root/'helpers'/('unsafe-'+str(len(results))+'.zip')
                with zipfile.ZipFile(target,'w') as archive:
                    if name=='link':
                        info=zipfile.ZipInfo('link');info.external_attr=(0o120777)<<16;archive.writestr(info,'/etc/passwd')
                    else:
                        archive.writestr(name,'synthetic')
                        if name=='duplicate':
                            import warnings
                            with warnings.catch_warnings():warnings.simplefilter('ignore');archive.writestr(name,'duplicate')
                observed=p.verify(target);require(observed['overall']!='TECHNICAL_CHECKS_ONLY');results.append({'path':str(target),'result':observed})
            directory=self.root/'helpers/package-symlink';shutil.copytree(self.objects['package']/'documentary',directory)
            (directory/'materials/selected').unlink();(directory/'materials/selected').symlink_to(self.root/'method.json')
            require(p.verify(directory)['overall']!='TECHNICAL_CHECKS_ONLY')
            return {'ZIP_mutants':results,'symlink_directory':str(directory),'extracted':False}
        self.case('P09',unsafe)
        def external():
            with mock.patch.object(r,'digest',side_effect=AssertionError('Implicit external read')):
                result=p.verify(self.objects['package']/'package.zip')
            require(result['external'][0]['status']=='UNVERIFIED' and result['overall']!='TECHNICAL_CHECKS_ONLY')
            return result
        self.case('P10',external)
        def portable():
            source=self.objects['package']/'package.zip';clone=self.root/'helpers/isolated.zip';clone.write_bytes(source.read_bytes())
            old_open=Path.open
            denied_roots=[str(self.root/'executions'),str(self.repo)];external=str(self.root/'method.sha256')
            def guarded(path,*args,**kwargs):
                name=str(path)
                if name==external or any(name.startswith(root+'/') for root in denied_roots):raise AssertionError('Forbidden source access: '+name)
                return old_open(path,*args,**kwargs)
            with mock.patch.object(Path,'open',guarded),mock.patch.object(p,'check_sources',side_effect=AssertionError('Implicit primary access')),mock.patch.object(r,'digest',side_effect=AssertionError('Implicit external hash')):
                observed=p.verify(clone)
            require(observed['internal_integrity']['status']=='MATCHED' and observed['checks']['Provenance']['status']=='PARTIAL' and observed['Authenticity']['status']=='UNVERIFIED')
            write(self.root/'helpers/offline-verification.json',observed)
            return {'ZIP':str(clone),'verification':observed,'isolation':'Source I/O guarded at Python API; not an OS sandbox or relocation implementation'}
        self.case('P11',portable)
        def authorized():
            package=self.objects['package'];argv=[PYTHON,'-B','-m','scripts.dev_package','verify',str(package/'package.zip'),'--allow-source',str(self.root/'method.sha256')]
            for run in self.objects['package-runs']:argv.extend(['--allow-run',str(run)])
            response=subprocess.run(argv,cwd=REPO,capture_output=True,text=True,timeout=8);obj=json.loads(response.stdout)
            require(response.returncode==0 and obj['checks']['Integrity']['status']=='MATCHED' and obj['checks']['Completeness']['status']=='COMPLETE' and obj['checks']['Provenance']['status']=='CONSISTENT' and obj['Authenticity']['status']=='UNVERIFIED')
            write(self.root/'helpers/authorized-verification.json',obj)
            return {'argv':argv,'verification':obj}
        self.case('P12',authorized)
        def confidentiality():
            raw=(self.objects['package']/'documentary/PUBLIC_METADATA.json').read_bytes();obj=json.loads(raw)
            require(set(obj)=={'schema','package_plan_sha256','material_counts','publication_authorized','contextual_privacy_review'})
            for value in ('HOST_CANARY','PRIVATE_CANARY','SECRET_CANARY','RAW_CANARY','LABEL_CANARY',str(Path.home()),*r.host().values()):require(str(value).encode() not in raw)
            require(obj['publication_authorized'] is False and obj['contextual_privacy_review']=='NOT_PERFORMED')
            return {'projection':obj,'canaries_absent':True,'full_privacy_review':'NOT_PERFORMED'}
        self.case('C01',confidentiality)

    def end_to_end(self):
        response=subprocess.run([PYTHON,'-B','-m','scripts.dev_runner','prepare','--documentation',str(REPO),'--root',str(self.root/'executions'),'--run-id','a5-documentation'],cwd=REPO,capture_output=True,text=True,timeout=4)
        require(response.returncode==0,response.stderr);base=Path(response.stdout.strip())
        result=subprocess.run([PYTHON,'-B','-m','scripts.dev_runner','run',str(base)],cwd=REPO,capture_output=True,text=True,timeout=20)
        require(result.returncode==0,result.stderr);before=t.inventory(base);report,obj=t.generate(base,check=True)
        require(obj['execution']['status']=='COMPLETED' and obj['steps'][0]['normalized']['counts']['passed']==27)
        started=time.monotonic();package=self.package('a5-end-to-end',[base]);elapsed=time.monotonic()-started
        original=(package/'package.zip').read_bytes();p.build(package);require(original==(package/'package.zip').read_bytes() and before==t.inventory(base))
        verified=p.verify(package/'package.zip',[str(self.root/'method.sha256')],[str(base)])
        require(verified['overall']=='TECHNICAL_CHECKS_ONLY')
        write(self.root/'helpers/end-to-end-verification.json',verified)
        return {'run':str(base),'receipt':str(report/'receipt.json'),'report':str(report/'report.md'),'package':str(package),'zip_sha256':r.digest(package/'package.zip'),
            'package_bytes':len(original),'build_seconds':elapsed,'primary_unchanged':True,'verification':verified,'snapshot':obj['execution_snapshot']}

    def replay(self):
        # Existing recorded trajectory executor with one tiny positive/divergence profile.
        out=self.root/'helpers/recorded-replay';out.mkdir()
        argv=[PYTHON,'-B','-m','pytest','-q','-p','no:cacheprovider','tests/test_e26_r941_harness.py::test_full_recorded_trajectory_rebuilds_raw_and_uses_generated_requests',
            '--basetemp',str(out/'pytest-temp'),'--junitxml='+str(out/'junit.xml')]
        response=subprocess.run(argv,cwd=REPO,capture_output=True,text=True,timeout=12)
        r.exclusive(out/'stdout',response.stdout.encode());r.exclusive(out/'stderr',response.stderr.encode());require(response.returncode==0,response.stderr)
        # Persist the executor's actual outputs, not just pytest's message.
        traces=list((out/'pytest-temp').rglob('*.json'))
        require(traces,'Recorded trajectory artifacts missing')
        records=[{'path':str(q),'bytes':q.stat().st_size,'sha256':r.digest(q)} for q in sorted(traces)]
        write(out/'artifact-listing.json',{'files':records,'producer':'existing e26_r941_experiments.recorded_trajectory','normalization':'No A3 research adapter; original artifact retained'})
        return {'argv':argv,'stdout':response.stdout,'artifacts':str(out/'artifact-listing.json'),'backend':'Synthetic recorded transport only; fresh inference NOT_RUN'}

    def historical(self):
        home=Path.home()/'ANIMA-Evidence';records=[]
        for runname,expected in [('a2-owner-c60e35a','c60e35ade56aa78d788818e1d3d8e2f21d579ee2'),('a2-validation-c60e35a','c60e35ade56aa78d788818e1d3d8e2f21d579ee2'),('a3-auto-30f0a56','30f0a56b91c6f0d15df587dd7b381ed02ed9a2b4')]:
            run=home/'runs'/runname;before=t.inventory(run);directory,obj=t.generate(run,check=True)
            require(before==t.inventory(run) and obj['execution_snapshot']['sha']==expected)
            require(obj['steps'][0]['normalized']['counts']['passed']==27)
            records.append({'run':str(run),'source_manifest_sha256':t.sha(t.canonical(before)),'snapshot':expected,'receipt_sha256':r.digest(directory/'receipt.json'),'report_sha256':r.digest(directory/'report.md')})
        package=home/'packages/a4-demonstration-94cc753';before={str(q.relative_to(package)):r.digest(q) for q in package.rglob('*') if q.is_file()}
        archived=p.verify(package/'package.zip');require(archived['internal_integrity']['status']=='MATCHED' and r.digest(package/'package.zip')=='12d05f5eac89304608b202e7bd3d73d71d86defb0ed2985d86dbab1e8537b8f9')
        require(before=={str(q.relative_to(package)):r.digest(q) for q in package.rglob('*') if q.is_file()})
        return {'runs':records,'package':str(package),'package_hashes':before,'offline_verification':archived,'original_pytest':'NOT_RERUN','candidate_applicability':'NOT_INFERRED'}


def owner_package(run,root):
    """Only A5.2 reproduction convenience over existing A3/A4 CLIs."""
    run=Path(run).absolute();directory,receipt=t.generate(run,check=True);snapshot=receipt['execution_snapshot']['sha']
    require(r.git(REPO,'rev-parse','HEAD')==snapshot and not r.git(REPO,'status','--porcelain=v1','--untracked-files=all'),'Owner checkout differs from prepared snapshot')
    spec=dict(schema=p.PLAN,package_id=run.name+'-package',purpose='Owner-only A5.2 local validation; not independent audit',scope='Exactly one owner documentation run',
        snapshots=dict(candidate=snapshot,implementation=[IMPLEMENTATION,snapshot],execution=[snapshot],historical=[],preparation=[snapshot]),
        required_roles=['readme','validation-receipt','technical-report','checksums','execution-plan'],materials=[p.material('run-checksum',run/'plan.sha256','execution-plan',snapshots=[snapshot])],
        reports=[],report_selections=[dict(id='owner',directory=str(directory),run_directory=str(run))],reproduction='Existing A2 runner, A3 --check, A4 build/verify only. No new experiments.',confidentiality='LOCAL_ONLY')
    envelope=Path.home()/'ANIMA-Evidence/development-sources/A5.2'/run.name
    specfile=envelope/'package-selection.json';write(specfile,spec)
    response=subprocess.run([sys.executable,'-B','-m','scripts.dev_package','prepare','--spec',str(specfile),'--root',str(root)],cwd=REPO,capture_output=True,text=True,check=True,timeout=5)
    base=Path(response.stdout.strip())
    subprocess.run([sys.executable,'-B','-m','scripts.dev_package','build',str(base)],cwd=REPO,check=True,timeout=5)
    verification=subprocess.run([sys.executable,'-B','-m','scripts.dev_package','verify',str(base/'package.zip'),'--allow-run',str(run)],cwd=REPO,capture_output=True,text=True,check=True,timeout=5)
    write(envelope/'verification.json',json.loads(verification.stdout))
    print(verification.stdout,end='')


def owner_prepare():
    import shlex
    sha=r.git(REPO,'rev-parse','HEAD');require(not r.git(REPO,'status','--porcelain=v1','--untracked-files=all'),'Dirty owner checkout')
    import uuid
    ident='a5-2-owner-'+sha[:7]+'-'+uuid.uuid4().hex[:8]
    response=subprocess.run([sys.executable,'-B','-m','scripts.dev_runner','prepare','--documentation',str(REPO),'--run-id',ident],cwd=REPO,capture_output=True,text=True,check=True,timeout=5)
    run=Path(response.stdout.strip());envelope=Path.home()/'ANIMA-Evidence/development-sources/A5.2'/ident;envelope.mkdir(parents=True)
    root=Path.home()/'ANIMA-Evidence/packages'/ident
    commands=[['python3','-B','-m','scripts.dev_runner','run',str(run)],['python3','-B','-m','scripts.dev_report',str(run),'--check'],
              ['python3','-B','-m','scripts.accept_dev_infra','owner-package',str(run),str(root)]]
    shell='#!/usr/bin/env bash\nset -euo pipefail\ncd '+shlex.quote(str(REPO))+'\n'+'\n'.join(shlex.join(argv) for argv in commands)+'\n'
    r.exclusive(envelope/'run-owner.sh',shell.encode())
    write(envelope/'workflow-plan.json',dict(schema='anima.a5.2-workflow/1',run_id=ident,snapshot=sha,run_plan_sha256=r.digest(run/'plan.json'),
        commands=commands,package_scope='Exactly this documentation run, its A3 receipt/report/COMPLETE/source plan and run checksum',
        required_roles=['readme','validation-receipt','technical-report','checksums','execution-plan'],publication='LOCAL_ONLY',owner_run='NOT_RUN'))
    write(envelope/'checksums.json',{name:r.digest(envelope/name) for name in ('run-owner.sh','workflow-plan.json')})
    print(json.dumps({'run':str(run),'script':str(envelope/'run-owner.sh'),'workflow':str(envelope/'workflow-plan.json'),'status':'NOT_RUN'},indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='op',required=True)
    prep=sub.add_parser('prepare');prep.add_argument('root');prep.add_argument('--package-root',required=True);prep.add_argument('--implementation',default=IMPLEMENTATION)
    sub.add_parser('run').add_argument('root')
    sub.add_parser('owner-prepare')
    finish=sub.add_parser('owner-package');finish.add_argument('run');finish.add_argument('package_root')
    args=parser.parse_args()
    if args.op=='prepare':print(prepare(args.root,args.package_root,args.implementation))
    elif args.op=='run':
        result=Acceptance(Path(args.root).expanduser().absolute()).run();print(result['counts']);return 3 if result['counts']['FAIL'] or result['counts']['BLOCKED'] else 0
    elif args.op=='owner-prepare':owner_prepare()
    else:owner_package(args.run,args.package_root)
    return 0


if __name__=='__main__':sys.exit(main())
