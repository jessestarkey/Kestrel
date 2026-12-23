"""Compare the fleet's captured configuration with its baseline. DI-4.7.1 and DI-4.7.2,
under ot-drift.yaml and CMP Section 4.

The relays run this every 15 minutes over each device's latest capture on each path,
which they keep from the passive records and the window exports. Each capture is {device,
source, captured, attributes}, where source is passive or window-export. The script prints one record on the
OT schema for each difference it finds, as event type configuration-drift, which the
relays forward as kestrel:ot:event. It never contacts a device and never changes one.
Four comparisons are made, as ot-drift.yaml sets for each class:
  firmware       the approved version in ot-baselines.yaml
  protocols      the applications the zone model's active conduits carry for the zone
  model_package  the certified packages the edge release path publishes
  settings       the values ot-drift.yaml takes from the class's hardening guide
A registered device whose last capture on a path is older than that path allows is also
a finding, since an unread device cannot be shown to hold its baseline.

Usage: python ot_drift.py input.json
  input: {now, certified_packages: [...], captures: [...]}
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import ot_normalize

load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
DRIFT = yaml.safe_load(open(os.path.join(HERE, 'ot-drift.yaml'), encoding='utf-8'))
BASE = load('infra', 'network', 'ot-baselines.yaml')
ZONES = load('infra', 'network', 'ot-zones.yaml')
OTD = load('infra', 'identity', 'ot-devices.yaml')
VERSION = re.compile(r'^\d+(\.\d+)+$')
PRODUCT = 'KESTREL ot_drift.py'


def when(text):
    t = dt.datetime.fromisoformat(str(text).replace('Z', '+00:00'))
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def approved_firmware(cls):
    """The approved firmware for a class, or None where the model is not yet fixed."""
    for m in BASE['firmware']['models']:
        if m['class'] == cls and VERSION.match(str(m['approved'])):
            return str(m['approved'])
    return None


def zone_protocols(zone):
    """Every application an active conduit carries to or from the zone."""
    out = set()
    for c in ZONES['conduits']:
        if not c.get('active', True):
            continue
        for r in c['rules']:
            ends = [e for k in ('from', 'to') for e in (r[k] if isinstance(r[k], list) else [r[k]])]
            if zone in ends:
                out |= set(r['applications'])
    return out


def finding(now, device, attribute, expected, observed, site):
    asset, cls, zone = ot_normalize.resolve(host=device)
    return {'time': ot_normalize.iso(now), 'event_type': DRIFT['findings']['event_type'], 'src': device, 'dest': device,
            'asset': asset, 'asset_class': cls, 'zone': zone, 'site': site, 'action': 'failure',
            'product': PRODUCT, 'format': 'drift', 'signature': attribute,
            'expected': str(expected), 'observed': str(observed)}


def compare(capture, certified, now):
    """The findings for one capture."""
    device = capture.get('device')
    asset, cls, zone = ot_normalize.resolve(host=device)
    site = capture.get('site', 'bench')
    rule = DRIFT['classes'].get(cls)
    if not rule:
        return [finding(now, device, 'device', 'a registered fleet device', 'unregistered', site)]
    allowed = set(rule.get('passive' if capture.get('source') == 'passive' else 'window_export', []))
    out = []
    for attr, value in (capture.get('attributes') or {}).items():
        if attr not in allowed:
            continue
        if attr == 'firmware':
            want = approved_firmware(cls)
            if want and str(value) != want:
                out.append(finding(now, device, attr, want, value, site))
        elif attr == 'protocols':
            extra = sorted(set(value) - zone_protocols(zone))
            if extra:
                out.append(finding(now, device, attr, ','.join(sorted(zone_protocols(zone))), ','.join(extra), site))
        elif attr == 'model_package':
            if value not in certified:
                out.append(finding(now, device, attr, ','.join(sorted(certified)) or 'none certified', value, site))
        elif attr == 'settings':
            for k, want in (rule.get('settings') or {}).items():
                got = (value or {}).get(k, 'missing')
                if str(got) != str(want):
                    out.append(finding(now, device, f'settings.{k}', want, got, site))
    return out


def stale(captures, now):
    """Findings for each registered device not read on a path within its limit."""
    last = {}
    for c in captures:
        key = (c.get('device'), c.get('source'))
        t = when(c['captured'])
        last[key] = max(last.get(key, t), t)
    limits = {'passive': dt.timedelta(hours=DRIFT['capture']['passive']['max_age_hours']),
              'window-export': dt.timedelta(days=DRIFT['capture']['window_export']['max_age_days'])}
    out = []
    for d in OTD['devices']:
        rule = DRIFT['classes'].get(d['class']) or {}
        for source, attrs in (('passive', rule.get('passive')), ('window-export', rule.get('window_export'))):
            if not attrs:
                continue
            t = last.get((d['id'], source))
            if t is None or now - t > limits[source]:
                out.append(finding(now, d['id'], f'capture.{source}', f'within {limits[source]}', ot_normalize.iso(t) if t else 'never', d.get('site', 'bench')))
    return out


def run(data):
    now = when(data['now'])
    certified = set(data.get('certified_packages') or [])
    caps = data.get('captures') or []
    out = [f for c in caps for f in compare(c, certified, now)]
    return out + stale(caps, now)


if __name__ == '__main__':
    for r in run(json.load(open(sys.argv[1], encoding='utf-8'))):
        print(json.dumps(r, sort_keys=True), flush=True)
