"""Prove check_vendor_support.py rejects a register that breaks one of its rules.

Each case edits a copy of vendor-support.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_vendor_support.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_vendor_support.py')
ORIG = open(os.path.join(HERE, 'vendor-support.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'a request with no open case': ('  requires_open_case: true\n', '  requires_open_case: false\n'),
    'no time bound decided': ('decides: [eligibility, systems in scope, time bound]', 'decides: [eligibility, systems in scope]'),
    'no window field for the playbook': ('  window_end_field: customfield_10412\n', ''),
    # (2)
    'an ISSM limit past the account limit': ('    max_engagement_days: 30\n', '    max_engagement_days: 45\n'),
    'a team lead granting more than the ISSM': ('    max_engagement_days: 14\n', '    max_engagement_days: 60\n'),
    'a twelve-hour session': ('    max_engagement_days: 14\n    max_session_hours: 8\n', '    max_engagement_days: 14\n    max_session_hours: 12\n'),
    'a path longer than any approval': ('  max_session_hours: 8\n\n# What is watched', '  max_session_hours: 10\n\n# What is watched'),
    'escalation that grants ISSM level': ('  may_grant: team-lead\n', '  may_grant: issm\n'),
    'escalation never reviewed': ('  reviewed_by_owner_within_business_days: 1\n', ''),
    # (3)
    'a vendor safe not in the policy': ('safe: KESTREL-VendorFleet,', 'safe: KESTREL-GroundSegment,'),
    'a safe approved by the wrong lead': ('safe: KESTREL-VendorPlatform, approver_group: KESTREL Platform Team Leads', 'safe: KESTREL-VendorPlatform, approver_group: KESTREL ISSOs'),
    'a vendor safe the register does not name': ('  - { team: Fleet Operations, scope: Ground control stations and launch equipment, safe: KESTREL-VendorFleet, approver_group: KESTREL Fleet Operations Leads, maintenance_window: true }\n', ''),
    'vendors on Tier 0': ('tier0: over-the-shoulder only', 'tier0: brokered'),
    # (5)
    'an allowed app with no ID': ('app_id: 0af06dc6-e4b5-4f28-818e-e78e62d137a5', 'app_id: windows-365'),
    # (6)
    'a detection Splunk does not have': ('    - Ended vendor account enabled again\n', '    - Vendor account active after its case closed\n'),
    'sessions not recorded': ('  recorded: true\n', '  recorded: false\n'),
    # (7)
    'a playbook that does not exist': ('playbook: infra/ansible/end-vendor-engagement.yml', 'playbook: infra/ansible/end-vendor.yml'),
    'a step left out': ('    - end its live PSM sessions\n', ''),
    'a daily backstop': ('backstop_schedule: hourly', 'backstop_schedule: daily'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'vendor-support.yaml')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, encoding='utf-8')

if run(ORIG).returncode != 0:
    failed.append('the unchanged register')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failed.append(f'{name}: the text to change is not in the register')
        continue
    r = run(ORIG.replace(old, new, 1))
    if r.returncode == 0:
        failed.append(f'{name}: the check accepted it')
    else:
        print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'check_vendor_support.py rejected all {len(CASES)} broken copies')
