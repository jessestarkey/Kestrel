"""Prove check_strategy.py rejects a broken gap analysis or review.

Each case edits a copy of the coverage baseline, the policies, the exports, or the
Contingency Plan, and expects the check to fail for its own reason. Dates come from the
demo clock, never a fixed day.
Run from the repository root: python infra/backup/test_check_strategy.py
"""
import datetime, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {'coverage': os.path.join(HERE, 'coverage.yaml'),
         'policies': os.path.join(HERE, 'policies.yaml'),
         'exports': os.path.join(HERE, 'exports.yaml'),
         'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in FILES.items()}
ENV = {'policies': 'BACKUP_POLICIES', 'exports': 'BACKUP_EXPORTS', 'cp': 'BACKUP_CP'}
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
past = (clock - datetime.timedelta(days=1)).isoformat()
far = (clock + datetime.timedelta(days=800)).isoformat()
next_due = re.search(r'^  next_due: (\S+)$', ORIG['coverage'], re.M).group(1)
fp = re.search(r'^  fingerprint: (\S+)$', ORIG['coverage'], re.M).group(1)
first_due = re.search(r'^    due: (\S+)$', ORIG['coverage'], re.M).group(1)
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a system with no workstream': ('coverage', "    status: in-place\n    workstream: supported\n    verify: { file: infra/backup/jobs.yaml, has: ['id: dc-directory'] }",
                                    "    status: in-place\n    verify: { file: infra/backup/jobs.yaml, has: ['id: dc-directory'] }", 'is not supported, unsupported'),
    'a supported system no Veeam job protects': ('coverage', '    status: in-place\n    workstream: unsupported\n    verify: {file: infra/landing-zone/evidence/main.tf',
                                                 '    status: in-place\n    workstream: supported\n    verify: {file: infra/landing-zone/evidence/main.tf', 'no Veeam job protects it'),
    'a rebuilt system with a backup mechanism': ('coverage', "    status: in-place\n    workstream: supported\n    verify: { file: infra/backup/jobs.yaml, has: ['id: copies'] }",
                                                 "    status: in-place\n    workstream: rebuilt\n    verify: { file: infra/backup/jobs.yaml, has: ['id: copies'] }", 'not a rebuild from code'),
    'a workstream left undefined': ('coverage', '  ot-legacy:\n    activities: [RC-1.4]', '  legacy:\n    activities: [RC-1.4]', 'must define the workstreams'),
    'a gap checked against one workstream': ('coverage', '    considered: [supported, unsupported, rebuilt]', '    considered: [rebuilt]', 'at least two workstreams'),
    'a gap with an owner the board does not list': ('coverage', '    owner: Security Team (ISSM)\n    # Moved', '    owner: The ISSM\n    # Moved', 'is not a team the board lists'),
    'a gap past its due date': ('coverage', f'    due: {first_due}\n\nsystems:', f'    due: {past}\n\nsystems:', 'is still open'),
    'a gap for an asset already protected': ('coverage', '    asset: Entra ID directory objects', '    asset: Evidence store', 'already a system'),
    # SG-003 is the one gap left, an accept, so the case turns it into a protect that
    # names only a rebuild from code.
    'a protect with no workstream': ('coverage', '    disposition: accept\n    workstream: rebuilt\n',
                                     '    disposition: protect\n    workstream: rebuilt\n', 'names the workstream that takes'),
    'a gap with an unknown disposition': ('coverage', '    disposition: accept', '    disposition: defer', 'not protect, accept, or retire'),
    'a review that is not annual': ('coverage', '  cycle: Periodic (Annual)\n  owner: Platform Team', '  cycle: Periodic (Semi-Annual)\n  owner: Platform Team', 'Periodic (Annual) cycle'),
    'a review already overdue': ('coverage', f'  next_due: {next_due}', f'  next_due: {past}', 'the next review was due'),
    'a review skipped a year': ('coverage', f'  next_due: {next_due}', f'  next_due: {far}', 'more than 15 months away'),
    'a review with no tier trigger': ('coverage', "    - A system's recovery tier changes\n", '', 'change of tier'),
    'a baseline changed without a revision': ('coverage', f'  fingerprint: {fp}', '  fingerprint: 0000000000000000', 'changed since its last revision'),
    'a policy standard not reissued': ('policies', 'baseline_version: "2.2"', 'baseline_version: "1.0"', 'policies.yaml: built against'),
    'exports not reissued': ('exports', 'baseline_version: "2.2"', 'baseline_version: "1.0"', 'exports.yaml: built against'),
    'a plan that omits a gap': ('cp', '| `SG-003` |', '| SG-003 |', 'does not list strategy gap SG-003'),
}
check = os.path.join(HERE, 'check_strategy.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        paths = {k: os.path.join(tmp, os.path.basename(p)) for k, p in FILES.items()}
        for key, path in paths.items():
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, **{v: paths[k] for k, v in ENV.items()})
        r = subprocess.run([sys.executable, check, paths['coverage']], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
