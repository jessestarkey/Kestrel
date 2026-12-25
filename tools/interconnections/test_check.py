"""Prove check.py rejects a register that breaks one of its rules.

Each case edits a copy of agreements.yaml and runs the check on the copy.
Run from the repository root: python tools/interconnections/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'agreements.yaml'), encoding='utf-8').read()
# The comment each signed agreement carries since its renewal at the 2029 annual review.
RENEWED = ('    # Renewed at the 2028 and 2029 annual reviews with no change to the terms, after the\n'
           '    # counterpart revalidated its side and its onward exchanges. The 2028 renewal was on\n'
           '    # 2028-12-28, and renewed holds the latest.\n')
CASES = {
    'a boundary flow with no cover': ('    flows: [F28]\n', '    flows: []\n'),
    'a flow the system description lacks': ('    flows: [F37]\n', '    flows: [F37, F99]\n'),
    'an agreement with no onward exchanges': ('    onward: None. KESTREL only queries status.\n', ''),
    'a rule the rule base lacks': ('    rules: [f29-paging]\n', '    rules: [f29-pager]\n'),
    'a rule carrying none of its flows': ('    rules: [f29-dns-threat-feed]\n', '    rules: [f29-dns-threat-feed, f42-key-import]\n'),
    'a flow with no rule': ('    flows: [F12, F13]\n    rules: [f12-f13-cds-provider, f13-cds-to-feedback-endpoints]\n', '    flows: [F12, F13]\n    rules: [f13-cds-to-feedback-endpoints]\n'),
    'a signed agreement with one signatory': ('    signatories: [Dana Whitfield, Graham Osei (Notional), parent organization CIO]\n', '    signatories: [Dana Whitfield]\n'),
    'a review more than a year out': ('contracts officer (Notional)]\n    status: signed\n' + RENEWED + '    signed: 2027-12-30\n    renewed: 2029-12-28\n    review_due: 2030-12-28\n', 'contracts officer (Notional)]\n    status: signed\n' + RENEWED + '    signed: 2027-12-30\n    renewed: 2029-12-28\n    review_due: 2031-01-31\n'),
    'a renewal after the clock': ('contracts officer (Notional)]\n    status: signed\n' + RENEWED + '    signed: 2027-12-30\n    renewed: 2029-12-28\n    review_due: 2030-12-28\n', 'contracts officer (Notional)]\n    status: signed\n' + RENEWED + '    signed: 2027-12-30\n    renewed: 2099-01-15\n    review_due: 2030-12-28\n'),
    'a drafted agreement with no gate': ('    gate: The partner\'s root certificate stays out of the edge\'s trust store, so no one from Partner Nation B can sign in, until the MOA is signed.\n', ''),
    'a lapsed agreement whose rule stays open': ("account manager (Notional)]\n    status: signed\n", "account manager (Notional)]\n    status: expired\n"),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'agreements.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches agreements.yaml'
        text = ORIG.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
