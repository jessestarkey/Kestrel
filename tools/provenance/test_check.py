"""Prove check.py rejects a sourcing, inspection, firmware, or disposal record that breaks a rule.

Each case edits a copy of sources.yaml, or of firmware.yaml when its name says firmware,
and runs the check on the copies.
Run from the repository root: python tools/provenance/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'sources.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
FW = open(os.path.join(HERE, 'firmware.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
DISP = ("disposals:\n  - {id: DISP-2099-001, class: hub-firewalls, asset: KHW-0102, reason: suspect counterfeit, sanitized: CS-1, "
        "destroyed: CD-1, performed_by: Owen Pritchard, verified_by: Lena Marsh, date: 2028-06-01, gidep_closed: 2028-07-01}\n")
EXC = ("exceptions:\n  - {what: An obsolete leaf switch line card from a broker, approved: 2028-05-01, acceptance: RA-2028-005, "
       "heightened_inspection: false, ends: 2029-05-01}\n")
CASES = {
    'a hardware contract with no source': ('  microchip:\n    classes: [time-servers]\n', '  microchip-old:\n    classes: [time-servers]\n'),
    'a lapsed reseller authorization': ("- {kind: reseller, name: 'Authorized reseller B, notional', authorized_until: 2030-09-30}\n    evidence: [authorization statement, signed firmware]\n    received: manufacturer-provenance\n  microchip:", "- {kind: reseller, name: 'Authorized reseller B, notional', authorized_until: 2028-01-31}\n    evidence: [authorization statement, signed firmware]\n    received: manufacturer-provenance\n  microchip:"),
    'no authorization statement': ('  bastille:\n    classes: [rf-sensors]\n    channels:\n      - {kind: manufacturer}\n    evidence: [authorization statement, signed firmware]\n',
                                   '  bastille:\n    classes: [rf-sensors]\n    channels:\n      - {kind: manufacturer}\n    evidence: [signed firmware]\n'),
    'no firmware evidence': ('    firmware: none\n', ''),
    'a fleet source with no BOM': ('    classes: [ground-control-stations, aircraft]\n    channels:\n      - {kind: manufacturer}\n      - {kind: depot, name: "The manufacturer\'s depot exchange, for spares and repairs"}\n    evidence: [authorization statement, signed firmware, component BOM]\n',
                                   '    classes: [ground-control-stations, aircraft]\n    channels:\n      - {kind: manufacturer}\n      - {kind: depot, name: "The manufacturer\'s depot exchange, for spares and repairs"}\n    evidence: [authorization statement, signed firmware]\n'),
    'evidence after the clock': ('  manufacturer-provenance: 2028-05-12\n', '  manufacturer-provenance: 2099-05-12\n'),
    'a supported class with no source': ('    classes: [identity-servers, backup-repositories]\n', '    classes: [identity-servers]\n'),
    'a class in two sources': ('    classes: [rf-sensors]\n', '    classes: [rf-sensors, hsm]\n'),
    'a gap past due': ('    due: 2030-07-31\n', '    due: 2028-01-31\n'),
    'a gap with no Jira key': ('    jira: SCRM-17\n', ''),
    'an exception without heightened inspection': ('exceptions: []\n', EXC),
    'an inspection by an untrained team': ('{id: INSP-2028-003, class: fabric, event: baseline, by: Platform Team,', '{id: INSP-2028-003, class: fabric, event: baseline, by: Fleet Operations,'),
    'an inspection missing an indicator': ('{id: INSP-2028-004, class: time-servers, event: baseline,', '{id: INSP-2028-004, class: time-servers, event: baseline, indicators: [packaging, serial],'),
    'a quarantine not reported': ('{id: INSP-2028-007, class: rf-sensors, event: baseline, by: Platform Team, date: 2028-05-12, result: pass}',
                                  '{id: INSP-2028-007, class: rf-sensors, event: baseline, by: Platform Team, date: 2028-05-12, result: quarantined, reported: [GIDEP]}'),
    'a rescan past its cadence': ('  cadence_days: 365\n  order:', '  cadence_days: 1\n  order:'),
    'a rescan with no site order': ('  order: [Each operating site, The alternate site, The data center]\n', ''),
    'a class with no disposal technique': ('    fabric: { decommissioning: datacenter-server,', '    fabric-old: { decommissioning: datacenter-server,'),
    'a disposal naming no decommissioning entry': ('    hsm: { decommissioning: hsm,', '    hsm: { decommissioning: hsm-retired,'),
    'a disposal technique that resells': ('physical: Chassis and boards crushed on site }', 'physical: Resale through an authorized broker }'),
    'a counterfeit destroyed before GIDEP closes': ('disposals: []\n', DISP),
    'firmware: a channel the source does not offer': ('class: hsm, model: nShield 5c, version: 13.6.3 (Notional), source: manufacturer,', 'class: hsm, model: nShield 5c, version: 13.6.3 (Notional), source: reseller,'),
    'firmware: the wrong method for the evidence': ('class: time-servers, model: SyncServer S650, version: 5.2 (Notional), source: manufacturer, method: signature,', 'class: time-servers, model: SyncServer S650, version: 5.2 (Notional), source: manufacturer, method: hash,'),
    'firmware: a fleet model off its approved version': ('model: KUAS-200 air vehicle, version: 4.2.1,', 'model: KUAS-200 air vehicle, version: 4.1.9,'),
    'firmware: a class in service with no record': ('version: 4.8 (Notional), source: manufacturer, method: signature, result: verified,', 'version: 4.8 (Notional), source: manufacturer, method: signature, result: rejected,'),
    'firmware: a key with no updatable firmware': ('class: rf-sensors, model: Bastille sensor,', 'class: security-keys, model: Bastille sensor,'),
}

# A class whose every inspection line is removed, baseline and rescans alike.
NO_INSPECTION = 'class: security-keys, event:'

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path, fpath = os.path.join(tmp, 'sources.yaml'), os.path.join(tmp, 'firmware.yaml')
    for name, (old, new) in CASES.items():
        src = FW if name.startswith('firmware:') else ORIG
        assert src.count(old) == 1, f'{name}: the case no longer matches its file'
        open(path, 'w', encoding='utf-8').write(ORIG if src is FW else ORIG.replace(old, new))
        open(fpath, 'w', encoding='utf-8').write(FW.replace(old, new) if src is FW else FW)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path, fpath], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(path, 'w', encoding='utf-8').write(''.join(l for l in ORIG.splitlines(True) if NO_INSPECTION not in l))
    open(fpath, 'w', encoding='utf-8').write(FW)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path, fpath], capture_output=True, text=True)
    if r.returncode == 0 or 'security-keys: in service with no inspection' not in r.stdout:
        failed.append('a class in service with no inspection')
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: a class in service with no inspection")
    open(path, 'w', encoding='utf-8').write(ORIG)
    open(fpath, 'w', encoding='utf-8').write(FW)
    if subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path, fpath], capture_output=True).returncode:
        failed.append('the unchanged copy')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES) + 1} broken records rejected, and the unchanged copy passes')
