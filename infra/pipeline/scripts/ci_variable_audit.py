"""Compare the CI/CD variables GitLab holds with the ones KESTREL allows. AP-2.25.2.

The daily governance job runs this against infra/pipeline/credentials.yaml. It lists the
variables of the KESTREL group, every subgroup, and every project, and reports any that
(1) the register does not list at that level, (2) is masked or hidden, which only a secret
needs, or (3) has a credential's name. It reads keys and attributes only and never prints
a value. A finding fails the job, and Splunk raises it from the group's job events.

Instance variables need an administrator's token to read, so the audit stream's
ci_instance_variable events cover them instead.

Run in a job: python3 ci_variable_audit.py infra/pipeline/credentials.yaml
"""
import json, os, re, sys
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline_guard import GitLab  # noqa: E402

CRED = re.compile(r'(?i)token|secret|password|passphrase|credential|api_key|private_key')


def audit(api, register, group):
    allowed = {(v['key'], v['level']) for v in register.get('ci_variables', [])}
    holders = [('group', g['full_path'], f"/groups/{g['id']}/variables") for g in
               [api.get(f'/groups/{group}')] + api.get(f'/groups/{group}/descendant_groups')]
    holders += [('project', p['path_with_namespace'], f"/projects/{p['id']}/variables") for p in
                api.get(f'/groups/{group}/projects', include_subgroups='true', archived='false')]
    findings = []
    for level, where, path in holders:
        for v in api.get(path):
            why = []
            if (v['key'], level) not in allowed:
                why.append(f'not registered at the {level} level')
            if v.get('masked') or v.get('hidden'):
                why.append('masked or hidden, as only a secret would be')
            if CRED.search(v['key']):
                why.append('named as a credential')
            if why:
                findings.append({'level': level, 'where': where, 'key': v['key'], 'environment_scope': v.get('environment_scope'),
                                 'reasons': why})
    return findings


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: ci_variable_audit.py REGISTER')
    register = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    findings = audit(GitLab(os.environ['CI_API_V4_URL'], os.environ['GOVERNANCE_TOKEN']), register, 'kestrel')
    json.dump({'findings': findings}, open('ci-variable-audit.json', 'w', encoding='utf-8'), indent=2)
    for f in findings:
        print(f"{f['level']} {f['where']}: {f['key']} is {', and '.join(f['reasons'])}")
    if findings:
        sys.exit(f'{len(findings)} CI/CD variables break the credential register')
    print('Every CI/CD variable in the group and its projects is registered, and none holds a credential')
