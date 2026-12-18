"""Prove check_branch_protection.py rejects a weakened standard or central policy.

Each case writes an edited copy of branch-protection.yaml or the security policy, and
expects the check to fail.
Run from the repository root: python infra/gitlab/test_check_branch_protection.py
"""
import datetime as dt, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STD = open(os.path.join(HERE, 'branch-protection.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
POL = open(os.path.join(HERE, 'security-policies', 'policy.yml'), encoding='utf-8').read().replace('\r\n', '\n')
# The exception cases edit a sample exception, approved ten days before the demo clock for
# 80 days, since the register may hold none.
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(HERE, '..', '..', 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
APPROVED, EXPIRES = CLOCK - dt.timedelta(days=10), CLOCK + dt.timedelta(days=70)
SAMPLE = ('exceptions:\n  - project: kestrel/fleet/sample-mirror\n    rules: [signed-commits]\n'
          '    reason: A sample mirror whose commits GitLab cannot verify\n    compensating: Nobody merges into the mirror\n'
          f'    approved_by: ISSM\n    approved: {APPROVED}\n    expires: {EXPIRES}\n    renewals: 0\n')
assert STD.count('exceptions: []\n') == 1
STD_X = STD.replace('exceptions: []\n', SAMPLE)
CASES = {
    'no rule for signed commits': ('std', '  - id: signed-commits\n    requirement: signed commits\n', '  - id: signed-commits\n    requirement: commit hygiene\n'),
    'a rule the scan does not evaluate': ('std', '  - id: no-force-push\n', '  - id: no-force-push-ever\n'),
    'the second reviewer policy disabled': ('pol', 'needs a second reviewer\n    description: One approval from a developer or maintainer who neither wrote nor committed to the change, on every merge to a protected branch, with protected branches closed to pushes.\n    enabled: true',
                                            'needs a second reviewer\n    description: One approval from a developer or maintainer who neither wrote nor committed to the change, on every merge to a protected branch, with protected branches closed to pushes.\n    enabled: false'),
    'no approval required': ('pol', '        approvals_required: 1\n        role_approvers', '        approvals_required: 0\n        role_approvers'),
    'authors approving their own merge': ('pol', '      prevent_approval_by_author: true', '      prevent_approval_by_author: false'),
    'pushes allowed to protected branches': ('pol', '      prevent_pushing_and_force_pushing: true', '      prevent_pushing_and_force_pushing: false'),
    'maintainers exempted': ('pol', '    fallback_behavior:\n      fail: closed', '    bypass_settings:\n      roles: [maintainer]\n    fallback_behavior:\n      fail: closed'),
    'an unenforceable rule failing open': ('pol', '      fail: closed', '      fail: open'),
    'the policy scoped to some projects': ('pol', '    fallback_behavior:\n      fail: closed', '    policy_scope:\n      projects:\n        including: [{id: 7}]\n    fallback_behavior:\n      fail: closed'),
    'unsigned commits accepted at the group': ('std', 'reject_unsigned_commits: true, commit_committer_check: true', 'reject_unsigned_commits: false, commit_committer_check: true'),
    'a subgroup owned by an unknown team': ('std', '  mt2: Mission Team 2\n', '  mt2: Mission Team 2\n  ops: Night Shift\n'),
    'an exception the ISSM did not approve': ('std_x', '    approved_by: ISSM\n', '    approved_by: Fleet Operations lead\n'),
    'an exception for a year': ('std_x', f'    expires: {EXPIRES}', f'    expires: {APPROVED + dt.timedelta(days=365)}'),
    'an exception already expired': ('std_x', f'    approved: {APPROVED}\n    expires: {EXPIRES}', '    approved: 2027-10-01\n    expires: 2027-12-30'),
    'an exception for a made-up rule': ('std_x', '    rules: [signed-commits]', '    rules: [signed-commits, everything]'),
}
failed = []
for name, (which, old, new) in CASES.items():
    texts = {'std': STD_X if which == 'std_x' else STD, 'pol': POL}
    key = 'std' if which == 'std_x' else which
    assert texts[key].count(old) == 1, f'{name}: the case no longer matches its file'
    texts[key] = texts[key].replace(old, new)
    paths = []
    for text in (texts['std'], texts['pol']):
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
            f.write(text)
        paths.append(f.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_branch_protection.py'), *paths], capture_output=True, text=True)
    for x in paths:
        os.unlink(x)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
