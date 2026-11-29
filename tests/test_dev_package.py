"""Small synthetic A4 packages, untrusted ZIPs and immutable report bindings."""
import copy
import io
import json
from pathlib import Path
import shutil
import stat
import zipfile

import pytest

from scripts import dev_package as p
from scripts import dev_report as reporting
from scripts import dev_runner as runner
from tests.test_dev_runner import setup


@pytest.fixture
def spec(tmp_path):
    source=tmp_path/'original.txt';source.write_text('Original negative result: FAIL\n')
    candidate='1'*40
    return dict(schema=p.PLAN,package_id='synthetic',purpose='Synthetic package',scope='One selected original',
        snapshots=dict(candidate=candidate,implementation=[candidate],execution=[],historical=['2'*40],preparation=[candidate]),
        required_roles=['readme','evidence-manifest','technical-report','checksums'],
        materials=[p.material('original',source,'technical-report',snapshots=[candidate],format='historic/0.1',limitations=['No adoption decision'])],
        reports=[],report_selections=[],reproduction='No execution requested. Existing original only.',confidentiality='LOCAL_ONLY')


def built(spec,tmp_path):
    base=p.prepare(spec,tmp_path/'packages');p.build(base)
    return base


def test_correct_deterministic_package(spec,tmp_path):
    base=built(spec,tmp_path)
    archive=(base/'package.zip').read_bytes()
    assert p.build(base)==base/'package.zip'
    assert (base/'package.zip').read_bytes()==archive
    directory=p.verify(base/'documentary'); zipped=p.verify(base/'package.zip')
    assert directory==zipped
    assert zipped['checks']['Integrity']['status']=='MATCHED'
    assert zipped['checks']['Completeness']['status']=='COMPLETE'
    assert zipped['Authenticity']['status']=='UNVERIFIED'
    assert zipped['overall']=='TECHNICAL_CHECKS_ONLY'
    clone=tmp_path/'standalone.zip';clone.write_bytes(archive)
    assert p.verify(clone)==zipped
    assert zipfile.ZipFile(clone).getinfo('README.md').date_time==(1980,1,1,0,0,0)


@pytest.mark.parametrize('fault',['missing-role','missing','corrupt','manifest','unlisted','checksums','bindings','partial','size','duplicate-id'])
def test_invalid_directory(spec,tmp_path,fault):
    if fault=='missing-role':spec['required_roles'].append('previous-independent-report')
    if fault=='missing':spec['materials'].append(p.material('missing',None,'previous-independent-report'))
    base=built(spec,tmp_path);root=base/'documentary'
    if fault=='corrupt':(root/'materials/original').write_text('corrupt')
    if fault=='manifest':(root/'EVIDENCE_MANIFEST.json').unlink()
    if fault=='unlisted':(root/'unexpected').write_text('unexpected')
    if fault=='checksums':(root/'SHA256SUMS').write_text('')
    if fault=='partial':(root/'COMPLETE.json').unlink()
    if fault in ('bindings','size','duplicate-id'):
        name='SNAPSHOT_BINDINGS.json' if fault=='bindings' else 'EVIDENCE_MANIFEST.json'
        obj=json.loads((root/name).read_text())
        if fault=='bindings':obj['snapshots']['candidate']='0'*40
        if fault=='size':obj['materials'][0]['bytes']+=1
        if fault=='duplicate-id':obj['materials'].append(copy.deepcopy(obj['materials'][0]))
        (root/name).write_bytes(p.canonical(obj))
    result=p.verify(root)
    assert result['overall']=='INCOMPLETE_OR_INCONSISTENT'
    assert result['Authenticity']['status']=='UNVERIFIED'


def test_external_is_never_read_without_authorization(spec,tmp_path,monkeypatch):
    item=spec['materials'][0];item['mode']='EXTERNAL'
    base=built(spec,tmp_path)
    original=runner.digest
    def guard(path):
        if str(path)==item['source']:raise AssertionError('Unauthorized external read')
        return original(path)
    monkeypatch.setattr(runner,'digest',guard)
    result=p.verify(base/'package.zip')
    assert result['external'][0]['status']=='UNVERIFIED'
    monkeypatch.undo()
    verified=p.verify(base/'package.zip',[item['source']])
    assert verified['external'][0]['status']=='MATCHED'
    assert verified['Authenticity']['status']=='UNVERIFIED'


def test_public_projection_has_only_fixed_allowlist(spec,tmp_path):
    spec['purpose']='host=private-user /home/secret PRIVATE_LABEL TOKEN=123'
    base=built(spec,tmp_path)
    raw=(base/'documentary/PUBLIC_METADATA.json').read_text()
    assert all(s not in raw for s in ('host','/home/','TOKEN','PRIVATE_LABEL','original.txt'))
    assert set(json.loads(raw))=={'schema','package_plan_sha256','material_counts','publication_authorized','contextual_privacy_review'}


