"""Prove check_appetite.py rejects an appetite statement that breaks one of its rules.

Each case edits a copy of appetite.yaml and runs the check on the copy.
Run from the repository root: python tools/risk/test_check_appetite.py
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'appetite.yaml'), encoding='utf-8').read()
# The statement's own next review line, so the case follows each annual review.
NEXT = re.search(r'^  next_review: .*\n', ORIG, re.M).group(0)
CASES = {
    'a rating in no band': ('    treated: [Low, Moderate]\n', '    treated: [Low]\n'),
    'bands out of order': ('    carried: [Very Low]\n', '    carried: [Low]\n    # swapped\n'),
    'a tier with no reason': ('    why: These are the rows rated High', '    why: ""\n    note: These are the rows rated High'),
    'a High row left out of the lowest tier': ('    ccsd_rows: [6, 8, 10, 13]\n', '    ccsd_rows: [6, 8, 13]\n'),
    'a CCSD row in two tiers': ('    ccsd_rows: []\n', '    ccsd_rows: [9]\n'),
    'a CCSD row in no tier': ('    ccsd_rows: [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 18]\n', '    ccsd_rows: [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17]\n'),
    'an accepted rating in a never band': ('{ rating: Very High, flight-safety-and-keys: { by: Never carried }, elsewhere: { by: Never carried } }', '{ rating: Very High, flight-safety-and-keys: { by: Never carried }, elsewhere: { by: AO } }'),
    'an acceptor that is a person': ('  PMO ISSE:\n    title: The PMO ISSE\n', '  PMO ISSE:\n    title: Jordan Ellery, Marcus Oyelaran\n'),
    'an undefined role': ('{ rating: Low, flight-safety-and-keys: { by: AO }, elsewhere: { by: PMO ISSE } }', '{ rating: Low, flight-safety-and-keys: { by: AO }, elsewhere: { by: ISSM } }'),
    'a delegate above its ceiling': ('{ rating: Low, flight-safety-and-keys: { by: AO },', '{ rating: Low, flight-safety-and-keys: { by: PMO ISSE },'),
    'a delegation the authorization does not hold': ('    delegation: risk-acceptance\n', '    delegation: standing-acceptance\n'),
    'the top rung not the AO': ('{ rating: High, flight-safety-and-keys: { by: Never carried }, elsewhere: { by: AO, limit: for up to one year } }', '{ rating: High, flight-safety-and-keys: { by: Never carried }, elsewhere: { by: PMO ISSE } }'),
    'someone standing in for the AO': ('    authority: own\n    when_unavailable: wait\n', '    authority: own\n    when_unavailable: The program manager\n'),
    'a review already past': (NEXT, '  next_review: 2027-11-18\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'appetite.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches appetite.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_appetite.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken records passed the check')
print(f'{len(CASES)} broken records rejected')
