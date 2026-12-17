"""Test end_sessions.py against a fake Azure Resource Manager. NE-2.7.8.

Run from the repository root: python infra/network/test_end_sessions.py
"""
import contextlib, io, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import end_sessions as es

SESSIONS = {
    'platform': [('avd-plat-01', '3', 'ana.silva@kestrel.mil'), ('avd-plat-02', '7', 'bo.lindqvist@kestrel.mil')],
    'vendor': [('avd-vend-01', '2', 'ana.silva@kestrel.mil')],
}
HOSTS = {'developer': ['avd-deve-01', 'avd-deve-02']}


class Fake:
    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def __call__(self, method, url, body=None):
        self.calls.append((method, url, body))
        pool = url.split('hostPools/hp-kestrel-')[1].split('/')[0]
        if method == 'GET' and '/userSessions?' in url:
            return {'value': [{'name': f'hp-kestrel-{pool}/{h}/{i}', 'properties': {'userPrincipalName': u}}
                              for h, i, u in SESSIONS.get(pool, []) + [(h, '1', 'dev@kestrel.mil') for h in HOSTS.get(pool, [])]]}
        if method == 'GET' and '/sessionHosts?' in url:
            return {'value': [{'name': f'hp-kestrel-{pool}/{h}'} for h in HOSTS.get(pool, [])]}
        if self.fail:
            raise RuntimeError('Forbidden')
        return {}


def run(argv, fake):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            return es.main(argv, call=fake)
        except SystemExit as e:
            return e.code


failures = []
with tempfile.TemporaryDirectory() as d:
    rec = os.path.join(d, 'r.json')

    f = Fake()
    code = run(['--user', 'ana.silva@kestrel.mil', '--incident', 'INC-2028-0042', '--record', rec], f)
    writes = [c for c in f.calls if c[0] != 'GET']
    steps = json.load(open(rec, encoding='utf-8'))['steps']
    if code or writes or len(steps) != 2 or any(s['result'] != 'planned' for s in steps):
        failures.append('a dry run must plan the two sessions and change nothing')

    f = Fake()
    code = run(['--user', 'ana.silva@kestrel.mil', '--incident', 'INC-2028-0042', '--execute', '--record', rec], f)
    deletes = [c[1] for c in f.calls if c[0] == 'DELETE']
    if code or len(deletes) != 2 or not all('force=true' in u for u in deletes) or any('avd-plat-02' in u for u in deletes):
        failures.append("a user run must force a log off of each of that user's sessions in every pool, and only theirs")

    f = Fake()
    code = run(['--pool', 'developer', '--incident', 'INC-2028-0042', '--execute', '--record', rec], f)
    order = [c[0] for c in f.calls if c[0] != 'GET']
    patches = [c[2] for c in f.calls if c[0] == 'PATCH']
    if code or order != ['PATCH', 'PATCH', 'DELETE', 'DELETE'] or any(p['properties']['allowNewSession'] for p in patches):
        failures.append("a pool run must drain every host before it logs anyone off")

    f = Fake()
    code = run(['--pool', 'developer', '--reopen', '--incident', 'INC-2028-0042', '--execute'], f)
    if code or [c[0] for c in f.calls if c[0] != 'GET'] != ['PATCH', 'PATCH'] or not all(c[2]['properties']['allowNewSession'] for c in f.calls if c[0] == 'PATCH'):
        failures.append('reopening a pool must only let its hosts take sessions again')

    f = Fake(fail=True)
    code = run(['--user', 'ana.silva@kestrel.mil', '--incident', 'INC-2028-0042', '--execute', '--record', rec], f)
    if code != 1 or not all(s['result'].startswith('failed') for s in json.load(open(rec, encoding='utf-8'))['steps']):
        failures.append('a refused call must be recorded and fail the run')

    for name, argv in {'no incident record': ['--user', 'a@kestrel.mil', '--incident', 'urgent'],
                       'reopen without a pool': ['--user', 'a@kestrel.mil', '--reopen', '--incident', 'INC-2028-0042'],
                       'a pool the register lacks': ['--pool', 'partner', '--incident', 'INC-2028-0042'],
                       'a user that is not a principal name': ['--user', 'ana', '--incident', 'INC-2028-0042']}.items():
        f = Fake()
        if run(argv, f) != 2 or f.calls:
            failures.append(f'{name}: must be refused before any call')
if failures:
    sys.exit('\n'.join(failures))
print('end_sessions.py plans, logs off, drains, reopens, and refuses as expected in 9 cases')
