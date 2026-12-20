"""Prove check_containment.py rejects broken containment dispositions.

Each case edits a parsed copy of containment.yaml, or the IRP page, in a temporary folder
outside the repository, and expects the check to fail for its own reason.
Run from the repository root: python infra/response/test_check_containment.py
"""
import json, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_containment.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'containment.yaml'), encoding='utf-8'))
IRP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()


def asset(reg, name):
    return next(a for a in reg['assets'] if a['asset'] == name)


def drop(name):
    def f(reg):
        reg['assets'] = [a for a in reg['assets'] if a['asset'] != name]
    return f


def setv(name, **kw):
    def f(reg):
        asset(reg, name).update(kw)
    return f


def no_instead(reg):
    asset(reg, 'agw-dmz-edge').pop('instead')


CASES = {
    'an unknown disposition': (setv('agw-dmz-edge', disposition='sometimes'), None, 'is not automatic, approval, or prohibited'),
    'a prohibited asset with no manual containment': (no_instead, None, 'names no manual containment'),
    'an approval asset under an action the IRP lacks': (setv('aks-plat-prod', irp_row='Quarantine anything'), None, 'one the IRP lacks'),
    'an automatic asset under an action that needs approval': (setv('confluence-plat-prod', disposition='automatic'), None, 'not unattended'),
    'an approval asset under an unattended action': (setv('aks-plat-prod', irp_row='Isolate a host outside production with Defender XDR'), None, 'needs approval under'),
    'a disposition the IRP states differently': (setv('agw-dmz-edge', disposition='approval', irp_row='Move a cloud workload into a Panorama quarantine policy'), None, 'does not list it as Approval'),
    'a mitigated finding with no entry': (drop('vm-hub-fw2'), None, 'has no entry for vm-hub-fw2'),
    'an IRP asset missing from the register': (None, ('| vm-hub-fw2 |', '| vm-hub-fw3 |'), 'in IRP Section 5 but not in the containment register'),
    'no agreement recorded': (lambda reg: reg.pop('agreed_by'), None, 'who agreed them'),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    reg_path, irp_path = os.path.join(tmp, 'containment.yaml'), os.path.join(tmp, 'irp.md')

    def run(reg, irp):
        yaml.safe_dump(reg, open(reg_path, 'w', encoding='utf-8'), sort_keys=False)
        open(irp_path, 'w', encoding='utf-8').write(irp)
        r = subprocess.run([sys.executable, CHECK, reg_path, irp_path], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    code, out = run(json.loads(json.dumps(BASE, default=str)), IRP)
    if code:
        failed.append('the register: ' + out)
    for name, (edit, irp_edit, expect) in CASES.items():
        reg, irp = json.loads(json.dumps(BASE, default=str)), IRP
        if edit:
            edit(reg)
        if irp_edit:
            assert irp.count(irp_edit[0]) == 1, name
            irp = irp.replace(*irp_edit)
        code, out = run(reg, irp)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The register passes, and {len(CASES)} broken copies are rejected')
