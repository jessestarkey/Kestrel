"""Reconcile what the passive sensors observe with the OT asset inventory. DI-1.2.3, under
CMP Section 1.

The inventory sync runs this each hour with the Central Management Console's asset export
and Fleet Operations' fleet records. It sorts every ground segment device and aircraft into
one of:
  matched     observed, and registered in infra/identity/ot-devices.yaml
  unmanaged   observed but registered nowhere, so Fleet Operations is ticketed and the
              Security Team told, since an unrecorded device on a site network is either
              unmanaged equipment or an impostor (CM-8(3))
  not_seen    registered on a connected class at a watched site, but not observed for
              longer than the window, so Fleet Operations confirms it was removed or
              looks for a coverage gap
  drift       observed with a firmware version the traffic carries that differs from
              the inventory's record, so the next maintenance window's record is checked
and writes the inventory upserts: a Ground segment device keyed by hardware address, and
an Aircraft keyed by tail number. Firmware is taken from the traffic only where the sensor
register says the traffic carries it, and otherwise from the named Fleet Operations record.

Run: python infra/inventory/ot_reconcile.py <guardian-assets.json> <fleet-records.json> <now ISO time>
"""
import datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
OTD = load('infra', 'identity', 'ot-devices.yaml')
SENSORS = load('infra', 'network', 'ot-sensors.yaml')
# A registered device unobserved for this long is reported. A full day covers a site that
# flies one shift, since stations and terminals stay powered between missions.
NOT_SEEN_HOURS = 24


def ts(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))


def reconcile(observed, fleet, now, devices=None, classes=None, sensors=None):
    devices = devices if devices is not None else OTD['devices']
    classes = {c['class']: c for c in (classes if classes is not None else OTD['classes'])}
    fp = (sensors or SENSORS)['fingerprints']
    sites = {s['site'] for s in (sensors or SENSORS)['sensors']}
    reg = {d['mac'].lower(): d for d in devices}
    tails = {a['tail']: a for a in fleet}
    out = {'matched': [], 'unmanaged': [], 'not_seen': [], 'drift': [], 'upserts': []}
    seen = set()
    for a in observed:
        mac = str(a.get('mac_address', '')).lower()
        d = reg.get(mac)
        if not d:
            out['unmanaged'].append({'mac': mac, 'ip': a.get('ip'), 'site': a.get('site'), 'first_seen': a.get('first_seen')})
            continue
        if a.get('last_seen') and now - ts(a['last_seen']) > datetime.timedelta(hours=NOT_SEEN_HOURS):
            continue
        seen.add(mac)
        out['matched'].append(d['id'])
        cls = d['class']
        firmware_from = ((fp.get(cls) or {}).get('firmware') or {}).get('from')
        held = d.get('firmware')
        if firmware_from == 'passive' and a.get('firmware_version') and held and a['firmware_version'] != held:
            out['drift'].append({'device': d['id'], 'observed': a['firmware_version'], 'recorded': held})
        out['upserts'].append({'type': 'Ground segment device', 'key': mac, 'name': d['id'], 'class': cls,
                               'zone': classes.get(cls, {}).get('zone'), 'site': a.get('site'),
                               'firmware': a.get('firmware_version') if firmware_from == 'passive' and a.get('firmware_version') else held,
                               'firmware_source': firmware_from, 'last_seen': a.get('last_seen')})
        # An aircraft on the ground network carries its tail number in telemetry, which
        # the inventory keys aircraft by, so it is reconciled each time it connects.
        tail = a.get('tail_number')
        if tail:
            rec = tails.get(tail)
            if not rec:
                out['unmanaged'].append({'mac': mac, 'tail_number': tail, 'site': a.get('site'), 'first_seen': a.get('first_seen')})
            else:
                out['upserts'].append({'type': 'Aircraft', 'key': tail, 'software': a.get('firmware_version') or rec.get('software'),
                                       'last_connected': a.get('last_seen'), 'station': a.get('site')})
                if a.get('firmware_version') and rec.get('software') and a['firmware_version'] != rec['software']:
                    out['drift'].append({'device': tail, 'observed': a['firmware_version'], 'recorded': rec['software']})
    for mac, d in reg.items():
        c = classes.get(d['class'], {})
        if mac in seen or c.get('connected') is False or c.get('excluded'):
            continue
        if d.get('site', 'bench') in sites:
            out['not_seen'].append(d['id'])
    out['matched'].sort()
    out['not_seen'].sort()
    return out


if __name__ == '__main__':
    obs = json.load(open(sys.argv[1], encoding='utf-8'))
    fleet = json.load(open(sys.argv[2], encoding='utf-8'))
    print(json.dumps(reconcile(obs, fleet, ts(sys.argv[3])), indent=1))
