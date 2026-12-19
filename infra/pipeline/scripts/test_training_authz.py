"""Tests for training_authz.py, the training platform's authorization matrix. AI-4.10.2.

Run from the repository root: python infra/pipeline/scripts/test_training_authz.py
"""
import json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import training_authz as ta  # noqa: E402

API = yaml.safe_load(open(ta.REG, encoding='utf-8'))['api_tests']
failed = []


def expect(label, ok, detail=''):
    print(('passed: ' if ok else 'FAILED: ') + label, '' if ok else detail)
    if not ok:
        failed.append(label)


cases = ta.matrix(API)
ids = {c['id'] for c in cases}
expect('every operation runs as each caller', all(f"{op['id']}:{c['id']}" in ids for op in API['operations'] for c in API['callers']))
expect('a substitution runs only where the operation takes that reference',
       'job-submit:owner:snapshot' in ids and 'model-register:owner:model' in ids and 'job-read:owner:model' not in ids)
expect('substitutions run as the owner', all(c['caller'] == 'owner' for c in cases if c['substitution']))


def sound():
    out = {}
    for c in cases:
        out[c['id']] = 200 if c['expect'] == 'allow' else c['expect'][0]
    return out


expect('a platform that refuses every case passes', ta.judge(cases, sound()) == [])
broken = {
    'an unauthenticated caller reading run metadata': ('job-read:unauthenticated', 200, 'permitted'),
    'a submission mounting another run\'s snapshot': ('job-submit:owner:snapshot', 201, 'permitted'),
    'an outside identity registering a model': ('model-register:outside-team', 200, 'permitted'),
    'an owner refused, which proves nothing': ('job-read:owner', 403, 'proves nothing'),
    'a refusal with an unexpected status': ('data-read:outside-team', 500, 'outside the expected'),
}
for label, (case, status, why) in broken.items():
    res = sound()
    res[case] = status
    f = ta.judge(cases, res)
    expect(label, any(x['case'] == case and why in x['problem'] for x in f), f)
res = sound()
res.pop('job-submit:unauthenticated')
expect('a case left unrun is a finding', any(x['problem'] == 'not run' for x in ta.judge(cases, res)))

tmp = tempfile.mkdtemp()
try:
    m, r, o = (os.path.join(tmp, n) for n in ('matrix.json', 'results.json', 'findings.json'))
    script = os.path.join(HERE, 'training_authz.py')
    expect('matrix writes the cases', subprocess.run([sys.executable, script, 'matrix', m]).returncode == 0 and len(json.load(open(m))) == len(cases))
    json.dump(sound(), open(r, 'w', encoding='utf-8'))
    expect('judge exits 0 when every refusal holds', subprocess.run([sys.executable, script, 'judge', m, r, o], capture_output=True).returncode == 0)
    bad = sound()
    bad['job-read:outside-team'] = 200
    json.dump(bad, open(r, 'w', encoding='utf-8'))
    expect('judge exits 1 on a permitted case, which Splunk raises',
           subprocess.run([sys.executable, script, 'judge', m, r, o], capture_output=True).returncode == 1 and json.load(open(o)))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} authorization matrix cases failed')
print('the authorization matrix covers every caller and substitution, and every permitted case is a finding')
