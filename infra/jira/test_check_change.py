"""Prove the change note and post-change scan work, and check_change.py rejects broken settings.

Part one checks sample merge request descriptions and scans a sample plan against a
fake Azure CLI. Part two writes edited copies of change.yaml, the CMP, and the merge
request template, and expects check_change.py to fail on each.
Run from the repository root: python infra/jira/test_check_change.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
sys.path.insert(0, os.path.join(INFRA, 'pipeline', 'scripts'))
import change_note as N
import post_change_scan as P

spec = N.load()
TPL_PATH = os.path.join(INFRA, 'gitlab', 'merge_request_templates', 'Default.md')
CMP_PATH = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md')
CHG_PATH = os.path.join(HERE, 'change.yaml')
TPL = open(TPL_PATH, encoding='utf-8').read()
failed = []


def note(env='stage-cluster', result='Deployed to stage, smoke tests passed', exception='', verification='', skip=None):
    """The template, filled in."""
    out = []
    for line in TPL.splitlines():
        if line.startswith('**') and line.rstrip().endswith('?**'):
            out += [line, '' if line[2:-2] == skip else 'No, an internal service only.']
            continue
        for h, v in [('Test environment:', env), ('Test result:', result), ('Test exception:', exception),
                     ('Extra verification:', verification)]:
            if line.startswith(f'**{h}**'):
                line = f'**{h}** {v}'
        out.append(line)
    return '\n'.join(out)


# Part one: change notes. Each case is (description, whether it passes).
CASES = {
    'a complete note': (note(), True),
    'an unanswered question': (note(skip=spec['impact_questions'][2]), False),
    'no test environment': (note(env=''), False),
    'an unknown test environment': (note(env='production'), False),
    'no test result': (note(result=''), False),
    'tested nowhere, with an exception': (note(env='none', exception='The datalink has no lab twin',
                                               verification='Fleet Operations watches the first pass'), True),
    'tested nowhere, without one': (note(env='none'), False),
    'the untouched template': (TPL, False),
}
for name, (desc, ok) in CASES.items():
    errs = N.check(spec, desc)[1]
    good = (not errs) == ok
    failed += [] if good else [name]
    print(f"{'judged' if good else 'MISJUDGED'}: {name}")

# Part one, continued: the post-change scan.
plan = {'resource_changes': [
    {'type': 'azurerm_resource_group', 'change': {'actions': ['create'], 'after': {'name': 'rg-plat-prod-data'}}},
    {'type': 'azurerm_key_vault', 'change': {'actions': ['update'], 'after': {'resource_group_name': 'rg-plat-prod-kv'}}},
    {'type': 'azurerm_role_assignment', 'change': {'actions': ['create'], 'after': {'scope': '/subscriptions/x/resourceGroups/rg-plat-prod-app/providers/y'}}},
    {'type': 'azurerm_storage_account', 'change': {'actions': ['delete'], 'after': None}},
    {'type': 'azurerm_subnet', 'change': {'actions': ['no-op'], 'after': {'resource_group_name': 'rg-untouched'}}},
]}
if P.groups(plan) != ['rg-plat-prod-app', 'rg-plat-prod-data', 'rg-plat-prod-kv']:
    failed.append('the scan lists the touched resource groups')
calls = []


def fake(noncompliant):
    def run(*a):
        calls.append(a)
        return json.dumps({'results': {'nonCompliantResources': noncompliant.get(a[-1], 0)}}) if a[2] == 'summarize' else ''
    return run


r, errs = P.scan(['rg-a', 'rg-b'], fake({}))
if errs or [c[2] for c in calls] != ['trigger-scan', 'summarize'] * 2:
    failed.append('a compliant change scans and summarizes each group')
r, errs = P.scan(['rg-a', 'rg-b'], fake({'rg-b': 3}))
if len(errs) != 1 or r['rg-b'] != 3:
    failed.append('a non-compliant group fails the scan')
print(f"post-change scan: {'ok' if not failed else 'see failures'}")

# Part two: broken settings. Each case is (file, original text, replacement).
BAD = {
    'a reworded question': ('chg', 'Could it reach an aircraft, a station, or a datalink?', 'Could it reach the fleet?'),
    'a question the template drops': ('tpl', '**Could it reach an aircraft, a station, or a datalink?**\n', ''),
    'a board trigger dropped': ('chg', '  - Any change to the identity provider\n', ''),
    'a test environment the template omits': ('tpl', 'alternate-site-standby, ', ''),
    'testing nowhere with no exception': ('chg', '    requires: [Test exception, Extra verification]', '    requires: []'),
    'anyone declares an emergency': ('chg', 'declared_by: [Incident lead, Platform Team lead]', 'declared_by: [Anyone]'),
    'a week for the board': ('chg', '    review_within_business_days: 2', '    review_within_business_days: 5'),
    'emergency closes without review': ('chg', 'emergency: [Open, Implemented, Board review, Closed]', 'emergency: [Open, Implemented, Closed]'),
    'approval after implementation': ('chg', 'standard: [Open, Approved, Implemented, Closed]', 'standard: [Open, Implemented, Approved, Closed]'),
    'closing without a result': ('chg', 'required_at: Closed, ', ''),
    'an emergency with no session': ('chg', "{ name: Privileged session, kind: text, required_when: { Change type: emergency }, service_desk_only: true }",
                                     '{ name: Privileged session, kind: text, service_desk_only: true }'),
    'no PIM ticket': ('chg', 'pim_ticket_required: true', 'pim_ticket_required: false'),
    'a detection that does not exist': ('chg', 'detection: Privileged activation cites no change or incident record', 'detection: Something else'),
    'the CMP drops the two days': ('cmp', 'The board reviews it within two business days', 'The board reviews it promptly'),
}
src = {'chg': open(CHG_PATH, encoding='utf-8').read(), 'cmp': open(CMP_PATH, encoding='utf-8').read(), 'tpl': TPL}
with tempfile.TemporaryDirectory() as tmp:
    for name, (which, old, new) in BAD.items():
        if old not in src[which]:
            failed.append(f'{name} (text not found)')
            continue
        paths = {}
        for k, text in src.items():
            paths[k] = os.path.join(tmp, k)
            open(paths[k], 'w', encoding='utf-8').write(text.replace(old, new) if k == which else text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_change.py'), paths['chg'], paths['cmp'], paths['tpl']],
                           capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

if failed:
    print('Failed: ' + ', '.join(failed))
    sys.exit(1)
print(f'{len(CASES)} change notes judged, the scan checked, {len(BAD)} broken settings rejected')
