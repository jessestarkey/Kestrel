"""Prove branch_protection_scan.py finds each kind of drift and routes it to the project.

A fake GitLab API serves one conforming project. Each case changes one setting and expects
the scan to report that rule, open one drift issue, and leave every other project alone.
Further cases cover an exception, an expired exception, an unowned project, and closing
the issue once the project conforms again.
Run from the repository root: python infra/pipeline/scripts/test_branch_protection_scan.py
"""
import copy, datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import branch_protection_scan as scan  # noqa: E402

STANDARD = yaml.safe_load(open(os.path.join(HERE, '..', '..', 'gitlab', 'branch-protection.yaml'), encoding='utf-8'))
TODAY = dt.date(2028, 2, 4)
GOOD = {
    'project': {'id': 7, 'path_with_namespace': 'kestrel/mt1/analyst-portal', 'default_branch': 'main',
                'only_allow_merge_if_pipeline_succeeds': True, 'allow_merge_on_skipped_pipeline': False},
    'protected_branches': [{'name': 'main', 'allow_force_push': False, 'code_owner_approval_required': True,
                            'push_access_levels': [{'access_level': 0, 'access_level_description': 'No one'}],
                            'merge_access_levels': [{'access_level': 40, 'access_level_description': 'Maintainers'}]}],
    'approvals': {'merge_requests_author_approval': False, 'merge_requests_disable_committers_approval': True,
                  'reset_approvals_on_push': True, 'disable_overriding_approvers_per_merge_request': True},
    'approval_rules': [{'name': 'Every merge to a protected branch needs a second reviewer', 'approvals_required': 1,
                        'report_type': 'any_merge_request'}],
    'push_rule': {'reject_unsigned_commits': True},
    'issues': [],
}


class Fake:
    def __init__(self, data):
        self.d, self.sent = data, []

    def get(self, path, **params):
        if path.startswith('/groups/'):
            return [self.d['project']]
        key = path.rsplit('/', 1)[1]
        if path == '/projects/7':
            return self.d['project']
        if key == 'issues':
            return [i for i in self.d['issues'] if i['state'] == params.get('state')]
        return self.d[key]

    def send(self, method, path, data):
        self.sent.append((method, path, data))


def run(data, standard=STANDARD):
    api = Fake(data)
    return scan.scan(api, api, standard, TODAY), api.sent


def edit(fn):
    d = copy.deepcopy(GOOD)
    fn(d)
    return d


CASES = {
    'a push allowed to maintainers': ('no-direct-push', lambda d: d['protected_branches'][0].update(push_access_levels=[{'access_level': 40, 'access_level_description': 'Maintainers'}])),
    'one administrator allowed to push': ('no-direct-push', lambda d: d['protected_branches'][0]['push_access_levels'].append({'access_level': 40, 'user_id': 1, 'access_level_description': 'Administrator'})),
    'force push allowed': ('no-force-push', lambda d: d['protected_branches'][0].update(allow_force_push=True)),
    'one person allowed to merge': ('no-named-merger', lambda d: d['protected_branches'][0]['merge_access_levels'].append({'access_level': 40, 'user_id': 5, 'access_level_description': 'Lena Marsh'})),
    'code owner approval off': ('code-owner-approval', lambda d: d['protected_branches'][0].update(code_owner_approval_required=False)),
    'the default branch unprotected': ('code-owner-approval', lambda d: d['protected_branches'][0].update(name='release/*')),
    'no approval required': ('second-reviewer', lambda d: d['approval_rules'][0].update(approvals_required=0)),
    'the author may approve': ('no-self-approval', lambda d: d['approvals'].update(merge_requests_author_approval=True)),
    'approvals kept across a push': ('no-self-approval', lambda d: d['approvals'].update(reset_approvals_on_push=False)),
    'a merge before the pipeline passes': ('pipeline-must-succeed', lambda d: d['project'].update(only_allow_merge_if_pipeline_succeeds=False)),
    'a merge on a skipped pipeline': ('pipeline-must-succeed', lambda d: d['project'].update(allow_merge_on_skipped_pipeline=True)),
    'unsigned commits accepted': ('signed-commits', lambda d: d['push_rule'].update(reject_unsigned_commits=None)),
    'push rules never set': ('signed-commits', lambda d: d.update(push_rule=None)),
}
failed = []
report, sent = run(GOOD)
if report[0]['status'] != 'conforms' or sent:
    failed.append('the conforming project')
print(f"{'accepted' if report[0]['status'] == 'conforms' else 'REFUSED'}: the conforming project")
for name, (rule, fn) in CASES.items():
    report, sent = run(edit(fn))
    ok = report[0]['status'] == 'deviates' and [f['rule'] for f in report[0]['findings']] == [rule] \
        and len(sent) == 1 and sent[0][0] == 'POST' and sent[0][2]['labels'] == STANDARD['tickets']['label']
    failed += [] if ok else [name]
    print(f"{'found' if ok else 'MISSED'}: {name}")

# Drift already ticketed updates the open issue instead of opening another.
d = edit(CASES['force push allowed'][1])
d['issues'] = [{'iid': 3, 'state': 'opened', 'created_at': '2028-01-30T09:00:00Z'}]
report, sent = run(d)
ok = [m for m, _, _ in sent] == ['PUT'] and report[0]['deviating_since'] == '2028-01-30'
failed += [] if ok else ['an open issue updated, with its age']
print(f"{'found' if ok else 'MISSED'}: an open issue updated, with its age")

# A conforming project closes its open issue.
d = copy.deepcopy(GOOD)
d['issues'] = [{'iid': 3, 'state': 'opened', 'created_at': '2028-01-30T09:00:00Z'}]
report, sent = run(d)
ok = sent == [('PUT', '/projects/7/issues/3', {'state_event': 'close'})]
failed += [] if ok else ['the issue closed once the project conforms']
print(f"{'found' if ok else 'MISSED'}: the issue closed once the project conforms")

# Exceptions, and their expiry.
std = copy.deepcopy(STANDARD)
std['exceptions'] = [{'project': 'kestrel/mt1/analyst-portal', 'rules': ['signed-commits'], 'expires': '2028-03-01'}]
report, sent = run(edit(CASES['unsigned commits accepted'][1]), std)
ok = report[0]['status'] == 'exception' and not sent
failed += [] if ok else ['an exception honored']
print(f"{'found' if ok else 'MISSED'}: an exception honored")
report, sent = run(edit(CASES['force push allowed'][1]), std)
ok = report[0]['status'] == 'deviates' and [f['rule'] for f in report[0]['findings']] == ['no-force-push']
failed += [] if ok else ['drift outside the exception']
print(f"{'found' if ok else 'MISSED'}: drift outside the exception")
std['exceptions'][0]['expires'] = '2028-02-01'
report, sent = run(edit(CASES['unsigned commits accepted'][1]), std)
ok = report[0]['status'] == 'deviates' and 'exception-expired' in [f['rule'] for f in report[0]['findings']]
failed += [] if ok else ['an expired exception']
print(f"{'found' if ok else 'MISSED'}: an expired exception")

# A project outside every team's subgroup.
report, sent = run(edit(lambda d: d['project'].update(path_with_namespace='kestrel/scratch')))
ok = report[0]['status'] == 'deviates' and [f['rule'] for f in report[0]['findings']] == ['owner']
failed += [] if ok else ['an unowned project']
print(f"{'found' if ok else 'MISSED'}: an unowned project")

if set(scan.RULES) != {r['id'] for r in STANDARD['rules']}:
    failed.append('the scan and the standard name different rules')
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'{len(CASES) + 7} cases behaved as the standard requires')
