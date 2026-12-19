"""Check that every source's timestamps carry UTC or an offset, at a known granularity.
DE-3.4.4.

The rules:
  (1) Every source in sources.yaml has an entry in timestamps.yaml, and every entry is a
      source.
  (2) Each is utc, offset, or normalized. Local time with no offset is never accepted. A
      normalized source names the sourcetypes Splunk reads as UTC and what sets the
      device's clock to UTC, and each of those sourcetypes has TZ = UTC in kestrel_parsing.
  (3) Each records sub-second or whole-second time, and a whole-second source is flagged
      with the reason it is accepted.
  (4) KESTREL's own sourcetypes agree with their parsing. A format ending in a literal Z
      is read as UTC, an offset source's format carries %z, and a sub-second source's
      format carries %3N or %6N. An own sourcetype with no format is normalized or
      marked for confirmation.
  (5) The indexers take kestrel_parsing, since they parse what the universal forwarders
      send, and a detection watches for timestamps Splunk could not parse.

Run from the repository root:
    python infra/splunk/check_timestamps.py [timestamps] [sources] [props] [deploy-playbook]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 4
TS = yaml.safe_load(open(args[0] or os.path.join(HERE, 'timestamps.yaml'), encoding='utf-8'))['sources']
SRC = yaml.safe_load(open(args[1] or os.path.join(HERE, 'sources.yaml'), encoding='utf-8'))['sources']
PROPS = open(args[2] or os.path.join(HERE, 'apps', 'kestrel_parsing', 'default', 'props.conf'), encoding='utf-8').read()
DEPLOY = open(args[3] or os.path.join(ROOT, 'infra', 'ansible', 'deploy-splunk.yml'), encoding='utf-8').read()
errors = []

stanzas = {m.group(1): dict(re.findall(r'^(\S+) = (.*)$', m.group(2), re.M))
           for m in re.finditer(r'^\[([^\]]+)\]\n(.*?)(?=^\[|\Z)', PROPS, re.M | re.S)}

# (1) Coverage.
ids = {x['id'] for x in SRC}
for s in sorted(ids - set(TS)):
    errors.append(f'{s}: has no entry in timestamps.yaml, so nobody has checked its time format')
for s in sorted(set(TS) - ids):
    errors.append(f'{s}: is in timestamps.yaml but not in sources.yaml')

for sid, e in TS.items():
    e = e or {}
    # (2) Zone.
    zone = e.get('zone')
    if zone not in ('utc', 'offset', 'normalized'):
        errors.append(f'{sid}: zone {zone!r} is not utc, offset, or normalized, and local time with no offset is never accepted')
    if zone == 'normalized':
        if not e.get('normalize') or not e.get('clock_set_by'):
            errors.append(f'{sid}: a normalized source names its sourcetypes and what sets the device clock to UTC')
        for st in e.get('normalize') or []:
            if stanzas.get(st, {}).get('TZ') != 'UTC':
                errors.append(f'{sid}: {st} is not read as UTC in kestrel_parsing; run python infra/splunk/render.py')
    # (3) Granularity.
    g = e.get('granularity')
    if g not in ('subsecond', 'second'):
        errors.append(f'{sid}: granularity must be subsecond or second')
    if g == 'second' and not e.get('flagged'):
        errors.append(f'{sid}: records whole seconds and must be flagged with the reason it is accepted')

# (4) KESTREL's own sourcetypes.
for x in SRC:
    if x['parser']['kind'] != 'kestrel-app' or x['id'] not in TS:
        continue
    e = TS[x['id']] or {}
    sts = x['parser'].get('sourcetype', [])
    for st in sts if isinstance(sts, list) else [sts]:
        fmt = stanzas.get(st, {}).get('TIME_FORMAT', '')
        if not fmt:
            if e.get('zone') != 'normalized' and not e.get('confirm'):
                errors.append(f"{x['id']}: {st} has no time format, so it must be normalized or marked for confirmation")
            continue
        if fmt.endswith('Z') and stanzas[st].get('TZ') != 'UTC':
            errors.append(f"{x['id']}: {st} ends in a literal Z but is not read as UTC")
        if e.get('zone') == 'offset' and '%z' not in fmt:
            errors.append(f"{x['id']}: {st} is an offset source, but its format carries no %z")
        if e.get('granularity') == 'subsecond' and not re.search(r'%[36]N', fmt):
            errors.append(f"{x['id']}: {st} is recorded as sub-second, but its format reads whole seconds")

# (5) The indexers parse, and the parse detection exists.
peers = re.search(r'manager-apps/\{\{ item \}\}/"\n(?:.*\n)*?\s+loop: \[([^\]]*)\]', DEPLOY)
if not peers or 'kestrel_parsing' not in [a.strip() for a in peers.group(1).split(',')]:
    errors.append("the indexers must take kestrel_parsing, since they parse what the universal forwarders send")
det = yaml.safe_load(open(os.path.join(HERE, 'detections', 'time.yaml'), encoding='utf-8'))['detections']
if not any('DateParserVerbose' in d['search'] for d in det):
    errors.append('no detection watches for timestamps Splunk could not parse')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
flag = sorted(s for s, e in TS.items() if (e or {}).get('granularity') == 'second')
print(f"{len(TS)} sources carry UTC or an offset, {sum(1 for e in TS.values() if (e or {}).get('zone') == 'normalized')} normalized at ingest, {len(flag)} flagged for whole seconds")
