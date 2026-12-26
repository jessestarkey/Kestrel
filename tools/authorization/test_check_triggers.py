"""Prove check_triggers.py rejects trigger criteria that break one of its rules.

Each case edits a copy of triggers.yaml and runs the check on the copy.
Run from the repository root: python tools/authorization/test_check_triggers.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'triggers.yaml'), encoding='utf-8').read()
CASES = {
    'a duplicate ID': ('  - id: partner-nation\n', '  - id: new-interconnection\n'),
    'an unknown response': ('    text: A new partner nation\n    response: Reauthorization\n', '    text: A new partner nation\n    response: Escalate\n'),
    'an unknown kind': ('  - id: targeted-threat\n    kind: finding\n', '  - id: targeted-threat\n    kind: rumor\n'),
    'a criterion with no source': ('    source: Continuous Monitoring Plan, Section 3\n', '    source: ""\n'),
    'a response no criterion uses': ('responses: [Reauthorization, Notification, None]\n', 'responses: [Reauthorization, Notification, None, Waiver]\n'),
    'an intake trigger dropped from the criteria': ('    source: SADD GV-5.10\n    intake: true\n  - id: alternate-site', '    source: SADD GV-5.10\n    intake: false\n  - id: alternate-site'),
    'a criterion the intake does not list': ('    source: NIST SP 800-37 Rev. 2, Appendix F\n    intake: false\n\n  # Categorization', '    source: NIST SP 800-37 Rev. 2, Appendix F\n    intake: true\n\n  # Categorization'),
    'text that differs from the intake': ('    text: Activating the alternate site\n', '    text: Moving to the alternate site\n'),
    'an intake trigger that needs nothing': ('    text: A new spoke\n    response: Notification\n', '    text: A new spoke\n    response: None\n'),
    'a tailoring action 3 date the CCSD does not give': ('    intake: true\n    due: 2028-12-31\n', '    intake: true\n    due: 2029-03-31\n'),
    'a tailoring action 6 date off its anniversary': ('    due: 2028-10-16\n', '    due: 2028-12-16\n'),
    'an end date the authorization does not give': ('    due: 2030-08-31\n', '    due: 2030-09-30\n'),
    'a passed date with no record': ('    due: 2028-10-16\n', '    due: 2027-10-16\n'),
    'an agreement with no basis': ('  basis: The interim authorization to test of 2028-02-04, as extended by IATT-2028-EXT, carried forward by the ATO decision\n', '  basis: ""\n'),
    'a review more than a year out': ('  next_review: 2031-01-08\n', '  next_review: 2031-07-04\n'),
    'an agreement before the authorization': ('  date: 2030-01-08\n  record:', '  date: 2028-01-15\n  record:'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'triggers.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches triggers.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_triggers.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken records passed the check')
print(f'{len(CASES)} broken records rejected')
