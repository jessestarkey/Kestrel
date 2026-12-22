"""Prove check_gaps.py rejects a capability assessment or gap register that breaks its rules.

Each case edits a copy of the register, the ASP, or the SIP's application page and runs
the check on the copies. Cases match the register's own IDs and values, never a
placeholder the coordinator fills.
Run from the repository root: python tools/sip/test_check_gaps.py
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'gaps.yaml': read(os.path.join(HERE, 'capability-gaps.yaml')),
    'asp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md')),
    'sip.md': read(os.path.join(ROOT, 'docs', '04-sip', '05-application.md')),
}
G05 = ('    rank: 5\n    target: 2029-05-31\n')
# A shared outcome with an activity due by the assessment's phase that the board does not
# show Done, found at run time so the case survives the board moving.
DEPS = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
BOARD = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status']
UNBUILT = next((m for m in re.finditer(r'^    (AP-[\d.]+): (absent|partial)\n', FILES['gaps.yaml'], re.M)
                if any(v['phase'] <= 2 and BOARD.get(k) != 'Done' for k, v in DEPS['activities'].items() if k.startswith(m.group(1) + '.'))), None)
CASES = {
    'an outcome left unassessed': [('gaps.yaml', '    AP-2.17: operating\n', '')],
    'a team-practised outcome assessed once': [('gaps.yaml', '    AP-2.9: { mt1: operating, mt2: operating }\n', '    AP-2.9: operating\n')],
    'a shared service assessed per team': [('gaps.yaml', '    AP-2.3: operating\n', '    AP-2.3: { platform: operating }\n')],
    'a team missing from a team-practised outcome': [('gaps.yaml', '    AP-3.4: { ml: operating, mt1: operating, mt2: operating }\n', '    AP-3.4: { mt1: operating, mt2: operating }\n')],
    'an outcome assessed scheduled that is due': [('gaps.yaml', '    AP-3.5: absent\n', '    AP-3.5: scheduled\n')],
    'a shortfall with no gap': [('gaps.yaml', '    AP-4.4: { platform: operating, data: operating,', '    AP-4.4: { platform: operating, data: partial,')],
    'a gap that answers no shortfall': [('gaps.yaml', '    AP-1.4: { platform: operating, data: partial,', '    AP-1.4: { platform: operating, data: operating,')],
    'a sweeping gap': [('gaps.yaml', '    gap: No penetration test has run against KESTREL. The provider is under contract C28, and the first full test, PT-2029-01, is scheduled for February 2029\n', '    gap: Application security testing is immature\n')],
    'an impact other than the SADD\'s': [('gaps.yaml', '    impact: High\n', '    impact: Moderate\n')],
    'a target inside the current phase': [('gaps.yaml', G05, '    rank: 5\n    target: 2028-12-01\n')],
    'a broken run of ranks': [('gaps.yaml', G05, '    rank: 7\n    target: 2029-05-31\n')],
    'a lower impact ranked first': [('gaps.yaml', '    rank: 1\n', '    rank: 9\n'), ('gaps.yaml', '    rank: 2\n', '    rank: 1\n'), ('gaps.yaml', '    rank: 9\n', '    rank: 2\n')],
    'a gap with no tooling named': [('gaps.yaml', 'tooling: Existing GitLab DAST, ', '')],
    'a budget that does not total the gaps': [('gaps.yaml', '  one_time_k: 278\n', '  one_time_k: 300\n')],
    'a budget line folded into engineering': [('gaps.yaml', '  discrete: true\n', '  discrete: false\n')],
    'a SIP record missing a gap': [('sip.md', '| 5 | G-05 |', '| 5 | G-5 |')],
    'an ASP that does not point to the register': [('asp.md', '**Capability gaps.**', '**Gaps.**')],
}
if UNBUILT:
    CASES['an outcome assessed operating that is not built'] = [('gaps.yaml', UNBUILT.group(0), f'    {UNBUILT.group(1)}: operating\n')]
else:
    print('skipped: every shared outcome assessed short is now built, so no case shows an unbuilt one')


def run(files):
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_gaps.py')] + [os.path.join(tmp, f) for f in FILES],
                              capture_output=True, text=True, cwd=ROOT)


failed = []
for name, edits in CASES.items():
    files = dict(FILES)
    for rel, old, new in edits:
        assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}: {old!r}'
        files[rel] = files[rel].replace(old, new)
    r = run(files)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    if r.returncode == 0:
        failed.append(name)
r = run(FILES)
if r.returncode:
    failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
