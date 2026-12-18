"""Prove check_secret_dispositions.py accepts a sound closure and rejects broken ones.

Run from the repository root: python infra/identity/test_check_secret_dispositions.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_secret_dispositions as c  # noqa: E402
import yaml  # noqa: E402

REG = {s['name'] for s in yaml.safe_load(open(os.path.join(HERE, 'secrets.yaml'), encoding='utf-8'))['secrets']}
GOOD = {'finding': {'class': 'literal-env', 'spoke': 'plat-prod', 'where': 'dependency-track/api-0/api', 'raised': '2028-10-01'},
        'action': 'rotate', 'rotated': {'date': '2028-10-02', 'by': 'Owen Pritchard'},
        'revoked': {'date': '2028-10-02', 'how': 'the old token was revoked in Jira'}, 'moved_to': 'dtrack-jira-token',
        'verified': {'date': '2028-10-03', 'by': 'Priya Raman', 'how': 'a test ticket opened'}, 'closed': '2028-10-03'}
IDLE = {'finding': {'class': 'idle', 'spoke': 'plat-prod', 'where': 'kv-kestrel-plat-prod/old-token', 'raised': '2028-10-01'},
        'action': 'retire', 'verified': {'date': '2028-10-05', 'by': 'Priya Raman', 'how': 'no read in 90 days of audit log'},
        'closed': '2028-10-05'}


def edit(base, **kw):
    r = copy.deepcopy(base)
    for k, v in kw.items():
        r[k] = v
    return r


failed = []
for name, rec, ok in [
    ('a rotated and verified exposure', GOOD, True),
    ('a retired idle secret, verified unused', IDLE, True),
    ('an open record with only its finding', {'finding': GOOD['finding']}, True),
    ('an exposure only deleted', edit(GOOD, action='retire'), False),
    ('an exposure never revoked', edit(GOOD, revoked={}), False),
    ('a consumer moved to an unregistered secret', edit(GOOD, moved_to='handmade'), False),
    ('the rotator verifying their own work', edit(GOOD, verified={'date': '2028-10-03', 'by': 'Owen Pritchard', 'how': 'x'}), False),
    ('verification before the rotation', edit(GOOD, verified={'date': '2028-10-01', 'by': 'Priya Raman', 'how': 'x'}), False),
    ('an idle secret retired without verification', edit(IDLE, verified={}), False),
    ('a retired secret still registered', edit(IDLE, finding=dict(IDLE['finding'], where='kv-kestrel-plat-prod/dtrack-jira-token')), False),
    ('an unknown class', edit(GOOD, finding=dict(GOOD['finding'], **{'class': 'odd'})), False),
]:
    got = c.judge(rec, REG) == []
    print(f"{'ok' if got == ok else 'FAILED'}: {name}")
    if got != ok:
        failed.append(name)
if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every disposition case passed')
