"""Check hardware sourcing, inspections, rescans, firmware, and disposals. GV-3.4.1 to GV-3.4.5.

The rules:
  (1) Sources. Every source is a supplier in the register whose contract carries the
      hardware clause set. Every contract with a hardware kind has its suppliers here.
      Each source names at least one channel, and a reseller's authorization has not
      lapsed. Each delivered its authorization statement, firmware evidence unless its
      firmware cannot be updated, and a component BOM if it reaches the fleet. Its
      evidence arrived on or before the clock.
  (2) Classes. Every component class in the support agreements belongs to one source or
      one gap, and no class belongs to two. A class is in service unless its source is
      scheduled for a later phase or not yet awarded.
  (3) Gaps and exceptions. A gap names a finding, an owner, a Jira key, and a date not yet
      past. An exception names the SCRM team's approval, a risk acceptance, heightened
      inspection, and an end date not yet past.
  (4) Inspections. Each covers a known class, every indicator, a team trained on or
      before its date, and a result of pass or quarantined. A quarantined part is
      reported to every party on the reporting path. Every class in service has an
      inspection.
  (5) Rescans. Every class in service had a baseline or rescan within the rescan cadence
      of the clock, and the rescan names its order, focus, and firmware read.
  (6) Disposal. Every component class has a disposal technique whose decommissioning
      entry exists, and none is a release the record forbids. Every disposal follows its
      class's technique, carries its certificates, is verified by someone other than its
      performer, and destroys a suspect counterfeit only after GIDEP closes its report.
  (7) Firmware. Every verification names a known class, a channel its source offers, the
      method its source's evidence calls for, and a result. A fleet model's verified
      version is the approved one in the OT baselines. Every class in service whose
      firmware can change has a verified record.

Run from the repository root: python tools/provenance/check.py [sources.yaml [firmware.yaml]]
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'sources.yaml'), encoding='utf-8'))
fw = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'firmware.yaml'), encoding='utf-8'))
decom = {c['id'] for c in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'decommissioning.yaml'), encoding='utf-8'))['components']}
ot = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'ot-baselines.yaml'), encoding='utf-8'))['firmware']['models']
sup = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'suppliers', 'suppliers.yaml'), encoding='utf-8'))['suppliers']
con = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'contracts', 'contracts.yaml'), encoding='utf-8'))['contracts']
support = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'maintenance', 'support.yaml'), encoding='utf-8'))['components']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []
EVIDENCE = {'authorization statement', 'signed firmware', 'published hash', 'component BOM'}


def day(v):
    v = reg.get('deliveries', {}).get(v, v) if isinstance(v, str) else v
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def when(v):
    """A date, None for DATE-PENDING, or False when the value is neither."""
    if v == 'DATE-PENDING':
        return None
    try:
        return day(v)
    except ValueError:
        return False


def suppliers_of(c):
    s = c.get('supplier') or []
    return [s] if isinstance(s, str) else s


sources, gaps = reg['sources'], reg.get('gaps') or {}

# (1) Sources.
hw = {}
for cid, c in con.items():
    for s in suppliers_of(c):
        hw.setdefault(s, []).append((cid, c))
for cid, c in con.items():
    if 'hardware' in c.get('kinds', []):
        for s in suppliers_of(c):
            if s not in sources:
                errors.append(f'{cid}: a hardware contract whose supplier {s} has no sourcing requirement')
for sid, s in sources.items():
    if sid not in sup:
        errors.append(f'{sid}: is not in the supplier register')
        continue
    if not any('hardware' in c.get('carries', []) for _, c in hw.get(sid, [])):
        errors.append(f'{sid}: its contract does not carry the hardware clause set')
    if not s.get('channels'):
        errors.append(f'{sid}: names no channel')
    for ch in s.get('channels', []):
        if ch.get('kind') not in ('manufacturer', 'reseller', 'depot'):
            errors.append(f'{sid}: unknown channel kind {ch.get("kind")}')
        if ch.get('kind') == 'reseller' and (not ch.get('authorized_until') or day(ch['authorized_until']) < clock):
            errors.append(f'{sid}: the authorization of {ch.get("name")} has lapsed or is not recorded')
    ev = set(s.get('evidence') or [])
    if ev - EVIDENCE:
        errors.append(f'{sid}: unknown evidence {", ".join(sorted(ev - EVIDENCE))}')
    if 'authorization statement' not in ev:
        errors.append(f'{sid}: needs the manufacturer\'s authorization statement')
    if s.get('firmware') != 'none' and not ev & {'signed firmware', 'published hash'}:
        errors.append(f'{sid}: needs signed firmware or a published hash')
    if 'fleet' in sup[sid].get('reach', []) and 'component BOM' not in ev:
        errors.append(f'{sid}: reaches the fleet, so it needs a component BOM')
    if not s.get('received') or day(s['received']) > clock:
        errors.append(f'{sid}: its provenance evidence has not arrived by the clock')

# (2) Classes.
owner = {}
for group in (sources, gaps):
    for gid, g in group.items():
        for c in g.get('classes', []):
            if c in owner:
                errors.append(f'{c}: belongs to both {owner[c]} and {gid}')
            owner[c] = gid
later = {c for sid, s in sources.items() if s.get('phase', 1) > 1 or not sup.get(sid, {}).get('awarded') for c in s['classes']}
for comp in support:
    if comp['id'] not in owner:
        errors.append(f'{comp["id"]}: a supported component class with no source or gap')
    if comp.get('phase', 1) > 1:
        later.add(comp['id'])

# (3) Gaps and exceptions.
for gid, g in gaps.items():
    for k in ('finding', 'owner', 'jira', 'due'):
        if not g.get(k):
            errors.append(f'{gid}: a gap needs {k}')
    if g.get('due') and day(g['due']) < clock:
        errors.append(f'{gid}: is past due')
for x in reg.get('exceptions') or []:
    for k in ('what', 'approved', 'acceptance', 'ends'):
        if not x.get(k):
            errors.append(f'exception {x.get("what")}: needs {k}')
    if x.get('heightened_inspection') is not True:
        errors.append(f'exception {x.get("what")}: needs heightened inspection')
    if x.get('ends') and day(x['ends']) < clock:
        errors.append(f'exception {x.get("what")}: has ended')

# (4) Inspections.
indicators, trained = set(reg['indicators']), reg.get('trained') or {}
seen = set()
for i in reg.get('inspections') or []:
    iid = i.get('id')
    if i.get('class') not in owner:
        errors.append(f'{iid}: inspects unknown class {i.get("class")}')
    seen.add(i.get('class'))
    if set(i.get('indicators', indicators)) != indicators:
        errors.append(f'{iid}: must check every indicator')
    if i.get('event') not in ('receipt', 'return from service', 'baseline', 'rescan'):
        errors.append(f'{iid}: unknown event {i.get("event")}')
    if i.get('by') not in trained or day(i['date']) < day(trained[i['by']]):
        errors.append(f'{iid}: inspected by a team not yet trained')
    if day(i['date']) > clock:
        errors.append(f'{iid}: dated after the clock')
    if i.get('result') not in ('pass', 'quarantined'):
        errors.append(f'{iid}: a result is pass or quarantined')
    if i.get('result') == 'quarantined' and set(i.get('reported') or []) != set(reg['reporting']):
        errors.append(f'{iid}: a quarantined part is reported to {", ".join(reg["reporting"])}')
for c in sorted(set(owner) - later - seen):
    errors.append(f'{c}: in service with no inspection')

# (5) Rescans.
rs = reg.get('rescan') or {}
if not (rs.get('cadence_days') and rs.get('order') and rs.get('focus') and rs.get('firmware')):
    errors.append('rescan: names its cadence, its site order, its focus, and the firmware read')
for c in sorted(set(owner) - later):
    last = max((day(i['date']) for i in reg.get('inspections') or [] if i.get('class') == c and i.get('event') in ('baseline', 'rescan')), default=None)
    if last and (clock - last).days > rs.get('cadence_days', 365):
        errors.append(f'{c}: last baseline or rescan {last}, outside the {rs.get("cadence_days")}-day rescan cadence')

# (6) Disposal.
dp = reg.get('disposal') or {}
techniques = dp.get('classes') or {}
for c in sorted(set(owner) - set(techniques)):
    errors.append(f'{c}: a component class with no disposal technique')
for c, t in techniques.items():
    if c not in owner:
        errors.append(f'disposal {c}: is not a component class')
    if t.get('decommissioning') != 'none' and t.get('decommissioning') not in decom:
        errors.append(f'disposal {c}: names decommissioning entry {t.get("decommissioning")}, which does not exist')
    if not t.get('physical') or any(n.lower() in t['physical'].lower() for n in dp.get('never') or []):
        errors.append(f'disposal {c}: needs a physical disposition that is not a release the record forbids')
for x in reg.get('disposals') or []:
    xid, t = x.get('id'), techniques.get(x.get('class'))
    if not t:
        errors.append(f'{xid}: disposes of unknown class {x.get("class")}')
        continue
    if x.get('reason') not in ('retired', 'supply-chain replacement', 'suspect counterfeit'):
        errors.append(f'{xid}: a reason is retired, supply-chain replacement, or suspect counterfeit')
    if not x.get('destroyed') or (t.get('decommissioning') != 'none' and not x.get('sanitized')):
        errors.append(f'{xid}: needs its destruction certificate, and its sanitization certificate for a class with media')
    if not x.get('performed_by') or not x.get('verified_by') or x['performed_by'] == x['verified_by']:
        errors.append(f'{xid}: is verified by someone other than its performer')
    d = when(x.get('date'))
    if d is False or (d and d > clock):
        errors.append(f'{xid}: its date is not a date on or before the clock')
    if x.get('reason') == 'suspect counterfeit':
        g = when(x.get('gidep_closed'))
        if not g or (d and g > d):
            errors.append(f'{xid}: a suspect counterfeit is destroyed only after GIDEP closes its report')

# (7) Firmware.
approved = {m['model']: str(m['approved']) for m in ot}
verified = set()
for v in fw.get('verifications') or []:
    vid, c = v.get('id'), v.get('class')
    src = next((sid for sid, s in sources.items() if c in s.get('classes', [])), None)
    if not src:
        errors.append(f'{vid}: verifies class {c}, which no source supplies')
        continue
    s = sources[src]
    if s.get('firmware') == 'none':
        errors.append(f'{vid}: {c} has no updatable firmware')
    if v.get('source') not in {ch.get('kind') for ch in s.get('channels', [])}:
        errors.append(f'{vid}: obtained through {v.get("source")}, a channel {src} does not offer')
    want = 'signature' if 'signed firmware' in s.get('evidence', []) else 'hash'
    if v.get('method') != want or v.get('method') not in (fw.get('methods') or {}):
        errors.append(f'{vid}: {src} delivers {"signed firmware" if want == "signature" else "a published hash"}, so it is verified by {want}')
    if v.get('result') not in ('verified', 'rejected') or not v.get('by') or not v.get('assets'):
        errors.append(f'{vid}: needs a result of verified or rejected, who verified it, and its Assets record')
    if v.get('model') in approved and v.get('result') == 'verified' and str(v.get('version')) != approved[v['model']]:
        errors.append(f'{vid}: verified {v.get("model")} at {v.get("version")}, not the approved {approved[v["model"]]}')
    if when(v.get('date')) is False:
        errors.append(f'{vid}: its date is not a date')
    if v.get('result') == 'verified':
        verified.add(c)
gap_classes = {x for g in gaps.values() for x in g.get('classes', [])}
for c in sorted(set(owner) - later - gap_classes):
    src = next((sid for sid, s in sources.items() if c in s.get('classes', [])), None)
    if src and sources[src].get('firmware') != 'none' and c not in verified:
        errors.append(f'{c}: in service with no verified firmware record')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(sources)} sources and {len(gaps)} gap for {len(owner)} component classes, '
      f'{len(reg.get("inspections") or [])} inspections against {len(indicators)} indicators, {len(reg.get("exceptions") or [])} exceptions, '
      f'{len(fw.get("verifications") or [])} firmware verifications, and {len(techniques)} disposal techniques')
