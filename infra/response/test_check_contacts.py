"""Prove check_contacts.py rejects security contacts that break its rules. RS-1.4.1 and
RS-1.4.2.

Each case copies the register and the hub and spoke values and Defender files into a
temporary folder outside the repository, edits one, and runs the check on the copies.
The next review date in the bad-date case is built from the demo clock, so the case does
not go stale when the clock moves.
Run from the repository root: python infra/response/test_check_contacts.py
"""
import datetime, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LZ = os.path.join(ROOT, 'infra', 'landing-zone')
CHECK = os.path.join(HERE, 'check_contacts.py')
COPIES = ['hub/kestrel.auto.tfvars', 'hub/defender.tf', 'spokes/common.tfvars', 'spoke/defender.tf']
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
REVIEW = ('reviews: []\n', 'reviews:\n  - date: 2028-12-01\n    answered:\n      defender-subscriptions: {kestrel-security-team@kestrel.mil: Priya Raman}\n')
CASES = {
    'a contact naming a person': ('contacts.yaml', [('    addresses: [kestrel-security-team@kestrel.mil]\n  - id: palo-alto', '    addresses: [priya.raman@kestrel.mil]\n  - id: palo-alto')]),
    'a role address nobody monitors': ('contacts.yaml', [('    monitored_by: The on-call security analyst, every shift\n', '')]),
    'a spoke contact that differs from the register': ('spokes/common.tfvars', [('"cssp-operations-center@cssp.kestrel.mil"', '"kestrel-security-team-old@kestrel.mil"')]),
    'a hub with no security contact': ('hub/kestrel.auto.tfvars', [('security_contact = {', 'security_contacts = {')]),
    'a root that mails the subscription owners': ('spoke/defender.tf', [('alerts_to_admins    = false', 'alerts_to_admins    = true')]),
    'a contact set nowhere': ('contacts.yaml', [('    set_by: agreement\n', '    set_by: memory\n')]),
    'a review only twice a year': ('contacts.yaml', [('  interval_days: 92\n', '  interval_days: 183\n')]),
    'a review with no test message': ('contacts.yaml', [('  test_message: required\n', '  test_message: optional\n')]),
    'a review no rotation change triggers': ('contacts.yaml', [('A member joins or leaves the Security Team\'s rotation, ', '')]),
    'a review where an address went unanswered': ('contacts.yaml', [REVIEW]),
    'a next review on or before the clock': ('contacts.yaml', [('next_due: 2029-03-31\n', f'next_due: {clock.isoformat()}\n')]),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        shutil.copyfile(os.path.join(HERE, 'contacts.yaml'), os.path.join(tmp, 'contacts.yaml'))
        for rel in COPIES:
            os.makedirs(os.path.join(tmp, 'lz', os.path.dirname(rel)), exist_ok=True)
            shutil.copyfile(os.path.join(LZ, *rel.split('/')), os.path.join(tmp, 'lz', *rel.split('/')))

    def run():
        return subprocess.run([sys.executable, CHECK, os.path.join(tmp, 'contacts.yaml'), os.path.join(tmp, 'lz')], capture_output=True, text=True)

    reset()
    if run().returncode:
        sys.exit('the unbroken files fail the check: ' + run().stdout)
    for name, (rel, edits) in CASES.items():
        reset()
        path = os.path.join(tmp, 'contacts.yaml') if rel == 'contacts.yaml' else os.path.join(tmp, 'lz', *rel.split('/'))
        text = open(path, encoding='utf-8').read()
        for old, new in edits:
            assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
            text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
