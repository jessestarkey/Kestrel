"""Prove check_redundancy.py rejects broken geographic redundancy.

Each case edits a copy of the redundancy register, jobs.yaml, or the Contingency Plan,
and expects the check to fail for its own reason. Dates come from the demo clock.
Run from the repository root: python infra/backup/test_check_redundancy.py
"""
import datetime, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {'redundancy': os.path.join(HERE, 'redundancy.yaml'),
         'jobs': os.path.join(HERE, 'jobs.yaml'),
         'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in FILES.items()}
ENV = {'jobs': 'BACKUP_JOBS', 'cp': 'BACKUP_CP'}
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
past = (clock - datetime.timedelta(days=1)).isoformat()
due = next(line.split(': ', 1)[1] for line in ORIG['redundancy'].splitlines() if line.startswith('    due: '))
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a domain with no credentials': ('redundancy', "    credentials: KESTREL's Entra ID tenant\n\n# Where each", "    credentials: ''\n\n# Where each", 'names no site, platform, or credentials'),
    'a repository in no domain': ('redundancy', '  azure-arizona: usgovarizona\n', '', 'azure-arizona: sits in no failure domain'),
    'a copy job on a schedule': ('jobs', '    schedule_minutes: 0\n    full: daily\n    targets:', '    schedule_minutes: 60\n    full: daily\n    targets:', 'must run as each restore point completes'),
    'no copy outside the cloud': ('jobs', '    targets: [alt-hardened, alt-objectlock, azure-arizona]', '    targets: [azure-arizona]', 'no copy at another on-premises site'),
    'no copy in a cloud region': ('jobs', '    targets: [alt-hardened, alt-objectlock, azure-arizona]', '    targets: [alt-hardened, alt-objectlock]', 'no copy in a cloud region'),
    'a job no copy job takes off site': ('jobs', 'sources: [dc-directory, dc-pki,', 'sources: [dc-pki,', 'job dc-directory: no copy job'),
    'a copy in its own primary domain': ('redundancy', '      - { domain: usgovarizona, how: The shared home job', '      - { domain: usgovvirginia, how: The shared home job', 'not in a failure domain apart from its primary'),
    'a window longer than the recovery point': ('redundancy', 'every 15 minutes over F49, lag_minutes: 15 }', 'every 15 minutes over F49, lag_minutes: 60 }', 'more than its 15-minute recovery point'),
    'a system with no off-site copy': ('redundancy', '    systems: [Documentation platform, Vulnerability monitor]', '    systems: [Vulnerability monitor]', 'Documentation platform: in place, but nothing places'),
    'a gap past its due date': ('redundancy', f'    due: {due}', f'    due: {past}', 'is still open'),
    'a gap for a system already copied': ('redundancy', '    systems: [Documentation platform, Vulnerability monitor]', '    systems: [Documentation platform, Vulnerability monitor, Evidence store]', 'already has an off-site copy'),
    'a plan that omits a placement': ('cp', '| Evidence store | US Gov Virginia |', '| The evidence store | US Gov Virginia |', 'placement of Evidence store'),
    'a plan that omits the gap': ('cp', 'Gap `RG-001` covers', 'Gap RG-001 covers', 'does not list gap RG-001'),
}
check = os.path.join(HERE, 'check_redundancy.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        paths = {k: os.path.join(tmp, os.path.basename(p)) for k, p in FILES.items()}
        for key, path in paths.items():
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, **{v: paths[k] for k, v in ENV.items()})
        r = subprocess.run([sys.executable, check, paths['redundancy']], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
