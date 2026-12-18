"""Prove check.py rejects a register that breaks one of its rules.

Each case edits a copy of providers.yaml and runs the check on the copy.
Run from the repository root: python tools/inherited/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'providers.yaml'), encoding='utf-8').read()
CASES = {
    'a provider the SCTM cites is missing': ('  pki:\n    name: DoD PKI\n', '  pki-old:\n    name: DoD PKI\n'),
    'an expired authorization': ('    expires: 2031-04-03\n', '    expires: 2027-04-15\n'),
    'a provider not verified this quarter': ('    last_verified: 2028-07-07\n    crm: { version: 2026.1', '    last_verified: 2027-03-01\n    crm: { version: 2026.1'),
    'a lapsed status': ('    granted: 2026-02-20\n    expires: 2029-02-20\n    status: current', '    granted: 2026-02-20\n    expires: 2029-02-20\n    status: suspended'),
    'a cloud service with no CRM integrated': ('    crm: { version: 2027.2, integrated: 2027-07-14 }\n', ''),
    'an open item with no owner': ('    needed_by: 2028-07-01\n    owner: ML Team, with the ISSM\n', '    needed_by: 2028-07-01\n'),
    'an item blocking an unknown outcome': ('    blocks: DE-1.1\n', '    blocks: DE-9.9\n'),
    'a confirmed item with no result': ('    result: Available in both US Gov regions\n', ''),
    'an overdue item with no fallback': ('    fallback: Enforce FQDN egress only', '    plan_b: Enforce FQDN egress only'),
    'a provider with no reciprocity terms': ('  - id: dod-pki\n    provider: pki\n', '  - id: dod-pki\n'),
    'an instrument not in the agreement register': ('    instrument: KESTREL-ISA-2027-02\n', '    instrument: KESTREL-ISA-2027-99\n'),
    'joint terms with no path to the other side': ('      to_them: Every SIA that touches software', '      to_them: None. Every SIA that touches software'),
    'joint terms with no notice': ('    notice_days: 30\n    recorded: DATE-PENDING\n\n  - id: alternate-site', '    notice_days: 0\n    recorded: DATE-PENDING\n\n  - id: alternate-site'),
    'terms with no conditions from the other side': ('      other: [The relying party terms of the agreement]\n', ''),
    'terms recorded after the demo clock': ('    recorded: DATE-PENDING\n\n  # Not a provider', '    recorded: 2099-01-01\n\n  # Not a provider'),
    'an unknown kind of terms': ("    kind: joint\n    authority: The program's airworthiness", "    kind: mutual\n    authority: The program's airworthiness"),
    'an overdue item parked past the next quarter': ('    needed_by: 2027-12-15\n    owner: Platform Team\n    chased: 2028-06-30\n    follow_up: 2028-09-30', '    needed_by: 2027-12-15\n    owner: Platform Team\n    chased: 2028-06-30\n    follow_up: 2028-12-15'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'providers.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches providers.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
