"""Prove check_prerequisites.py rejects an access prerequisites register that breaks one of its rules.

Each case changes one value in a copy of prerequisites.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_prerequisites.py
"""
import copy, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = yaml.safe_load(open(os.path.join(HERE, 'prerequisites.yaml'), encoding='utf-8'))
rob = lambda d: d['prerequisites'][0]
CASES = {
    'a record on an enrollment mark': lambda d: rob(d).update(attribute='extensionAttribute1'),
    'a record on the re-proofing flag': lambda d: rob(d).update(attribute='extensionAttribute5'),
    'a record and the hold list on one attribute': lambda d: d.update(hold_attribute=rob(d)['attribute']),
    'an attribute sync does not carry': lambda d: d.update(hold_attribute='employeeType'),
    'no rules of behavior prerequisite': lambda d: rob(d).update(id='rules'),
    'a cycle longer than a year': lambda d: rob(d).update(every_days=400),
    'a revision window longer than 30 days': lambda d: rob(d).update(revision_days=60),
    'reminders that do not count down': lambda d: rob(d).update(remind_days=[7, 14, 30]),
    'a version file that does not exist': lambda d: rob(d).update(version_file='tools/policy/rules.yaml'),
    'no one validating the signature': lambda d: rob(d).pop('verified_by'),
    'a violation path that ends inside security': lambda d: d['escalation']['violation'].pop(),
    'a violation hold a sweep could clear': lambda d: d['escalation'].update(violation_hold='rules-of-behavior'),
    'a referral period the charter does not state': lambda d: d['escalation'].update(held_referral_days=21),
    'a sweep over unmarked accounts': lambda d: d['population'].update(marked_by='department'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'prerequisites.yaml')
    for name, change in list(CASES.items()) + [('the unchanged copy', None)]:
        data = copy.deepcopy(ORIG)
        if change:
            change(data)
        yaml.safe_dump(data, open(path, 'w', encoding='utf-8'), sort_keys=False)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_prerequisites.py'), path], capture_output=True, text=True)
        if bool(r.returncode) != bool(change):
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'accepted'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES)} broken registers rejected, and the unchanged copy passes')
