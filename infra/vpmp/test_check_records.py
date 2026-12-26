"""Prove check_records.py rejects broken exception and directive registers.

The exception cases run against a sample exception and a sample acceptance written to a
temporary directory, so the real registers stay as they are. The directive cases edit a
copy of directives.yaml. Every run passes a fixed date, never today's.
Run from the repository root: python infra/vpmp/test_check_records.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
AS_OF = '2028-04-05'
ACCEPTANCE = """acceptances:
  - id: ACC-2028-900
    request: RACC-90
    source: { kind: Vulnerability, ref: VULN-412, finding: CVE-2028-0001 }
    risk: A sample residual risk.
    owner: IT Operations
    blocks: IT Operations
    ccsd_rows: [11]
    likelihood: 3
    impact: 5
    rating: High
    scored_by: Marcus Oyelaran
    compensating: [A sample measure]
    ends_when: The vendor ships a fix
    requested: 2028-04-01
    granted_by: AO
    decided: 2028-04-02
    expires: 2028-12-31
    status: granted
    reviews: []
    extensions: []
    reopened: null
"""
EXCEPTION = """exceptions:
  - id: VEX-2028-001
    ticket: VULN-412
    cve: CVE-2028-0001
    assets: [dc-app-01]
    tier: 14-day
    deadline: 2028-04-10
    acceptance: ACC-2028-900
    poam: POAM-2028-009
    requested: 2028-04-01
    review_by: 2028-06-30
"""
EXC_CASES = {
    'an exception requested after its deadline': ('    requested: 2028-04-01\n    review_by', '    requested: 2028-04-11\n    review_by'),
    'an exception with no POA&M item': ('    poam: POAM-2028-009\n', '    poam: none\n'),
    'an exception on an acceptance that does not exist': ('    acceptance: ACC-2028-900\n', '    acceptance: ACC-2028-901\n'),
    'an exception on another ticket\'s acceptance': ('    ticket: VULN-412\n', '    ticket: VULN-413\n'),
    'a High exception reviewed after 90 days': ('    review_by: 2028-06-30\n', '    review_by: 2028-07-15\n'),
    'an exception on an asset the inventory lacks': ('    assets: [dc-app-01]\n', '    assets: [dc-app-09]\n'),
    'an exception in a tier the VPMP lacks': ('    tier: 14-day\n', '    tier: 30-day\n'),
}
DIRECTIVES = open(os.path.join(HERE, 'directives.yaml'), encoding='utf-8').read()
DIR_CASES = {
    'a directive met after its date': ('    compliant_on: 2028-03-04\n', '    compliant_on: 2028-03-10\n'),
    'an open directive past its date': ('    status: compliant\n    compliant_on: 2028-03-04\n', '    status: open\n'),
    'a directive on an asset the inventory lacks': ('dc-pvwa-01]', 'dc-pvwa-09]'),
    'an affected directive marked not applicable': ('    status: compliant\n    compliant_on: 2028-03-21\n', '    status: not applicable\n'),
    'a directive never reported': ('    reported: [2028-03-10]\n', '    reported: []\n'),
    # The February entry moved to January leaves February 2028 with no directive.
    'a calendar month with no directive': ('    received: 2028-02-16\n', '    received: 2028-01-16\n'),
    'an extension with no POA&M item': ('    status: compliant\n    compliant_on: 2028-03-21\n',
                                        '    status: extended\n    extension: { by: the directive authority, until: 2028-05-30 }\n'),
}


def run(tmp, exceptions, directives):
    e, d, a = (os.path.join(tmp, n) for n in ('exceptions.yaml', 'directives.yaml', 'acceptances.yaml'))
    open(e, 'w', encoding='utf-8').write(exceptions)
    open(d, 'w', encoding='utf-8').write(directives)
    open(a, 'w', encoding='utf-8').write(ACCEPTANCE)
    return subprocess.run([sys.executable, os.path.join(HERE, 'check_records.py'), '--exceptions', e, '--directives', d,
                           '--acceptances', a, '--as-of', AS_OF], capture_output=True, text=True)


failed = []
with tempfile.TemporaryDirectory() as tmp:
    r = run(tmp, EXCEPTION, DIRECTIVES)
    if r.returncode:
        failed.append('the sound sample')
    print('accepted: the sound sample' if not r.returncode else f'REJECTED: the sound sample\n{r.stdout}')
    for name, (old, new) in EXC_CASES.items():
        assert EXCEPTION.count(old) == 1, name
        r = run(tmp, EXCEPTION.replace(old, new), DIRECTIVES)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    for name, (old, new) in DIR_CASES.items():
        assert DIRECTIVES.count(old) == 1, name
        r = run(tmp, EXCEPTION, DIRECTIVES.replace(old, new))
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: ' + ', '.join(failed))
print(f'{len(EXC_CASES) + len(DIR_CASES)} broken registers rejected, and the sound sample accepted')
