"""Prove check.py rejects a broken ASD STIG mapping. AP-3.3.1 to AP-3.3.3.

Each case writes an edited copy of mapping.yaml beside it and expects the check to fail.
Run from the repository root: python infra/policy/asd-stig/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'mapping.yaml'), encoding='utf-8').read()
SQLI = '  APSC-DV-002540: { status: met, by: [APR-011, CS-R02], check: automated, sources: { cwe: [89] } }\n'
TRAINING = '  APSC-DV-003400: { status: met, by: [training], check: manual }\n'
CASES = {
    'a rule DISA publishes left unmapped': (SQLI, ''),
    'a rule DISA never published': (SQLI, SQLI + '  APSC-DV-009990: { status: met, by: [APR-011], check: manual }\n'),
    'a met rule naming nothing': (TRAINING, '  APSC-DV-003400: { status: met, by: [], check: manual }\n'),
    'a requirement the register does not hold': (TRAINING, '  APSC-DV-003400: { status: met, by: [APR-999], check: manual }\n'),
    'a runtime setting the baseline does not hold': (TRAINING, '  APSC-DV-003400: { status: met, by: [RB-99], check: manual }\n'),
    'a coding standard rule that does not exist': (SQLI, SQLI.replace('CS-R02', 'CS-R99')),
    'an implementation not listed': (TRAINING, TRAINING.replace('[training]', '[training, wishful-thinking]')),
    'an automated rule with no source': (SQLI, '  APSC-DV-002540: { status: met, by: [APR-011, CS-R02], check: automated }\n'),
    'an automated rule reading a setting that does not exist': (SQLI, SQLI.replace('{ cwe: [89] }', '{ cwe: [89], runtime: [RB-42] }')),
    'a manual rule the scan could pass': (TRAINING, TRAINING.replace('check: manual }', 'check: manual, sources: { cwe: [20] } }')),
    'a check that is neither': (TRAINING, TRAINING.replace('check: manual', 'check: someday')),
    'a not applicable rule with no rationale': ("    rationale: 'First-party applications accept OpenID Connect tokens from Entra ID and exchange JSON over TLS. None produces or consumes SOAP messages, WS-Security headers, or SAML assertions. A new one is remapped before it is built.'\n  # CAT I: Validity",
                                                "    rationale: ''\n  # CAT I: Validity"),
    'a deviation with no compensating control': ("    compensating_control: 'The firewalls inspect IPv6 and every allow rule names an IPv4 address, so no IPv6 traffic reaches an application. A move to dual-stack goes through the CMP with its tests.'\n",
                                                 "    compensating_control: ''\n"),
    'a deviation already expired': ('    expires: 2029-06-30\n  # CAT II: The application must not be hosted', '    expires: 2028-01-01\n  # CAT II: The application must not be hosted'),
    'a deviation running more than a year': ('    expires: 2029-06-30\n  # CAT II: The application must not be hosted', '    expires: 2031-06-30\n  # CAT II: The application must not be hosted'),
    'a deviation on a decision the board never made': ('    decision: CCB-PENDING\n    approved: DATE-PENDING\n    expires: 2029-06-30\n  # CAT II: The application must not be hosted',
                                                      '    decision: CCB-2027-999\n    approved: 2027-12-01\n    expires: 2028-11-30\n  # CAT II: The application must not be hosted'),
    'an implementation whose file is gone': ('ref: infra/identity/training.yaml }', 'ref: infra/identity/training-old.yaml }'),
    'an implementation no rule names': (TRAINING, '  APSC-DV-003400: { status: met, by: [cmp], check: manual }\n'),
    'a CAT II that would not block': ('severity: { CAT I: Critical, CAT II: High, CAT III: Low }', 'severity: { CAT I: Critical, CAT II: Medium, CAT III: Low }'),
    'a category off the gate scale': ('severity: { CAT I: Critical, CAT II: High, CAT III: Low }', 'severity: { CAT I: Critical, CAT II: High, CAT III: Trivial }'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches mapping.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken mappings passed the check')
print(f'{len(CASES)} broken mappings rejected')
