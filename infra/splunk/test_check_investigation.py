"""Prove check_investigation.py rejects a broken investigation design. RS-2.2.

Each case copies investigation.yaml, the rendered macros, and the workbench dashboard
into a temporary folder outside the repository, edits one, and runs the check on the
copies.
Run from the repository root: python infra/splunk/test_check_investigation.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_investigation.py')
SOURCES = {
    'investigation.yaml': os.path.join(HERE, 'investigation.yaml'),
    'macros.conf': os.path.join(HERE, 'apps', 'kestrel_detections', 'default', 'macros.conf'),
    'workbench.yaml': os.path.join(HERE, 'dashboards', 'investigation-workbench.yaml'),
}
CASES = {
    'a query without the entity': ('investigation.yaml', 'search: index=dns "$entity$" | stats count BY query answer src', 'search: index=dns | stats count BY query answer src', 'takes the entity'),
    'a query on an undefined index': ('investigation.yaml', 'search: index=dns "$entity$"', 'search: index=dnslogs "$entity$"', 'does not define: dnslogs'),
    'a timeline missing an index': ('investigation.yaml', 'pam, hsm, storage, k8s, backup, app,', 'pam, hsm, storage, k8s, app,', 'does not search backup'),
    'a timeline in local time': ('investigation.yaml', '| eval utc=strftime(_time, "%Y-%m-%dT%H:%M:%S.%3QZ")', '| eval utc=strftime(_time, "%c")', 'one UTC clock'),
    'a runbook with no query set': ('investigation.yaml', '  AR-10: [ai, host, account]\n', '', 'runbook AR-10: opens no query set'),
    'a runbook naming a missing set': ('investigation.yaml', '  AR-06: [ai]\n', '  AR-06: [model]\n', 'query set model, which does not exist'),
    'a macro edited by hand': ('macros.conf', 'args = entity\ndefinition = index=dns', 'args = entity\ndefinition = index=* ', 'kestrel_inv_address_dns: the rendered macro does not match'),
    'a workbench with no entity input': ('workbench.yaml', 'token: entity,', 'token: target,', 'the entity and the window as inputs'),
    'a workbench open to every role': ('workbench.yaml', 'readers: [admin, user]\n', '', 'open to every role'),
    'results kept without their search': ('investigation.yaml', 'with the search text and its job ID,', 'with its job ID,', 'search text'),
    'a raise left in place after closure': ('investigation.yaml', '  returns_at: closure\n', '  returns_at: next review\n', 'returned at closure'),
    'a raise slower than an hour': ('investigation.yaml', '  limit_minutes: 60\n', '  limit_minutes: 240\n', 'within 60 minutes'),
    'a fleet raise without Fleet Operations': ('investigation.yaml', '{ class: Fleet and ground segment, owner: Fleet Operations,', '{ class: Fleet and ground segment, owner: Platform Team,', 'through Fleet Operations'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        for name, src in SOURCES.items():
            shutil.copy(src, os.path.join(tmp, name))

    def run():
        r = subprocess.run([sys.executable, CHECK] + [os.path.join(tmp, n) for n in SOURCES], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    reset()
    code, out = run()
    if code:
        failed.append('the design: ' + out)
    for name, (rel, old, new, expect) in CASES.items():
        reset()
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        code, out = run()
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The design passes, and {len(CASES)} broken copies are rejected')
