"""Prove check.py rejects a sourcing and inspection record that breaks one of its rules.

Each case edits a copy of sources.yaml and runs the check on the copy.
Run from the repository root: python tools/provenance/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'sources.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
EXC = ("exceptions:\n  - {what: An obsolete leaf switch line card from a broker, approved: 2028-05-01, acceptance: RA-2028-005, "
       "heightened_inspection: false, ends: 2029-05-01}\n")
CASES = {
    'a hardware contract with no source': ('  microchip:\n    classes: [time-servers]\n', '  microchip-old:\n    classes: [time-servers]\n'),
    'a lapsed reseller authorization': ("authorized_until: 2029-12-31}", "authorized_until: 2028-01-31}"),
    'no authorization statement': ('  bastille:\n    classes: [rf-sensors]\n    channels:\n      - {kind: manufacturer}\n    evidence: [authorization statement, signed firmware]\n',
                                   '  bastille:\n    classes: [rf-sensors]\n    channels:\n      - {kind: manufacturer}\n    evidence: [signed firmware]\n'),
    'no firmware evidence': ('    firmware: none\n', ''),
    'a fleet source with no BOM': ('    classes: [ground-control-stations, aircraft]\n    channels:\n      - {kind: manufacturer}\n      - {kind: depot, name: "The manufacturer\'s depot exchange, for spares and repairs"}\n    evidence: [authorization statement, signed firmware, component BOM]\n',
                                   '    classes: [ground-control-stations, aircraft]\n    channels:\n      - {kind: manufacturer}\n      - {kind: depot, name: "The manufacturer\'s depot exchange, for spares and repairs"}\n    evidence: [authorization statement, signed firmware]\n'),
    'evidence after the clock': ('  manufacturer-provenance: 2028-05-12\n', '  manufacturer-provenance: 2099-05-12\n'),
    'a supported class with no source': ('    classes: [identity-servers, backup-repositories]\n', '    classes: [identity-servers]\n'),
    'a class in two sources': ('    classes: [rf-sensors]\n', '    classes: [rf-sensors, hsm]\n'),
    'a gap past due': ('    due: 2028-09-30\n', '    due: 2028-01-31\n'),
    'a gap with no Jira key': ('    jira: SCRM-17\n', ''),
    'an exception without heightened inspection': ('exceptions: []\n', EXC),
    'an inspection by an untrained team': ('{id: INSP-2028-003, class: fabric, event: baseline, by: Platform Team,', '{id: INSP-2028-003, class: fabric, event: baseline, by: Fleet Operations,'),
    'an inspection missing an indicator': ('{id: INSP-2028-004, class: time-servers, event: baseline,', '{id: INSP-2028-004, class: time-servers, event: baseline, indicators: [packaging, serial],'),
    'a quarantine not reported': ('{id: INSP-2028-007, class: rf-sensors, event: baseline, by: Platform Team, date: 2028-05-12, result: pass}',
                                  '{id: INSP-2028-007, class: rf-sensors, event: baseline, by: Platform Team, date: 2028-05-12, result: quarantined, reported: [GIDEP]}'),
    'a class in service with no inspection': ('  - {id: INSP-2028-001, class: hsm, event: baseline, by: Platform Team, date: 2028-05-12, result: pass}\n', ''),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'sources.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches its file'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True).returncode:
        failed.append('the unchanged copy')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES)} broken records rejected, and the unchanged copy passes')
