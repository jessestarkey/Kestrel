"""Prove tools/privacy/check.py rejects an assessment that breaks one of its rules.

Each case edits a copy of pia.yaml and runs the check on the copy.
Run from the repository root: python tools/privacy/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check.py')
ORIG = open(os.path.join(HERE, 'pia.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'no new-collection trigger': ('  - id: new-collection\n', '  - id: more-records\n'),
    'no retrieval-by-person trigger': ('  - id: retrieval-by-person\n', '  - id: search-change\n'),
    # (2)
    'intake on an answer the form lacks': ('      answer: Personal information\n', '      answer: People\n'),
    'AI use cases kept here': ('      opens: AI-1.2\n', '      opens: CO-4.2.1\n'),
    'a reassessment path the SIA intake misses': ('  sia_paths: [/infra/identity/, /docs/02-ccsd.md, /tools/privacy/, /tools/dmp/]',
                                                  '  sia_paths: [/infra/identity/, /docs/02-ccsd.md, /tools/privacy/, /tools/dmp/, /infra/jira/]'),
    'the retention schedule left out of reassessment': ('  sia_paths: [/infra/identity/, /docs/02-ccsd.md, /tools/privacy/, /tools/dmp/]',
                                                        '  sia_paths: [/infra/identity/, /docs/02-ccsd.md, /tools/privacy/]'),
    # (3)
    'a collection the charter lacks': ('    name: Partner credential records\n', '    name: Partner badge records\n'),
    'a CCSD row that does not exist': ('    ccsd_row: 18\n', '    ccsd_row: 19\n'),
    'a DMP class that does not exist': ('    dmp: { row: 18, what: Tickets and service requests }', '    dmp: { row: 18, what: Tickets }'),
    'a records collection with no notice of records': ('    sorn: The DoD-wide system of records notice for user account and access records, named by the component privacy office (notional)\n    shared_with: [None outside the boundary]\n    notice_at: [sponsor-request]',
                                                       '    sorn: None\n    shared_with: [None outside the boundary]\n    notice_at: [sponsor-request]'),
    'a solicited record with no statement': ('    notice_at: [account-enrollment]', '    notice_at: [logon-banner]'),
    'imagery with a notice and no reason': ('    notice_at: []\n    no_notice_reason:', '    notice_at: [logon-banner]\n    no_notice_reason:'),
    # (4)
    'no authority': ('authority:\n  - 5 U.S.C. 301\n  - 10 U.S.C. 113\n  - 44 U.S.C. 3554\n', 'authority: []\n'),
    'a risk on no collection': ('    collection: service-desk\n', '    collection: help-desk\n'),
    # (5)
    'a notice nothing uses': ('notices:\n', 'notices:\n  - { id: kiosk, where: A kiosk, request_type: None, privacy_act_statement: false, disclosure: None }\n'),
    'no statement on enrollment': ('    request_type: Account Enrollment\n    privacy_act_statement: true\n    disclosure: Voluntary, though without it no KESTREL account can be created\n  - id: sponsor-request',
                                   '    request_type: Account Request\n    privacy_act_statement: true\n    disclosure: Voluntary, though without it no KESTREL account can be created\n  - id: sponsor-request'),
    'a statement without disclosure': ('    disclosure: Voluntary, though without it the request cannot be worked', '    disclosure: ""'),
    # (6)
    'a review every two years': ('  review_months: 12', '  review_months: 24'),
    'a screening of an unfiled record': ('    - record: SIA-2026-0001', '    - record: SIA-2028-0099'),
    'a screening with no decision type': ('      decision: update', '      decision: maybe'),
    # (7)
    'a missing delivery record': ('delivery: evidence/CO/CO-4/CO-4.2/CO-4.2.1/delivery-component-privacy-office.md', 'delivery: evidence/CO/CO-4/CO-4.2/CO-4.2.1/delivery.md'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'pia.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, encoding='utf-8')

if run(ORIG).returncode != 0:
    failed.append('the unchanged assessment')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failed.append(f'{name}: the text to change is not in the assessment')
        continue
    r = run(ORIG.replace(old, new, 1))
    if r.returncode == 0:
        failed.append(f'{name}: the check accepted it')
    else:
        print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'tools/privacy/check.py rejected all {len(CASES)} broken copies')
