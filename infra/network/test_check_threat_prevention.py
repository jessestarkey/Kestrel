"""Prove check_threat_prevention.py rejects a register that breaks one of its rules.

Each case edits a copy of threat-prevention.yaml and runs the check on the copy. Every
real path now blocks, so the copy puts the east-west path back in alert from the demo
clock's date, with an extension, to keep the alert rules under test. Only the cases that
move its start back are past their window, and each of those also breaks or removes the
extension.
Run from the repository root: python infra/network/test_check_threat_prevention.py
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_threat_prevention.py')
CLOCK = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
ALERT = f'''  east-west:
    mode: alert
    alert_since: {CLOCK}
    promote_after_days: 30
    approver: Security Team (ISSO, Kendra Voss)
    extension:
      decision: CCB-2027-097
      recorded: {CLOCK}
      by: Security Team (ISSO, Kendra Voss)
      until: 2999-01-31
      reason: A test fixture
'''
ORIG = re.sub(r'  east-west: \{[^\n]*\}\n', lambda m: ALERT, open(os.path.join(HERE, 'threat-prevention.yaml'), encoding='utf-8').read())
# The copy has no tuning records beside it, so its first review falls due on the clock.
ORIG = re.sub(r'first_review_due: \S+', f'first_review_due: {CLOCK}', ORIG)
assert ALERT in ORIG, 'the east-west path no longer reads as one blocking line'
EXTENSION = re.search(r'    extension:\n(?:      .*\n)+', ORIG).group(0)
PAST = (f'    alert_since: {CLOCK}\n', '    alert_since: 2020-01-01\n')
CASES = {
    'a contract the license register lacks': ('  contract: C08\n', '  contract: C99\n'),
    'content installed with no threshold': ('  threshold_hours: 6\n', '  threshold_hours: 0\n'),
    'content only downloaded': ('  action: download-and-install\n', '  action: download-only\n'),
    'a rule base application in no class': ('    applications: [ssh]\n', '    applications: []\n'),
    'an application in two classes': ('    applications: [dns, ntp, ping]\n', '    applications: [dns, ntp, ping, ssh]\n'),
    'a blocking set that only alerts': ('severity: [critical, high, medium], action: reset-both', 'severity: [critical, high, medium], action: alert'),
    'an alert set that drops': ('severity: [critical, high, medium], action: alert', 'severity: [critical, high, medium], action: drop'),
    'a severity left uncovered': ('      - { name: low-informational, severity: [low, informational], action: default }\n  alert:',
                                  '      - { name: low-informational, severity: [low], action: default }\n  alert:'),
    'circuits left in alert': ('  circuit: { mode: block }\n', '  circuit: { mode: alert }\n'),
    'an alert path with no start date': (f'    alert_since: {CLOCK}\n', '    alert_since: null\n'),
    'an alert window past 30 days': ('    promote_after_days: 30\n', '    promote_after_days: 90\n'),
    'an alert path past its window': [PAST, (EXTENSION, '    extension: null\n')],
    'an extension with no board decision': [PAST, ('      decision: CCB-2027-097\n', '      decision: the ISSO\n')],
    'an extension that has lapsed': [PAST, ('      until: 2999-01-31\n', '      until: 2020-03-01\n')],
    'a narrowing for every address': ('  narrowings: []', '  narrowings:\n    - { threat_id: 30000, signature: Example signature, profile: vulnerability, rule_set: block, exempt: [any], reason: Fires on resolver health checks, alerts: SEC-0, approver: Security Team, decided: 2028-01-01, review_by: 2999-01-01 }'),
    'a narrowing for an unknown address': ('  narrowings: []', '  narrowings:\n    - { threat_id: 30000, signature: Example signature, profile: vulnerability, rule_set: block, exempt: [somewhere], reason: Fires on resolver health checks, alerts: SEC-0, approver: Security Team, decided: 2028-01-01, review_by: 2999-01-01 }'),
    'a narrowing with no alerts': ('  narrowings: []', '  narrowings:\n    - { threat_id: 30000, signature: Example signature, profile: vulnerability, rule_set: block, exempt: [plat-prod-resolvers], reason: Fires on resolver health checks, approver: Security Team, decided: 2028-01-01, review_by: 2999-01-01 }'),
    'a narrowing past its review': ('  narrowings: []', '  narrowings:\n    - { threat_id: 30000, signature: Example signature, profile: vulnerability, rule_set: block, exempt: [plat-prod-resolvers], reason: Fires on resolver health checks, alerts: SEC-0, approver: Security Team, decided: 2028-01-01, review_by: 2020-01-01 }'),
    'a narrowing in no rule set': ('  narrowings: []', '  narrowings:\n    - { threat_id: 30000, signature: Example signature, profile: vulnerability, rule_set: permissive, exempt: [plat-prod-resolvers], reason: Fires on resolver health checks, alerts: SEC-0, approver: Security Team, decided: 2028-01-01, review_by: 2999-01-01 }'),
    'a narrowing for a whole spoke': ('  narrowings: []', '  narrowings:\n    - { threat_id: 30000, signature: Example signature, profile: vulnerability, rule_set: block, exempt: [plat-prod], reason: Fires on resolver health checks, alerts: SEC-0, approver: Security Team, decided: 2028-01-01, review_by: 2999-01-01 }'),
    'a quarterly review overdue': (f'  first_review_due: {CLOCK}', '  first_review_due: 2020-01-01'),
    'tuning reviewed yearly': ('  cadence: quarterly', '  cadence: yearly'),
    'a path with no mode': ('  outbound: { mode: block }\n', ''),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'threat-prevention.yaml')
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
        sys.exit('the unbroken register fails the check')
    for name, edits in CASES.items():
        text = ORIG
        for old, new in (edits if isinstance(edits, list) else [edits]):
            assert text.count(old) == 1, f'{name}: the case no longer matches threat-prevention.yaml'
            text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
