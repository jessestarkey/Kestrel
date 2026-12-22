"""Map ground segment log lines onto KESTREL's OT common schema. DE-2.8.2 and DE-2.8.3,
under ot-telemetry.yaml and CMP Section 11.

rsyslog on the IT/OT DMZ's log relays hands each received line to this script through
omprog, and forwards each JSON record it prints as the kestrel:ot:event sourcetype. Three
formats are read:
  station    RFC 5424 syslog carrying KESTREL's structured data element, from the
             stations and site appliances
  rfc3164    older BSD syslog, from appliances that write nothing newer
  fixed-width the payload processing workstation's legacy event log, by the column
             layout in ot-telemetry.yaml, deployed only if CCSD tailoring action 3 is
             re-dated
Each record names its reporting device from the OT device register, by host name and then
by hardware address, and never by address alone. A line that cannot be parsed is still
forwarded, as an unknown event carrying its hash, so translation never drops a record.

Run: python ot_normalize.py <format> <site> [file]   reads lines from the file or stdin
"""
import datetime, hashlib, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'ot-telemetry.yaml'), encoding='utf-8'))
OTD = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'ot-devices.yaml'), encoding='utf-8'))
ZONE = {c['class']: c.get('zone') for c in OTD['classes']}
BY_HOST = {d['id'].lower(): d for d in OTD['devices']}
BY_MAC = {d['mac'].lower(): d for d in OTD['devices']}

RFC5424 = re.compile(r'^<(\d{1,3})>1 (\S+) (\S+) (\S+) (\S+) (\S+) (-|(?:\[.*?\])+)\s?(.*)$')
SD = re.compile(r'\[(\S+?)((?: \S+?="(?:[^"\\]|\\.)*")*)\]')
PARAM = re.compile(r'(\S+?)="((?:[^"\\]|\\.)*)"')
RFC3164 = re.compile(r'^<(\d{1,3})>([A-Z][a-z]{2} [ \d]\d \d\d:\d\d:\d\d) (\S+) ([^:\[]+)(?:\[\d+\])?: ?(.*)$')


def resolve(host=None, mac=None):
    """(asset, class, zone) for a reporting device, or unresolved."""
    d = BY_HOST.get(str(host or '').lower()) or BY_MAC.get(str(mac or '').lower())
    if not d:
        u = REG['schema']['unresolved']
        return u, u, u
    return d['id'], d['class'], ZONE.get(d['class'])


def iso(dt):
    return dt.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.') + f'{dt.microsecond // 1000:03d}Z'


def record(time, event_type, src, dest, host, mac, action, product, fmt, site, line, **extra):
    asset, cls, zone = resolve(host, mac)
    r = {'time': time, 'event_type': event_type, 'src': src or host or 'unknown', 'dest': dest or host or 'unknown',
         'asset': asset, 'asset_class': cls, 'zone': zone, 'site': site, 'action': action,
         'product': product, 'format': fmt, 'raw_sha256': hashlib.sha256(line.encode('utf-8')).hexdigest()}
    r.update({k: v for k, v in extra.items() if v})
    return r


def unparsed(line, fmt, site, now):
    return record(iso(now), 'service-state', None, None, None, None, 'unknown', 'unknown', fmt, site, line, signature='unparsed')


def station(line, site, now):
    m = RFC5424.match(line)
    if not m:
        return unparsed(line, 'station', site, now)
    _, ts, host, app, _, _, sd, msg = m.groups()
    params = {}
    for sid, body in SD.findall(sd):
        if sid == REG['sd_id']:
            params = dict(PARAM.findall(body))
    ev = REG['station_events'].get(params.get('event'))
    if not ev:
        return unparsed(line, 'station', site, now)
    t = datetime.datetime.fromisoformat(ts.replace('Z', '+00:00'))
    return record(iso(t), ev, params.get('src'), params.get('dest'), host, params.get('mac'),
                  REG['station_results'].get(params.get('result'), 'unknown'), app, 'station', site, line,
                  user=params.get('user'), signature=params.get('event'))


def rfc3164(line, site, now):
    m = RFC3164.match(line)
    if not m:
        return unparsed(line, 'rfc3164', site, now)
    _, ts, host, app, msg = m.groups()
    # RFC 3164 carries no year and no zone. The appliance runs on UTC under CMP Section 15,
    # and the year is the relay's, stepped back one when that would put the event ahead.
    t = datetime.datetime.strptime(f'{now.year} {ts}', '%Y %b %d %H:%M:%S').replace(tzinfo=datetime.timezone.utc)
    if t > now + datetime.timedelta(days=1):
        t = t.replace(year=t.year - 1)
    low = msg.lower()
    ev = 'authentication' if 'login' in low or 'logon' in low else 'configuration-change' if 'config' in low else 'service-state'
    action = 'failure' if 'fail' in low else 'denied' if 'denied' in low else 'success' if ev != 'service-state' else 'unknown'
    return record(iso(t), ev, None, None, host, None, action, app.strip(), 'rfc3164', site, line, signature=msg[:120])


def fixed_width(line, site, now, layout=None):
    lay = layout or REG['legacy']['payload-workstation']
    if len(line) < lay['columns']['result'][1]:
        return unparsed(line, 'fixed-width', site, now)
    col = {k: line[a:b].strip() for k, (a, b) in lay['columns'].items()}
    try:
        t = datetime.datetime.strptime(col['time'], lay['time_format']).replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return unparsed(line, 'fixed-width', site, now)
    ev = lay['codes'].get(col['code'])
    if not ev:
        return unparsed(line, 'fixed-width', site, now)
    return record(iso(t), ev, col['host'], col['host'], col['host'], None, lay['results'].get(col['result'], 'unknown'),
                  'payload-workstation', 'fixed-width', site, line, user=col['user'], signature=col['code'])


FORMATS = {'station': station, 'rfc3164': rfc3164, 'fixed-width': fixed_width}


def normalize(fmt, line, site, now=None):
    return FORMATS[fmt](line.rstrip('\r\n'), site, now or datetime.datetime.now(datetime.timezone.utc))


if __name__ == '__main__':
    fmt, site = sys.argv[1], sys.argv[2]
    src = open(sys.argv[3], encoding='utf-8') if len(sys.argv) > 3 else sys.stdin
    for ln in src:
        if ln.strip():
            print(json.dumps(normalize(fmt, ln, site), sort_keys=True), flush=True)
