"""Prove check_supply_chain_risk.py rejects an assessment, map, or finding that breaks a rule.

Each case edits a copy of supply-chain-risk.yaml and runs the check on the copy. Cases
match stable keys, never a placeholder the coordinator fills. The check reads only the
latest assessment, so a case whose text an earlier assessment repeats edits the latest.
Run from the repository root: python tools/suppliers/test_check_supply_chain_risk.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_supply_chain_risk.py')
ORIG = open(os.path.join(HERE, 'supply-chain-risk.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
CASES = {
    'a Tier 1 supplier left out': ('      pomerium:\n        origin: United States.\n', '      pomerium-gone:\n        origin: United States.\n'),
    'a factor unanswered': ('        practice: CMMC Level 2, with testers re-vetted by the PSO.\n', ''),
    'a wrong rating': ('        likelihood: 1\n        impact: 4\n        rating: Low\n        findings: [SCRM-22]\n',
                       '        likelihood: 1\n        impact: 4\n        rating: Very Low\n        findings: [SCRM-22]\n'),
    'a finding no register holds': ('        findings: [SCRM-26]\n', '        findings: [SCRM-99]\n'),
    'an assessment past its cadence': ('  - id: SCRA-2029\n    date: 2029-12-14\n', '  - id: SCRA-2029\n    date: 2020-01-15\n'),
    'a dependency the analysis names left unmapped': ('    Documentation platform:\n', '    Documentation site:\n'),
    'an extra entry serving nothing': ('      serves: [Collecting and ingesting data]\n', ''),
    'a criticality restated in the map': ('    Firewall rule base:\n      suppliers: [palo-alto]\n', '    Firewall rule base:\n      criticality: mission-critical\n      suppliers: [palo-alto]\n'),
    'an invisible subtier with no finding': ('        - { what: The staging servers\' hardware, visibility: none, finding: SCRM-17 }\n',
                                             '        - { what: The staging servers\' hardware, visibility: none }\n'),
    'a concentration the map does not show': ('    - { criterion: shared-supplier, subject: Red Hat, finding: SCRM-19 }\n',
                                              '    - { criterion: shared-supplier, subject: Red Hat, finding: SCRM-19 }\n    - { criterion: shared-supplier, subject: JFrog, finding: SCRM-19 }\n'),
    'a concentration left unrecorded': ('    - { criterion: single-source, subject: PKI and HSMs, finding: SCRM-22 }\n', ''),
    'a country of concern unrecorded': ('source: Entrust\'s own manufacturing, country: United Kingdom }', 'source: Entrust\'s own manufacturing, country: China }'),
    'an open finding past its target': ('    target: 2030-06-30\n', '    target: 2028-01-31\n'),
    'a closure outside the list': ('    closure: compensating control\n    closed: 2028-12-30\n  - id: SCRM-19\n',
                                   '    closure: overtaken by events\n    closed: 2028-12-30\n  - id: SCRM-19\n'),
    'a keys risk carried without treatment': ('    ccsd_rows: [1]\n', '    ccsd_rows: [6]\n'),
    'a Moderate finding with no register entry': ('    ccsd_rows: [1, 11]\n    likelihood: 2\n    impact: 2\n    rating: Low\n',
                                                  '    ccsd_rows: [1, 11]\n    likelihood: 3\n    impact: 3\n    rating: Moderate\n'),
}

LATEST = ORIG.rindex('  - id: SCRA-')


def edit(old, new):
    """Apply a case once, to the latest assessment when an earlier one repeats the text."""
    n = ORIG.count(old)
    if n == 1:
        return ORIG.replace(old, new)
    at = ORIG.rindex(old)
    assert n == 2 and ORIG.index(old) < LATEST <= at, 'the case matches outside the latest assessment'
    return ORIG[:at] + new + ORIG[at + len(old):]


failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'supply-chain-risk.yaml')
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) in (1, 2), f'{name}: the case no longer matches its file'
        open(path, 'w', encoding='utf-8').write(edit(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
        failed.append('the unchanged copy')
finally:
    if os.path.exists(path):
        os.remove(path)
    os.rmdir(tmp)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES)} broken records rejected, and the unchanged copy passes')
