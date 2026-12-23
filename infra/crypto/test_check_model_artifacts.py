"""Prove check_model_artifacts.py rejects broken model artifact registers. AI-8.11.1.

Each case edits a copy of the files the check reads and expects the check to fail on the
rule that covers it. The real files pass.
Run from the repository root: python infra/crypto/test_check_model_artifacts.py
"""
import os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = ['infra/crypto/model-artifacts.yaml', 'infra/crypto/check_model_artifacts.py', 'infra/inventory/applications.yaml',
         'infra/transfer/paths.yaml', 'infra/crypto/keys/cmk-register.yaml', 'infra/crypto/label-encryption.yaml',
         'infra/crypto/onboard-models.yaml', 'infra/landing-zone/modules/aks/main.tf',
         'infra/ansible/roles/kvm_storage_encryption/defaults/main.yml']
REG = 'infra/crypto/model-artifacts.yaml'


def reg(edit):
    def apply(d):
        f = os.path.join(d, REG)
        c = yaml.safe_load(open(f, encoding='utf-8'))
        edit(c)
        yaml.safe_dump(c, open(f, 'w', encoding='utf-8'), sort_keys=False)
    return apply


def loc(lid, **changes):
    def edit(c):
        x = next(l for l in c['locations'] if l['id'] == lid)
        for k, v in changes.items():
            if v is None:
                x.pop(k, None)
            else:
                x[k] = v
    return reg(edit)


def text(path, old, new):
    def apply(d):
        f = os.path.join(d, path)
        t = open(f, encoding='utf-8').read()
        assert old in t, f'the case no longer matches {path}'
        open(f, 'w', encoding='utf-8').write(t.replace(old, new))
    return apply


CASES = {
    'a location of no known kind': (loc('training-zone', kind='platform-default'), '(1)'),
    'a first-party model resting nowhere': (loc('ml-prod-serving-nodes', models=None), '(1)'),
    'a third-party model neither listed nor excused': (reg(lambda c: c['not_held'].pop('embedding')), '(1)'),
    'a model the register does not know': (loc('aircraft', models=['onboard-detection', 'onboard-tracker']), '(1)'),
    'a model transfer nothing covers': (loc('edge-staging', transfers=None), '(2)'),
    'a transfer that does not exist': (loc('edge-staging', transfers=['T14', 'T99']), '(2)'),
    'a key protecting something else': (loc('training-workspace', consumer='foundation-model'), '(3)'),
    'a spoke with no node disk key': (loc('prod-spoke-nodes', spoke=['mt1-prod', 'os1-prod']), '(3)'),
    'host encryption turned off': (text('infra/landing-zone/modules/aks/main.tf', 'host_encryption_enabled      = true', 'host_encryption_enabled      = false'), '(3)'),
    'a zone key that does not exist': (loc('training-zone', zone='zone-ml-scratch'), '(3)'),
    'sealing weakened': (text('infra/crypto/onboard-models.yaml', 'AES-256-GCM', 'AES-128-CBC'), '(3)'),
    'a pending placement with nothing to confirm': (loc('registry-filestore', confirm=None), '(4)'),
    'a confirmation that says nothing': (loc('federated-updates', confirm='Check it.'), '(4)'),
}


def run(edit=None):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        if edit:
            edit(d)
        return subprocess.run([sys.executable, os.path.join(d, 'infra', 'crypto', 'check_model_artifacts.py'), d], capture_output=True, text=True, cwd=d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run()
if r.returncode:
    failures.append(f'the real register fails: {r.stdout}{r.stderr}')
for name, (edit, rule) in CASES.items():
    r = run(edit)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_model_artifacts.py passes the real register and refuses all {len(CASES)} broken copies')
