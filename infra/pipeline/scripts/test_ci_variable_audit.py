"""Prove ci_variable_audit.py reports each kind of CI/CD variable KESTREL does not allow.

A fake GitLab API serves the group, one subgroup, and one project, with no variables. Each
case adds one variable and expects one finding for it, without the value ever appearing
in the result.
Run from the repository root: python infra/pipeline/scripts/test_ci_variable_audit.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ci_variable_audit  # noqa: E402

REGISTER = {'ci_variables': [{'key': 'KESTREL_ROOT_CA', 'level': 'instance', 'type': 'file'},
                             {'key': 'SERVICE_NAME', 'level': 'project', 'type': 'env_var'}]}
VALUE = 'glpat-notional-value-never-printed'


class Fake:
    def __init__(self, where, var):
        self.vars = {'/groups/1/variables': [], '/groups/2/variables': [], '/projects/7/variables': []}
        if where:
            self.vars[where].append({'value': VALUE, 'environment_scope': '*', **var})

    def get(self, path, **params):
        if path == '/groups/kestrel':
            return {'id': 1, 'full_path': 'kestrel'}
        if path.endswith('/descendant_groups'):
            return [{'id': 2, 'full_path': 'kestrel/mt1'}]
        if path.endswith('/projects'):
            return [{'id': 7, 'path_with_namespace': 'kestrel/mt1/analyst-portal'}]
        return self.vars[path]


CASES = {
    'a token on the group': ('/groups/1/variables', {'key': 'PIPELINE_GUARD_TOKEN', 'masked': True, 'hidden': True}),
    'an unregistered variable on a subgroup': ('/groups/2/variables', {'key': 'DEPLOY_REGION', 'masked': False}),
    'a masked variable with an innocent name': ('/projects/7/variables', {'key': 'SERVICE_NAME', 'masked': True}),
    'a password on a project': ('/projects/7/variables', {'key': 'DB_PASSWORD', 'masked': False}),
    'a registered key at the wrong level': ('/groups/1/variables', {'key': 'SERVICE_NAME', 'masked': False}),
}
failed = []
if ci_variable_audit.audit(Fake(None, {}), REGISTER, 'kestrel'):
    failed.append('a clean group')
for name, (where, var) in CASES.items():
    found = ci_variable_audit.audit(Fake(where, var), REGISTER, 'kestrel')
    ok = len(found) == 1 and found[0]['key'] == var['key'] and VALUE not in json.dumps(found)
    failed += [] if ok else [name]
    print(f"{'found' if ok else 'MISSED'}: {name}")
found = ci_variable_audit.audit(Fake('/projects/7/variables', {'key': 'SERVICE_NAME', 'masked': False}), REGISTER, 'kestrel')
failed += [] if not found else ['a registered project variable']
print(f"{'accepted' if not found else 'REFUSED'}: a registered project variable")
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'{len(CASES)} disallowed variables found, and a registered one accepted, with no value reported')
