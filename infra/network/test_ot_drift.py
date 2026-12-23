"""Prove ot_drift.py finds each kind of drift and stays quiet on a device at its baseline.

The cases build captures at run time from the registers, so a new approved firmware or a
new conduit changes the expected values with them. Dates are fixed far from the demo clock.
Run from the repository root: python infra/network/test_ot_drift.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ot_drift

NOW = '2099-03-10T03:00:00Z'
RECENT = '2099-03-10T02:30:00Z'
OLD = '2099-02-01T02:30:00Z'
GOOD_STATION = dict(ot_drift.DRIFT['classes']['Ground control stations']['settings'])
PKG = 'onboard-detection 1.4.0'


def baseline_captures():
    """A capture on every path for every bench device, each at its baseline."""
    caps = []
    for d in ot_drift.OTD['devices']:
        rule = ot_drift.DRIFT['classes'][d['class']]
        zone = ot_drift.ot_normalize.resolve(host=d['id'])[2]
        for source, attrs in (('passive', rule['passive']), ('window-export', rule['window_export'])):
            if not attrs:
                continue
            a = {}
            for x in attrs:
                if x == 'firmware':
                    a[x] = ot_drift.approved_firmware(d['class']) or 'unset'
                elif x == 'protocols':
                    a[x] = sorted(ot_drift.zone_protocols(zone))
                elif x == 'model_package':
                    a[x] = PKG
                elif x == 'settings':
                    a[x] = dict(rule.get('settings') or {})
            caps.append({'device': d['id'], 'source': source, 'captured': RECENT, 'attributes': a})
    return caps


def run(caps):
    return ot_drift.run({'now': NOW, 'certified_packages': [PKG], 'captures': caps})


def edit(device, source, change):
    caps = baseline_captures()
    for c in caps:
        if c['device'] == device and c['source'] == source:
            change(c)
    return caps


CASES = {
    'aircraft firmware behind the approved version': (edit('spare-aircraft-01', 'passive', lambda c: c['attributes'].update(firmware='4.1.9')), 'firmware'),
    'an aircraft with an uncertified model package': (edit('spare-aircraft-01', 'window-export', lambda c: c['attributes'].update(model_package='onboard-detection 1.3.9')), 'model_package'),
    'a station speaking a protocol its zone does not carry': (edit('spare-gcs-01', 'passive', lambda c: c['attributes']['protocols'].append('ms-ds-smb')), 'protocols'),
    'a station with application control in audit': (edit('spare-gcs-01', 'window-export', lambda c: c['attributes']['settings'].update(application_control='audit')), 'settings.application_control'),
    'a station export missing a setting': (edit('spare-gcs-01', 'window-export', lambda c: c['attributes']['settings'].pop('usb_mass_storage')), 'settings.usb_mass_storage'),
    'a launcher with a second maintenance account': (edit('spare-lre-01', 'window-export', lambda c: c['attributes']['settings'].update(maintenance_accounts=2)), 'settings.maintenance_accounts'),
    'a terminal export older than its window allows': (edit('spare-gdt-01', 'window-export', lambda c: c.update(captured=OLD)), 'capture.window-export'),
    'a switch with no passive capture': ([c for c in baseline_captures() if c['device'] != 'bench-sw-01'], 'capture.passive'),
    'an unregistered device': (baseline_captures() + [{'device': 'rogue-01', 'source': 'passive', 'captured': RECENT, 'attributes': {}}], 'device'),
}

failed = []
quiet = run(baseline_captures())
if quiet:
    failed.append(f'devices at their baseline raised {len(quiet)} findings: {[(f["asset"], f["signature"]) for f in quiet]}')
for name, (caps, want) in CASES.items():
    out = run(caps)
    ok = len(out) == 1 and out[0]['signature'] == want and out[0]['event_type'] == 'configuration-drift' and out[0]['action'] == 'failure'
    if not ok:
        failed.append(f'{name}: {[(f["asset"], f["signature"]) for f in out]}')
    print(f"{'found' if ok else 'MISSED'}: {name}")
# A setting the hardening guide names is never pushed back: the tool only prints records.
if any('change' in k or 'push' in k for k in dir(ot_drift) if not k.startswith('_')):
    failed.append('the drift tool exposes a function that changes a device')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} kinds of drift found once each, and the fleet at its baseline raised nothing')
