"""Prove ot_normalize.py maps each ground segment format onto the common schema.
DE-2.8.2 and DE-2.8.3.

Each case is a line in one format, as a station, an appliance, or the payload workstation
would write it, with the fields its record must carry. Every record must also carry every
required schema field with an allowed event type and action.
Run from the repository root: python infra/network/test_ot_normalize.py
"""
import datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ot_normalize as n

NOW = datetime.datetime(2099, 3, 2, 12, 0, tzinfo=datetime.timezone.utc)
SD = n.REG['sd_id']
CASES = [
    ('a station sign-in', 'station', f'<86>1 2099-03-02T10:15:30.120Z spare-gcs-01 gcs-auth 2211 AUTH [{SD} event="logon" user="RAMAN.PRIYA" result="ok" src="spare-gcs-01"] operator signed in',
     {'event_type': 'authentication', 'action': 'success', 'user': 'RAMAN.PRIYA', 'asset': 'spare-gcs-01', 'asset_class': 'Ground control stations', 'zone': 'stations', 'time': '2099-03-02T10:15:30.120Z'}),
    ('a refused software load', 'station', f'<84>1 2099-03-02T10:20:00.000Z spare-gcs-01 gcs-loader 2211 LOAD [{SD} event="load" result="deny" dest="spare-aircraft-01"] package signature invalid',
     {'event_type': 'software-load', 'action': 'denied', 'dest': 'spare-aircraft-01', 'asset': 'spare-gcs-01'}),
    ('a device named only by its hardware address', 'station', f'<86>1 2099-03-02T10:21:00.000Z lre-ctl gcs-auth - - [{SD} event="config" result="fail" mac="02:4B:53:00:03:01"] write refused',
     {'event_type': 'configuration-change', 'action': 'failure', 'asset': 'spare-lre-01', 'zone': 'launch-recovery'}),
    ('a device the register does not hold', 'station', f'<86>1 2099-03-02T10:22:00.000Z stranger-01 app - - [{SD} event="logon" result="ok"] hello',
     {'asset': 'unresolved', 'asset_class': 'unresolved', 'zone': 'unresolved'}),
    ('a station line with an unknown event', 'station', f'<86>1 2099-03-02T10:22:00.000Z spare-gcs-01 app - - [{SD} event="dance" result="ok"] x',
     {'signature': 'unparsed', 'action': 'unknown'}),
    ('a BSD syslog sign-in failure', 'rfc3164', '<38>Mar  2 09:00:01 gs-spares-nios-02 sshd[411]: login failed for admin',
     {'event_type': 'authentication', 'action': 'failure', 'asset': 'gs-spares-nios-02', 'time': '2099-03-02T09:00:01.000Z'}),
    ('a BSD syslog line from late last year', 'rfc3164', '<38>Dec 31 23:59:59 gs-spares-nios-01 ntpd: config reloaded',
     {'event_type': 'configuration-change', 'time': '2098-12-31T23:59:59.000Z'}),
    ('a legacy workstation sign-in', 'fixed-width', '20990302101500pp-ws-01        GARCIA.LUIS     0100SOperator logged in',
     {'event_type': 'authentication', 'action': 'success', 'user': 'GARCIA.LUIS', 'asset': 'unresolved', 'format': 'fixed-width', 'time': '2099-03-02T10:15:00.000Z'}),
    ('a legacy record with an unknown code', 'fixed-width', '20990302101500pp-ws-01        GARCIA.LUIS     9999SOdd',
     {'signature': 'unparsed'}),
    ('a truncated legacy record', 'fixed-width', '2099030210', {'signature': 'unparsed'}),
    ('a line in no format', 'station', 'garbage', {'signature': 'unparsed', 'format': 'station'}),
]

failed = []
schema = n.REG['schema']
for name, fmt, line, want in CASES:
    r = n.normalize(fmt, line, 'bench', NOW)
    bad = {k: (r.get(k), v) for k, v in want.items() if r.get(k) != v}
    missing = [k for k in schema['required'] if k not in r]
    if r['event_type'] not in schema['event_types'] or r['action'] not in schema['actions']:
        bad['enum'] = (r['event_type'], r['action'])
    if bad or missing or len(r.get('raw_sha256', '')) != 64:
        failed.append(name)
        print(f'WRONG: {name}: {bad} missing {missing}')
    else:
        print(f'mapped: {name}')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} lines mapped onto the common schema')
