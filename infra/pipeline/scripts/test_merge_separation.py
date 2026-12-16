"""Prove merge_separation.py refuses each way an approval can fail separation of duties.

A fake GitLab serves one release, v1.4.0, with one merge since v1.3.0, and a fake Entra ID
serves the people behind each account. The good case is Priya Raman's change approved by
Tomás Herrera, a Mission Team 1 developer. Each other case changes one answer and expects
a refusal. Names are Notional.
Run from the repository root: python infra/pipeline/scripts/test_merge_separation.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import merge_separation as ms  # noqa: E402

CFG = yaml.safe_load(open(os.path.join(HERE, '..', '..', 'gitlab', 'merge-separation.yaml'), encoding='utf-8'))
ENV = {'CI_PROJECT_ID': '7', 'CI_COMMIT_TAG': 'v1.4.0', 'CI_PROJECT_PATH': 'kestrel/mt1/analyst-portal'}
GOOD = {
    'tags': [{'name': 'v1.4.0'}, {'name': 'v1.3.0'}],
    'compare': {'commits': [{'id': 'c1'}, {'id': 'c2'}]},
    'mrs': {'c1': [{'iid': 11, 'state': 'merged', 'title': 'Add report filter', 'author': {'username': 'praman', 'id': 1}}], 'c2': []},
    'commits': [{'short_id': 'c1', 'author_email': 'priya.raman@kestrel.mil', 'committer_email': 'priya.raman@kestrel.mil'}],
    'approvals': [{'user': {'id': 2, 'username': 'therrera'}}],
    'users': {1: {'id': 1, 'username': 'praman', 'bot': False}, 2: {'id': 2, 'username': 'therrera', 'bot': False}},
    'entra': {'praman@kestrel.mil': {'id': 'e1', 'employeeId': 'P100', 'accountEnabled': True},
              'priya.raman@kestrel.mil': {'id': 'e1', 'employeeId': 'P100', 'accountEnabled': True},
              'therrera@kestrel.mil': {'id': 'e2', 'employeeId': 'P200', 'accountEnabled': True},
              'therrera.t1@kestrel.mil': {'id': 'e3', 'employeeId': 'P200', 'accountEnabled': True}},
    'groups': {'e2': {'KESTREL-MT1-Developers'}, 'e3': {'KESTREL-MT1-Developers'}},
}


class FakeGitLab:
    def __init__(self, d):
        self.d = d

    def get(self, path, **params):
        if path.endswith('/repository/tags'):
            return self.d['tags']
        if path.endswith('/repository/compare'):
            return self.d['compare']
        if path.endswith('/merge_requests') and '/commits/' in path:
            return self.d['mrs'][path.split('/commits/')[1].split('/')[0]]
        if path.endswith('/commits'):
            return self.d['commits']
        if path.endswith('/approvals'):
            return {'approved_by': self.d['approvals']}
        if path.startswith('/users/'):
            return self.d['users'][int(path.rsplit('/', 1)[1])]
        raise KeyError(path)


class FakeGraph:
    def __init__(self, d):
        self.d = d

    def user(self, upn):
        return self.d['entra'].get(upn)

    def user_by_mail(self, email):
        return self.d['entra'].get(email)

    def member_of_any(self, uid, names):
        return bool(self.d['groups'].get(uid, set()) & set(names))


def run(d, env=ENV):
    return ms.validate(FakeGitLab(d), FakeGraph(d), env, CFG)


def edit(fn):
    d = copy.deepcopy(GOOD)
    fn(d)
    return d


CASES = {
    'the author approving through a second account': lambda d: (d['approvals'].__setitem__(0, {'user': {'id': 3, 'username': 'praman.t1'}}),
                                                               d['users'].__setitem__(3, {'id': 3, 'username': 'praman.t1', 'bot': False}),
                                                               d['entra'].__setitem__('praman.t1@kestrel.mil', {'id': 'e4', 'employeeId': 'P100', 'accountEnabled': True}),
                                                               d['groups'].__setitem__('e4', {'KESTREL-MT1-Developers'})),
    'a committer approving': lambda d: d['commits'].append({'short_id': 'c3', 'author_email': 'tomas.herrera@kestrel.mil', 'committer_email': 'tomas.herrera@kestrel.mil'})
                                       or d['entra'].__setitem__('tomas.herrera@kestrel.mil', {'id': 'e2', 'employeeId': 'P200', 'accountEnabled': True}),
    'a bot approving': lambda d: d['users'][2].update(bot=True),
    'the coding agent approving': lambda d: d['approvals'].__setitem__(0, {'user': {'id': 9, 'username': 'kestrel-coding-agent'}}),
    'an approver outside Entra ID': lambda d: d['entra'].pop('therrera@kestrel.mil'),
    'an approver tied to no person': lambda d: d['entra']['therrera@kestrel.mil'].pop('employeeId'),
    'an approver without the entitlement': lambda d: d['groups'].__setitem__('e2', {'KESTREL-MT2-Developers'}),
    'a disabled approver': lambda d: d['entra']['therrera@kestrel.mil'].update(accountEnabled=False),
    'no approval at all': lambda d: d.update(approvals=[]),
    'a commit by someone Entra ID does not know': lambda d: d['commits'].append({'short_id': 'c4', 'author_email': 'vendor@example.com', 'committer_email': 'priya.raman@kestrel.mil'}),
}
failed = []
res = run(GOOD)
ok = len(res) == 1 and not res[0]['problems']
failed += [] if ok else ['the separated, entitled approval']
print(f"{'accepted' if ok else 'REFUSED'}: the separated, entitled approval {'' if ok else res}")
for name, fn in CASES.items():
    res = run(edit(fn))
    refused = any(r['problems'] for r in res)
    failed += [] if refused else [name]
    print(f"{'refused' if refused else 'ACCEPTED'}: {name}")
res = run(GOOD, {**ENV, 'CI_PROJECT_PATH': 'kestrel/scratch'})
refused = any(r['problems'] for r in res)
failed += [] if refused else ['a project outside every team']
print(f"{'refused' if refused else 'ACCEPTED'}: a project outside every team")
# The first release has no previous tag, so every merge up to it is checked.
d = edit(lambda d: d.update(tags=[{'name': 'v1.4.0'}]))
d['compare'] = None
fg = FakeGitLab(d)
fg_get = fg.get
fg.get = lambda path, **p: [{'id': 'c1'}] if path.endswith('/repository/commits') and 'ref_name' in p else fg_get(path, **p)
res = ms.validate(fg, FakeGraph(d), ENV, CFG)
ok = len(res) == 1 and not res[0]['problems']
failed += [] if ok else ['the first release']
print(f"{'accepted' if ok else 'REFUSED'}: the first release")
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'{len(CASES) + 3} cases behaved as separation of duties requires')
