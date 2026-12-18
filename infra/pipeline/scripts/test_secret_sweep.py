"""Prove the secret sweep keeps a finding's place and drops its value. ID-3.5.2.

Stages notional job logs, a ticket, and a page, then feeds normalize() a report shaped as
Gitleaks writes one, with and without --redact. The value is built at run time, so no
credential-shaped text sits in the repository.
Run from the repository root: python infra/pipeline/scripts/test_secret_sweep.py
"""
import json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import secret_sweep as sw  # noqa: E402
import yaml  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


KEPT = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'gitlab', 'secret-detection', 'surfaces.yaml'), encoding='utf-8'))['sweep']['kept_fields']
value = 'n' * 6 + 'otional' + 'Q' * 24
with tempfile.TemporaryDirectory() as root:
    where = {}
    where.update(sw.stage(root, 'job-logs', [('kestrel/mission/planner/-/jobs/4411', f'step 3\nexport TOKEN={value}\n'),
                                             ('kestrel/platform/infra/-/jobs/4412', 'nothing here\n')]))
    where.update(sw.stage(root, 'service-desk', [('KSD-218', f'Cannot sign in\nI used the password {value}')]))
    where.update(sw.stage(root, 'confluence', [('PLAT/98311', '<p>Runbook</p>')]))
    expect('each item is staged once under its surface', len(where) == 4 and all(k.split('/')[0] in ('job-logs', 'service-desk', 'confluence') for k in where))
    expect('a location with slashes becomes a safe file name', all('/' not in k.split('/', 1)[1] for k in where))
    log = next(k for k, v in where.items() if v[1].endswith('4411'))
    tkt = next(k for k, v in where.items() if v[1] == 'KSD-218')
    unredacted = [
        {'RuleID': 'generic-api-key', 'File': os.path.join(root, log), 'StartLine': 2, 'Secret': value, 'Match': f'TOKEN={value}', 'Fingerprint': f'{log}:generic-api-key:2'},
        {'RuleID': 'kestrel-bind-password', 'File': tkt, 'StartLine': 2, 'Secret': value, 'Match': f'password {value}', 'Fingerprint': f'{tkt}:kestrel-bind-password:2'},
        {'RuleID': 'generic-api-key', 'File': os.path.join(root, 'elsewhere.txt'), 'StartLine': 1, 'Secret': value, 'Match': value},
    ]
    out = sw.normalize(unredacted, where, root, KEPT)
    text = json.dumps(out)
    expect('no finding carries the value, even when Gitleaks was not told to redact', value not in text)
    expect('each finding keeps only the register\'s fields', all(list(f) == KEPT for f in out))
    expect('an absolute path maps back to its job log', any(f['surface'] == 'job-logs' and f['location'] == 'kestrel/mission/planner/-/jobs/4411' and f['line'] == 2 for f in out))
    expect('a relative path maps back to its ticket', any(f['surface'] == 'service-desk' and f['location'] == 'KSD-218' for f in out))
    expect('a file the sweep did not stage is reported, not dropped', any(f['surface'] == 'unknown' for f in out))
    expect('the fingerprint names the place, not the value', all(value not in f['fingerprint'] and f['location'] in f['fingerprint'] for f in out))
    expect('findings sort by surface and place', [f['surface'] for f in out] == sorted(f['surface'] for f in out))
    expect('an empty report gives no findings', sw.normalize([], where, root, KEPT) == [])

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('every secret sweep case held')
