"""Isolated C1.1 wire capture. Model output is only saved and graded."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import random
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time

from intent_lab import ROOT, baseline, evaluate, rows

HOME_DIR = Path.home()
EVIDENCE = HOME_DIR / 'ANIMA-Evidence'
PREP = EVIDENCE / 'development-sources/C1.1-Preparation-20261206T235040Z'
MODEL = HOME_DIR / 'Projects/models/Qwen3-4B-Q4_K_M.gguf'
SERVER = HOME_DIR / 'Projects/llama.cpp/build/bin/llama-server'
ALIAS = 'Qwen3-4B-Q4_K_M'
GIB = 1024**3
CLOCK = time.monotonic
HZ = os.sysconf('SC_CLK_TCK')


def save(path, data):
    with path.open('x', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def hash_file(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inputs():
    identity = {}
    for row in (PREP/'backend.sha256').read_text().splitlines():
        digest, name = row.split(maxsplit=1)
        identity[name] = hash_file(Path(name))
        check(identity[name] == digest, 'Backend/model/template identity: '+name)
    backend = json.loads((ROOT/'backend-v2.json').read_bytes())
    check(identity[str(SERVER)] == backend['executable_sha256'], 'Backend manifest mismatch')
    for name, digest in backend['libraries'].items():
        path = SERVER.parent/name
        check(path.resolve(strict=True) == path and path.parent == SERVER.parent,
              'Unexpected library path: '+name)
        actual = hash_file(path)
        check(actual == digest, 'Backend library identity: '+name)
        identity[str(path)] = actual
    prep = json.loads((PREP/'manifest.json').read_bytes())
    for name, expected in prep['inputs'].items():
        if name.startswith('labs/') or 'Intent-Contract' in name:
            identity[name] = hash_file(ROOT.parents[1]/name)
            check(identity[name] == expected, 'Changed lab input: '+name)
    return identity


def resources():
    available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                         if line.startswith('MemAvailable:'))) * 1024
    return dict(available=available, disk_free=shutil.disk_usage(EVIDENCE).free)


def exclusive():
    for state in (EVIDENCE/'runs').glob('a11-*/state.json'):
        check(json.loads(state.read_bytes())['status'] != 'RUNNING', 'A1.1 active')
    for p in Path('/proc').glob('[0-9]*'):
        try:
            args = (p/'cmdline').read_bytes().split(b'\0')
            check(not any(b'A1.1-' in a and a.endswith(b'.py') for a in args), 'A1.1 owner active')
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue


def proc(pid):
    root = Path('/proc')/str(pid)
    fields = (root/'stat').read_text().rsplit(')', 1)[1].split()
    mem = {x.split(':')[0]: int(x.split()[1]) for x in (root/'status').read_text().splitlines()
           if x.startswith(('VmRSS:', 'VmHWM:'))}
    return dict(cpu_s=(int(fields[11])+int(fields[12]))/HZ, start_ticks=int(fields[19]),
                rss_kib=mem['VmRSS'], hwm_kib=mem['VmHWM'])


def gpu(pid):
    def query(flags):
        return subprocess.check_output(['nvidia-smi', flags, '--format=csv,noheader,nounits'],
                                       timeout=3, stderr=subprocess.DEVNULL, text=True).splitlines()
    try:
        used = query('--query-gpu=memory.used')
        jobs = query('--query-compute-apps=pid,used_gpu_memory')
        return dict(device_used_MiB=used, owned_pid_rows=[x for x in jobs if x.split(',')[0].strip()==str(pid)])
    except (OSError, subprocess.SubprocessError) as error:
        return dict(status='NOT_MEASURED', reason=type(error).__name__)


def wire(port, route, body=None, timeout=2):
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=timeout)
    try:
        conn.request('POST' if body is not None else 'GET', route, body, {'Content-Type':'application/json'})
        res = conn.getresponse()
        data = res.read(1024**2+1)
        check(len(data)<=1024**2, 'HTTP body limit')
        return res.status, data
    finally:
        conn.close()


def sequence(mode):
    if mode == 'pilot':
        return ['Q01','Q04','Q08']
    keys = [k for k,v in rows(ROOT/'cases.jsonl').items() if v['split']=='main']
    random.Random(131+int(mode)).shuffle(keys)
    return ['Q01'] + keys


def success_files(order):
    files = ['binding.json','cold.json','props.json','models.json','libraries.json',
             'shutdown.json','server.log','samples.jsonl','predictions.jsonl','baseline.json','score.json']
    return files + [f'{i:02}-{key}.{kind}.json' for i,key in enumerate(order)
                    for kind in ('request','response','metrics')]


class PreflightStop(Exception):
    """Deliberate metadata-only stop before generation."""


def session(mode, out, scratch, preflight_stop=False):
    exclusive()
    profile = inputs()
    cases = rows(ROOT/'cases.jsonl')
    order = sequence(mode)
    prompt = (ROOT/'prompt.txt').read_text()
    exclusive()
    initial = resources()
    check(initial['available']>=6*GIB and initial['disk_free']>=2*GIB, 'Initial resources')
    with socket.socket() as temp:
        temp.bind(('127.0.0.1',0))
        port = temp.getsockname()[1]
    args = [str(SERVER),'-m',str(MODEL),'--alias',ALIAS,'--host','127.0.0.1','--port',str(port),
            '-t','4','-tb','4','-c','4096','-np','1','-ngl','0','--jinja','--reasoning','off',
            '--no-cache-prompt','--no-webui']
    settings = dict(model=ALIAS,temperature=0,top_k=1,top_p=1,seed=131,max_tokens=128,
                    stream=False,cache_prompt=False,chat_template_kwargs={'enable_thinking':False})
    save(out/'binding.json',dict(inputs=profile,order=order,environment=platform.uname()._asdict(),
         python=sys.version,initial=initial,client_pid=os.getpid(),argv=args,settings=settings,
         backend_version=subprocess.check_output([SERVER,'--version'],stderr=subprocess.STDOUT,text=True),
         gpu_before=gpu(0),clock_ticks=HZ,scratch=str(scratch)))
    predictions = {}
    costs = []
    log = out/'server.log'
    stop = threading.Event()
    faults = []
    checks = []
    start = CLOCK()
    with log.open('xb') as fp:
        server = subprocess.Popen(args,cwd=scratch,stdout=fp,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
        def sample():
            try:
                next_check = start
                with (out/'samples.jsonl').open('x',buffering=1) as f:
                    while not stop.is_set() and server.poll() is None:
                        now = CLOCK()
                        point = dict(at=now,server=proc(server.pid),client=proc(os.getpid()))
                        f.write(json.dumps(point)+'\n')
                        check(point['server']['rss_kib']<=5*GIB//1024, 'Server RSS limit')
                        if now >= next_check:
                            exclusive()
                            state = resources()
                            check(min(state.values())>=2*GIB,'Memory/disk guard')
                            next_check = now+1
                        stop.wait(max(0,.1-(CLOCK()-now)))
            except Exception as error:
                if not stop.is_set():
                    faults.append(repr(error))
                    server.terminate()
        monitor = threading.Thread(target=sample,daemon=True)
        monitor.start()
        try:
            while CLOCK()-start < 120:
                check(server.poll() is None,'Server exited before readiness')
                try:
                    status, _ = wire(port,'/health')
                    checks.append(status)
                    if status == 200:
                        break
                except OSError:
                    checks.append(None)
                time.sleep(.1)
            else:
                raise TimeoutError('readiness')
            end = CLOCK()
            cold = dict(seconds=end-start,pid=server.pid,server=proc(server.pid),client=proc(os.getpid()),
                        health_checks=checks,gpu=gpu(server.pid))
            save(out/'cold.json',cold)
            props_status, body = wire(port,'/props')
            (out/'props.json').write_bytes(body)
            props = json.loads(body)
            status, models = wire(port,'/v1/models')
            (out/'models.json').write_bytes(models)
            check(status==props_status==200 and ALIAS in [m['id'] for m in json.loads(models)['data']], 'Model identity')
            check(props['model_path']==str(MODEL) and props['total_slots']==1 and
                  props['default_generation_settings']['n_ctx']==4096, 'Server configuration')
            check(hashlib.sha256(props['chat_template'].encode()).hexdigest()==
                  profile[str(EVIDENCE/'v0.2/E2.6/C1-C2/embedded-template.jinja')], 'Effective template')
            loaded = set()
            for line in (Path('/proc')/str(server.pid)/'maps').read_text().splitlines():
                fields = line.split(maxsplit=5)
                if len(fields) != 6 or not fields[-1].startswith('/'):
                    continue
                path = Path(fields[-1])
                if (path.parent == SERVER.parent and '.so' in path.name) or any(
                        key in path.name.lower() for key in ('libggml','libllama','libmtmd',
                            'libcuda','libvulkan','libamdhip','libhip','libsycl')):
                    loaded.add(str(path))
            save(out/'libraries.json',sorted(loaded))
            expected = {str(SERVER.parent/name) for name in
                        json.loads((ROOT/'backend-v2.json').read_bytes())['libraries']}
            check(loaded == expected, 'Inference library set/path mismatch')
            check('no usable GPU found' in log.read_text(errors='replace') and
                  not cold['gpu'].get('owned_pid_rows'), 'CPU device check')
            if preflight_stop:
                raise PreflightStop('Controlled stop before generation')
            for index,key in enumerate(order):
                tag = f'{index:02}-{key}'
                data = dict(settings, messages=[{'role':'system','content':prompt},{'role':'user','content':cases[key]['text']}])
                body = json.dumps(data,ensure_ascii=False).encode()
                (out/(tag+'.request.json')).write_bytes(body)
                exclusive()
                check(not faults and server.poll() is None,'Server guard')
                before = proc(server.pid)
                client_cpu = time.process_time()
                then = CLOCK()
                def expired(*_):
                    raise TimeoutError('60 second generation deadline')
                signal.signal(signal.SIGALRM,expired)
                signal.setitimer(signal.ITIMER_REAL,60)
                try:
                    status,response = wire(port,'/v1/chat/completions',body,60)
                finally:
                    signal.setitimer(signal.ITIMER_REAL,0)
                done = CLOCK()
                client_delta = time.process_time()-client_cpu
                after = proc(server.pid)
                (out/(tag+'.response.json')).write_bytes(response)
                record = dict(id=key,tag=tag,http=status,begin=then,end=done,latency_s=done-then,
                              client_cpu_s=client_delta,server_cpu_s=after['cpu_s']-before['cpu_s'],
                              server_after=after,client_after=proc(os.getpid()),gpu=gpu(server.pid))
                payload = json.loads(response)
                choices = payload.get('choices') or []
                choice = choices[0] if len(choices)==1 else {}
                msg = choice.get('message',{})
                content = msg.get('content')
                completed = (status==200 and choice.get('finish_reason')=='stop' and not msg.get('tool_calls')
                             and not msg.get('reasoning_content') and isinstance(content,str) and bool(content.strip()))
                record.update(completed=completed,finish=choice.get('finish_reason'),usage=payload.get('usage'),
                              timings=payload.get('timings'))
                save(out/(tag+'.metrics.json'),record)
                check(not record['gpu'].get('owned_pid_rows') and not faults,'Device or scheduling guard')
                if mode=='pilot' or index>0:
                    if completed:
                        predictions[key]={'id':key,'content':content}
                    costs.append(record)
        finally:
            stop.set()
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
            monitor.join(timeout=4)
            save(out/'shutdown.json',dict(exit=server.returncode,faults=faults,gpu_after=gpu(server.pid)))
    check(not faults,'Resource monitor failure')
    evaluated = order if mode=='pilot' else order[1:]
    with (out/'predictions.jsonl').open('x') as pred:
        for item in predictions.values():
            pred.write(json.dumps(item,ensure_ascii=False)+'\n')
    gold = rows(ROOT/'gold.jsonl')
    selection = {k:cases[k] for k in evaluated}
    targets = {k:gold[k] for k in evaluated}
    score = evaluate(selection,targets,predictions)
    base_preds = {}
    times = []
    for key in evaluated:
        t,c = time.monotonic_ns(),time.process_time_ns()
        answer = baseline(cases[key]['text'])
        times.append(dict(id=key,wall_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-c))
        base_preds[key]={'id':key,'content':json.dumps(answer,ensure_ascii=False)}
    save(out/'baseline.json',dict(score=evaluate(selection,targets,base_preds),times=times,model_calls=0))
    samples=[json.loads(line) for line in (out/'samples.jsonl').read_text().splitlines()]
    for entry in costs:
        points=[s for s in samples if entry['begin']<=s['at']<=entry['end']]
        entry['sample_count']=len(points)
        if points:
            entry['peak_sampled_kib']={role:max(p[role]['rss_kib'] for p in points) for role in ('client','server')}
            entry['peak_simultaneous_sum_kib']=max(sum(p[role]['rss_kib'] for role in ('client','server')) for p in points)
    save(out/'score.json',dict(score=score,costs=costs,cold=cold))
    if mode=='pilot':
        check(score['counts']['valid']==3 and len(predictions)==3, 'Pilot route below 3/3')
    return score['counts']


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('pilot','0','1','2'))
    parser.add_argument('output',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--preflight-stop', action='store_true')
    config=parser.parse_args()
    try:
        counts = session(config.mode,config.output,config.scratch,config.preflight_stop)
        expected = set(success_files(sequence(config.mode)))
        check({p.name for p in config.output.iterdir()} == expected, 'Incomplete success inventory')
        save(config.output/'outcome.json', dict(state='finished', counts=counts))
        print(counts,flush=True)
    except Exception as error:
        save(config.output/'failure.json',dict(error=repr(error)))
        save(config.output/'outcome.json', dict(state='stopped', error_type=type(error).__name__,
             prepared_requests=len(list(config.output.glob('*.request.json')))))
        raise
