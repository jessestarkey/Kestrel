"""Prove ot_reconcile.py sorts observed and registered OT assets correctly. DI-1.2.3.

The cases run against the real OT device register and sensor register, with an observed
export and fleet records built here, so the register's own devices are the expected
matches. Times are far in the future, so the test never depends on the demo clock.
Run from the repository root: python infra/inventory/test_ot_reconcile.py
"""
import datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ot_reconcile as r

NOW = datetime.datetime(2099, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
RECENT, STALE = '2099-01-01T11:00:00Z', '2098-12-30T11:00:00Z'
REG = {d['id']: d for d in r.OTD['devices']}


def seen(dev, **kw):
    return {'mac_address': REG[dev]['mac'].upper(), 'ip': '10.99.0.1', 'site': 'bench', 'last_seen': RECENT, **kw}


every = [seen(d) for d in REG if d != 'spare-aircraft-01'] + [seen('spare-aircraft-01', tail_number='KS-001', firmware_version='4.2.1')]
fleet = [{'tail': 'KS-001', 'software': '4.2.1'}]
out = r.reconcile(every, fleet, NOW)
failed = []


def expect(name, cond):
    print(f"{'ok' if cond else 'WRONG'}: {name}")
    if not cond:
        failed.append(name)


expect('every registered bench device observed is matched', out['matched'] == sorted(REG))
expect('nothing is unmanaged, unseen, or drifting when all agree', not out['unmanaged'] and not out['not_seen'] and not out['drift'])
expect('the aircraft is upserted by tail number', any(u['type'] == 'Aircraft' and u['key'] == 'KS-001' for u in out['upserts']))
expect('every device is upserted by hardware address', len([u for u in out['upserts'] if u['type'] == 'Ground segment device']) == len(REG))

o = r.reconcile(every + [{'mac_address': '02:4B:53:99:99:99', 'ip': '10.99.0.9', 'site': 'bench', 'last_seen': RECENT}], fleet, NOW)
expect('an unrecorded device is unmanaged', [u['mac'] for u in o['unmanaged']] == ['02:4b:53:99:99:99'])

o = r.reconcile([a for a in every if a['mac_address'].lower() != REG['spare-lre-01']['mac']], fleet, NOW)
expect('a registered device missing from the export is not seen', o['not_seen'] == ['spare-lre-01'])

o = r.reconcile([dict(a, last_seen=STALE) if a['mac_address'].lower() == REG['spare-gdt-01']['mac'] else a for a in every], fleet, NOW)
expect('a registered device last seen over a day ago is not seen', o['not_seen'] == ['spare-gdt-01'] and 'spare-gdt-01' not in o['matched'])

o = r.reconcile(every, [{'tail': 'KS-002', 'software': '4.2.1'}], NOW)
expect('an aircraft whose tail the fleet records lack is unmanaged', [u.get('tail_number') for u in o['unmanaged']] == ['KS-001'])

o = r.reconcile(every, [{'tail': 'KS-001', 'software': '4.1.0'}], NOW)
expect('telemetry software that differs from the fleet record is drift', o['drift'] == [{'device': 'KS-001', 'observed': '4.2.1', 'recorded': '4.1.0'}])

o = r.reconcile([dict(a, firmware_version='9.9') if a['mac_address'].lower() == REG['spare-gcs-01']['mac'] else a for a in every], fleet, NOW)
expect('a station firmware value is not drift, since stations take firmware from records', not o['drift'])

devs = r.OTD['devices'] + [{'id': 'pp-ws-01', 'class': 'Payload processing workstation', 'mac': '02:4b:53:00:08:01', 'switch_port': 'x'}]
o = r.reconcile(every, fleet, NOW, devices=devs)
expect('a device of an unconnected class is never reported unseen', 'pp-ws-01' not in o['not_seen'])

devs = r.OTD['devices'] + [{'id': 'os9-gcs-01', 'class': 'Ground control stations', 'mac': '02:4b:53:09:02:01', 'switch_port': 'x', 'site': 'os9'}]
o = r.reconcile(every, fleet, NOW, devices=devs)
expect('a device at a site no sensor watches is not reported unseen', 'os9-gcs-01' not in o['not_seen'])

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('12 reconciliation cases behave as the register says')
