"""Prove check_ppsm.py rejects a PPS baseline that breaks one of its rules.

Each case edits a copy of ppsm.yaml and runs the check on the copy.
Run from the repository root: python infra/network/test_check_ppsm.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ppsm.yaml'), encoding='utf-8').read()
CASES = {
    'a boundary rule left unregistered': ('    rules: [f29-time]\n', '    rules: []\n    circuits: [dc-a]\n'),
    'an entry naming a rule that is gone': ('    rules: [inbound-to-the-edge]\n    flows: [F7, F14, F15, F17, F37, F38, F40, F44]\n    justification: Every user',
                                            '    rules: [inbound-to-the-edge, f99-retired]\n    flows: [F7, F14, F15, F17, F37, F38, F40, F44]\n    justification: Every user'),
    'an entry at a boundary its rule does not cross': ('    rules: [f29-time]\n    flows: [F29]\n', '    rules: [f29-time, f30-mirror-to-package-sources]\n    flows: [F29, F30]\n'),
    'flows its rules do not carry': ('    flows: [F11, F29, F31]\n', '    flows: [F11, F29]\n'),
    'a port its application does not use': ('    port: 123\n', '    port: 1123\n'),
    'two entries for one port': ('    boundary: disn-dc\n    direction: outbound\n    rules: [f29-time]', '    boundary: disn-dc\n    direction: outbound\n    rules: [f29-time]\n    # duplicate below'),
    'a circuit with no ESP entry': ('    applications: [ipsec-esp]\n    boundary: circuits\n    direction: both\n    circuits: [dc-a, dc-b, alt-a]\n',
                                    '    applications: [ipsec-esp]\n    boundary: circuits\n    direction: both\n    circuits: [dc-a, dc-b]\n'),
    'a circuit that does not exist': ('    applications: [ike]\n    boundary: circuits\n    direction: both\n    circuits: [dc-a, dc-b, alt-a]\n',
                                      '    applications: [ike]\n    boundary: circuits\n    direction: both\n    circuits: [dc-a, dc-b, alt-a, alt-b]\n'),
    'a boundary flow with no cover': ('  - flow: F28\n', '  - flow: F27\n'),
    'a pending registration overdue': ('    needed_by: 2028-12-31\n', '    needed_by: 2028-01-31\n'),
    'an owner the SIP does not assign': ('    owner: Security Team\n    cal: permitted-with-mitigation\n', '    owner: The CSSP\n    cal: permitted-with-mitigation\n'),
    'a banned service approved': ('    owner: Platform Team\n    cal: permitted\n  - id: PPS-09', '    owner: Platform Team\n    cal: banned\n  - id: PPS-09'),
    'a mitigation category with no mitigation': ('    mitigation: Only from the time segment to the two named DoD servers, never from any other host\n', ''),
    'a registration with no date': ('  registered: DATE-PENDING\n', '  registered: ""\n'),
    'a baseline with no decision': ('  decision: CCB-PENDING\n', '  decision: ""\n'),
}
# Two entries for one port needs a second entry, so that case appends a copy of PPS-07.
DUP = ('  - id: PPS-07b\n    service: NTP\n    protocol: udp\n    port: 123\n    applications: [ntp]\n    boundary: disn-dc\n'
       '    direction: outbound\n    rules: [f29-time]\n    flows: [F29]\n    justification: x\n    owner: Platform Team\n    cal: permitted\n')

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'ppsm.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches ppsm.yaml'
        text = ORIG.replace(old, new)
        if name == 'two entries for one port':
            text = text.replace('\n# Flows that cross the boundary', DUP + '\n# Flows that cross the boundary')
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ppsm.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