@pytest.mark.parametrize('name,mode',[('../escape',None),('/absolute',None),('duplicate',None),('link',stat.S_IFLNK)])
def test_bad_zip(spec,tmp_path,name,mode):
    base=built(spec,tmp_path);bad=tmp_path/'bad.zip'
    with zipfile.ZipFile(bad,'w') as z:
        if mode:
            info=zipfile.ZipInfo(name);info.external_attr=(mode|0o777)<<16;z.writestr(info,'/etc/passwd')
        else:
            z.writestr(name,'x')
            if name=='duplicate':
                with pytest.warns(UserWarning):z.writestr(name,'y')
    assert p.verify(bad)['overall']=='INCOMPLETE_OR_INCONSISTENT'


def test_plan_immutability_partial_and_overwrite(spec,tmp_path):
    base=built(spec,tmp_path)
    (base/'package.zip').write_bytes(b'preserve')
    with pytest.raises(ValueError,match='Existing package'):p.build(base)
    assert (base/'package.zip').read_bytes()==b'preserve'
    with pytest.raises(FileExistsError):p.prepare(spec,tmp_path/'packages')
    spec['package_id']='partial'
    new=p.prepare(spec,tmp_path/'packages');(new/'documentary').mkdir()
    with pytest.raises(ValueError,match='Partial package'):p.build(new)


def test_material_dependency_and_snapshot_validation(spec,tmp_path):
    spec['materials'][0]['dependencies']=['absent']
    with pytest.raises(ValueError):p.prepare(spec,tmp_path/'packages')
    spec['materials'][0]['dependencies']=[];spec['snapshots']['candidate']='bad'
    with pytest.raises(ValueError):p.prepare(spec,tmp_path/'packages')


def test_directory_symlink(spec,tmp_path):
    base=built(spec,tmp_path)
    (base/'documentary/materials/original').unlink()
    (base/'documentary/materials/original').symlink_to(spec['materials'][0]['source'])
    assert p.verify(base/'documentary')['overall']=='INCOMPLETE_OR_INCONSISTENT'


def test_real_a3_schema_and_multiple_snapshots(setup,spec,tmp_path):
    # Real A2/A3 record formats, synthetic processes only; negative outcome retained.
    repo,run_plan,run_root=setup
    run_plan['steps'][0]['argv']=[run_plan['steps'][0]['argv'][0],'-B','-c','raise SystemExit(1)']
    run=runner.prepare(run_plan,run_root);runner.execute(run)
    reportdir,receipt=reporting.generate(run,check=True)
    spec['snapshots']['execution']=[receipt['execution_snapshot']['sha']]
    spec['report_selections']=[dict(id='negative',directory=str(reportdir),run_directory=str(run))]
    base=built(spec,tmp_path)
    result=p.verify(base/'package.zip',allowed_runs=[str(run)])
    assert result['checks']['Provenance']['status']=='CONSISTENT'
    assert result['report_source_checks'][0]['primary_sources']=='MATCHED'
    registry=json.loads((base/'documentary/EVIDENCE_MANIFEST.json').read_text())
    receipt_id=registry['reports'][0]['materials']['receipt']
    embedded=json.loads((base/'documentary/materials'/receipt_id).read_text())
    assert embedded['execution']['status']=='COMPLETED'
    assert embedded['steps'][0]['original_criterion']=='FAIL'
    assert embedded['execution_snapshot']['sha']!=spec['snapshots']['candidate']
    assert not embedded['adoption_decision']['value']
    assert p.verify(base/'package.zip')['checks']['Provenance']['status']=='PARTIAL'


def test_partial_a3_report_not_selected(setup,spec,tmp_path):
    run=runner.prepare(setup[1],setup[2]);runner.execute(run)
    directory,_=reporting.generate(run,check=True);(directory/'COMPLETE.json').unlink()
    spec['snapshots']['execution']=[setup[1]['snapshot']['sha']]
    spec['report_selections']=[dict(id='bad',directory=str(directory),run_directory=str(run))]
    with pytest.raises(ValueError):p.prepare(spec,tmp_path/'packages')


def test_diagnostic_a3_and_unavailable_primary_sources(setup,spec,tmp_path):
    run=runner.prepare(setup[1],setup[2]);runner.execute(run)
    # Consistent A2 execution, but a diagnostic A3 receipt after an altered source log.
    (run/'steps/one.stdout').write_text('changed')
    reportdir,receipt=reporting.generate(run)
    assert not receipt['validation']['authoritative_final']
    spec['snapshots']['execution']=[receipt['execution_snapshot']['sha']]
    spec['report_selections']=[dict(id='diagnostic',directory=str(reportdir),run_directory=str(run))]
    base=built(spec,tmp_path)
    row=json.loads((base/'documentary/materials/diagnostic-receipt').read_text())
    assert row['validation']['status']=='INCONSISTENT'
    assert p.verify(base/'package.zip')['report_source_checks'][0]['primary_sources']=='UNVERIFIED'
    assert p.verify(base/'package.zip',allowed_runs=[str(run)])['report_source_checks'][0]['primary_sources']=='MATCHED'


def test_input_change_and_conflicting_build(spec,tmp_path):
    base=p.prepare(spec,tmp_path/'packages')
    Path(spec['materials'][0]['source']).write_text('changed after prepare')
    with pytest.raises(ValueError,match='Source changed'):p.build(base)
    with p.locked(base):
        with pytest.raises(ValueError,match='locked'):p.build(base)


def test_external_unavailable_and_historical_registry(spec,tmp_path):
    missing=tmp_path/'not-accessible'
    spec['materials'].append(dict(spec['materials'][0],id='external',mode='EXTERNAL',source=str(missing)))
    spec['materials'][0].update(role='historical-receipt',format='anima.audit.r95_package_receipt/0.1')
    spec['required_roles']=['historical-receipt']
    base=built(spec,tmp_path)
    result=p.verify(base/'package.zip',allowed_sources=[str(missing)])
    assert result['external'][0]['status']=='UNAVAILABLE'
    registry=json.loads((base/'documentary/EVIDENCE_MANIFEST.json').read_text())
    assert registry['materials'][0]['format']=='anima.audit.r95_package_receipt/0.1'


def test_a3_primary_mismatch_is_not_complete_proof(setup,spec,tmp_path):
    run=runner.prepare(setup[1],setup[2]);runner.execute(run)
    reportdir,receipt=reporting.generate(run,check=True)
    spec['snapshots']['execution']=[receipt['execution_snapshot']['sha']]
    spec['report_selections']=[dict(id='run',directory=str(reportdir),run_directory=str(run))]
    base=built(spec,tmp_path)
    (run/'steps/one.stdout').write_text('changed')
    result=p.verify(base/'package.zip',allowed_runs=[str(run)])
    assert result['internal_integrity']['status']=='MATCHED'
    assert result['checks']['Provenance']['status']=='FAILED'


def test_extra_file_even_if_relisted(spec,tmp_path):
    base=built(spec,tmp_path);root=base/'documentary'
    content=p.read_payload(root);content['unregistered']='secret'.encode()
    listing={k:{'bytes':len(v),'sha256':p.sha(v)} for k,v in content.items() if k not in ('COMPLETE.json','SHA256SUMS','PACKAGE_LISTING.json')}
    content['PACKAGE_LISTING.json']=p.canonical(listing)
    content['SHA256SUMS']=''.join(p.sha(v)+'  '+k+'\n' for k,v in sorted(content.items()) if k not in ('COMPLETE.json','SHA256SUMS')).encode()
    complete=json.loads(content['COMPLETE.json']);complete['files']={k:{'bytes':len(v),'sha256':p.sha(v)} for k,v in content.items() if k!='COMPLETE.json'}
    content['COMPLETE.json']=p.canonical(complete)
    archive=tmp_path/'relisted.zip';archive.write_bytes(p.zip_bytes(content))
    result=p.verify(archive)
    assert 'UNDECLARED_OR_MISSING_DOCUMENTARY_MEMBER' in result['checks']['Completeness']['findings']


def test_external_io_failure_does_not_corrupt_internal_integrity(spec,tmp_path,monkeypatch):
    spec['materials'][0]['mode']='EXTERNAL'
    base=built(spec,tmp_path)
    def denied(path):raise PermissionError('synthetic unavailable source')
    monkeypatch.setattr(runner,'digest',denied)
    result=p.verify(base/'package.zip',[spec['materials'][0]['source']])
    assert result['external'][0]['status']=='UNAVAILABLE'
    assert result['internal_integrity']['status']=='MATCHED'


def test_embedded_source_outside_boundaries_is_rejected(spec,tmp_path):
    original=Path(spec['materials'][0]['source'])
    link=tmp_path/'linked-original';link.symlink_to(original)
    spec['materials'][0]['source']=str(link)
    with pytest.raises(ValueError,match='Symlink'):p.prepare(spec,tmp_path/'packages')
