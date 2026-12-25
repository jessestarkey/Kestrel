"""Check KESTREL's threat hunting program. DE-1.4.1 to DE-1.4.3 and DI-5.4.3.

The rules:
  (1) The program is the Security Team's, runs monthly with at least one hypothesis a
      cycle, names who reviews each closure, and is next due after its latest hunt and
      within 31 days of it. Each layer names its tool and query folder, and the endpoint
      layer's window is at most the 30 days advanced hunting keeps. An enterprise finding
      goes to the IRP, and an endpoint finding to Endpoint Response as well.
  (2) Every hypothesis (DE-1.4.1) states what an adversary would have done and what would
      refute it. It is drawn from a tracked threat landscape entry, a coverage gap, or a
      threat model, and names its telemetry: Splunk sources for the enterprise layer and
      advanced hunting tables for the endpoint layer. A ground segment hypothesis reads
      only the passive sources.
  (3) Each hypothesis's miss score sits in the band its techniques' coverage gives it, its
      priority is consequence times miss, and the backlog is ranked by priority. An open
      hypothesis ranked above a hunted one waits on a source that is not yet configured,
      or the hunted one says why it went first.
  (4) Every hunt (DE-1.4.2 and DI-5.4.3) is of a hunted hypothesis on the same layer, is
      dated, names who ran it, and keeps within its layer's window. Its queries exist in
      its layer's folder and read only what the hunt says it searched. It searched only
      configured sources, and every source or table its hypothesis names is searched or
      listed as not searched with the reason. Its result is none, finding, signal, or
      blind-spot, with a summary, and every hunted hypothesis has a hunt.
  (5) A hunt's conversion (DE-1.4.3) follows its result. A signal becomes a Splunk
      detection that the correlation register lists with input hunt and this hunt. A
      blind spot becomes a rule or is not automatable, handed to an open coverage gap. A
      finding names its IRP incident. A not-automatable conversion says why. A closed hunt
      has its closing date, and an open one is still waiting on its conversion.
  (6) CMP Section 11 describes the program and links the register.

Run from the repository root: python infra/detection/check_hunts.py [hunts.yaml] [cmp-page]
"""
import datetime, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'hunts.yaml'), encoding='utf-8'))
cmp_page = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'),
                encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


sources = {s['id']: s for s in y('infra', 'splunk', 'sources.yaml')['sources']}
coverage = y('infra', 'detection', 'coverage.yaml')
techniques = coverage.get('techniques') or {}
gaps = {g['id']: g for g in coverage.get('gaps') or []}
tracked = {t['id'] for t in y('tools', 'risk', 'landscape.yaml')['tracked']}
models = {m['id'] for m in y('threat-models', 'register.yaml')['models']}
custom = y('infra', 'detection', 'correlation.yaml')['rules'].get('custom') or []
detections = set()
for f in sorted(glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))):
    detections |= {d['name'] for d in y(f)['detections']}
# Defender XDR advanced hunting tables, from Microsoft Learn's schema reference.
XDR_TABLES = {'DeviceProcessEvents', 'DeviceLogonEvents', 'DeviceNetworkEvents', 'DeviceFileEvents',
              'DeviceRegistryEvents', 'DeviceEvents', 'DeviceImageLoadEvents', 'DeviceInfo', 'DeviceNetworkInfo',
              'IdentityLogonEvents', 'AlertInfo', 'AlertEvidence'}
AREAS = {'cloud', 'data-center', 'identity', 'ground-segment'}
RESULTS = {'none', 'finding', 'signal', 'blind-spot'}
ORDER = ['covered', 'partial', 'not-listed', 'uncovered']
errors = []


def day(v):
    """A date, None for DATE-PENDING, or False when the value is neither."""
    if v == 'DATE-PENDING':
        return None
    try:
        return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
    except ValueError:
        return False


# (1) The program.
pg = reg.get('program') or {}
layers = pg.get('layers') or {}
if pg.get('owner') != 'Security Team' or pg.get('cadence') != 'monthly':
    errors.append('program: the Security Team runs it, monthly')
if not isinstance(pg.get('per_cycle'), int) or pg['per_cycle'] < 1 or not pg.get('closure_review'):
    errors.append('program: each cycle hunts at least one hypothesis, and a closure reviewer is named')
if set(layers) != {'enterprise', 'endpoint'}:
    errors.append('program: names the enterprise and endpoint layers')
for name, lay in layers.items():
    if not lay.get('tool') or not os.path.isdir(os.path.join(ROOT, str(lay.get('queries')))):
        errors.append(f'program: layer {name} needs its tool and a query folder that exists')
    if not isinstance(lay.get('max_window_days'), int) or lay['max_window_days'] < 1:
        errors.append(f'program: layer {name} needs its longest window')
if (layers.get('endpoint') or {}).get('max_window_days', 31) > 30:
    errors.append('program: an endpoint hunt reads at most the 30 days advanced hunting keeps')
ho = pg.get('handoff') or {}
if 'Incident Response Plan' not in (ho.get('enterprise') or []) or not {'Endpoint Response', 'Incident Response Plan'} <= set(ho.get('endpoint') or []):
    errors.append('program: a finding goes to the IRP, and an endpoint finding to Endpoint Response as well')
passive = set((pg.get('passive_only') or {}).get('ground-segment') or [])
if not passive or passive - set(sources):
    errors.append('program: the ground segment passive sources must be Splunk sources')

# (2) and (3) The hypotheses.
hyps = reg.get('hypotheses') or []
by_id = {}
for h in hyps:
    hid = h.get('id', '?')
    if hid in by_id:
        errors.append(f'{hid}: hypothesis IDs must be unique')
    by_id[hid] = h
    for k in ('statement', 'refuted_by', 'techniques', 'drawn_from'):
        if not h.get(k):
            errors.append(f'{hid}: needs its {k}')
    if h.get('area') not in AREAS:
        errors.append(f"{hid}: area {h.get('area')} is not one of {sorted(AREAS)}")
    if h.get('layer') not in layers:
        errors.append(f"{hid}: layer {h.get('layer')} is not a program layer")
    for d in h.get('drawn_from') or []:
        ok = (d.startswith('TA-') and d in tracked) or (d.startswith('GAP-') and d in gaps) or (d.startswith('TM-') and d in models)
        if not ok:
            errors.append(f'{hid}: drawn from {d}, which is no tracked landscape entry, coverage gap, or threat model')
    tel = h.get('telemetry') or {}
    srcs, tabs = tel.get('sources') or [], tel.get('xdr_tables') or []
    if h.get('layer') == 'enterprise' and (not srcs or tabs):
        errors.append(f'{hid}: an enterprise hypothesis names Splunk sources only')
    if h.get('layer') == 'endpoint' and (not tabs or srcs):
        errors.append(f'{hid}: an endpoint hypothesis names advanced hunting tables only')
    for s in srcs:
        if s not in sources:
            errors.append(f'{hid}: telemetry {s} is not a Splunk source')
    for t in tabs:
        if t not in XDR_TABLES:
            errors.append(f'{hid}: telemetry {t} is not an advanced hunting table')
    if h.get('area') == 'ground-segment' and (set(srcs) - passive or tabs):
        errors.append(f'{hid}: a ground segment hypothesis reads only the passive sources')
    con, miss = h.get('consequence'), h.get('miss')
    if not isinstance(con, int) or not 1 <= con <= 5:
        errors.append(f'{hid}: consequence is scored 1 to 5')
    worst = max((ORDER.index((techniques.get(t) or {}).get('status', 'not-listed')) for t in h.get('techniques') or []), default=2)
    band = (reg.get('scoring') or {}).get('miss_from_coverage', {}).get(ORDER[worst]) or [0, 0]
    if not isinstance(miss, int) or not band[0] <= miss <= band[1]:
        errors.append(f'{hid}: miss {miss} is outside the {ORDER[worst]} band {band}')
    if isinstance(con, int) and isinstance(miss, int) and h.get('priority') != con * miss:
        errors.append(f'{hid}: priority must be consequence times miss')
    if h.get('status') not in ('open', 'hunted', 'retired'):
        errors.append(f"{hid}: status {h.get('status')} is not open, hunted, or retired")
prios = [h.get('priority') or 0 for h in hyps]
if prios != sorted(prios, reverse=True):
    errors.append('hypotheses: the backlog must be listed highest priority first')
hunted = [h for h in hyps if h.get('status') == 'hunted']
for o in (h for h in hyps if h.get('status') == 'open'):
    waits_ok = o.get('waits') and any(sources.get(s, {}).get('status') != 'configured' for s in (o.get('telemetry') or {}).get('sources') or [])
    for h in hunted:
        if (o.get('priority') or 0) > (h.get('priority') or 0) and not waits_ok and not h.get('ahead_because'):
            errors.append(f"{h['id']}: hunted ahead of {o['id']}, which waits on no unconfigured source, without saying why")

# (4) and (5) The hunts.
hunts = reg.get('hunts') or []
seen, dates = set(), []
custom_by_rule = {c.get('rule'): c for c in custom}
for r in hunts:
    rid = r.get('id', '?')
    if rid in seen:
        errors.append(f'{rid}: hunt IDs must be unique')
    seen.add(rid)
    h = by_id.get(r.get('hypothesis'))
    if not h:
        errors.append(f"{rid}: hypothesis {r.get('hypothesis')} is not in the backlog")
        continue
    if h.get('status') != 'hunted':
        errors.append(f"{rid}: its hypothesis {h['id']} must be marked hunted")
    layer = r.get('layer')
    if layer != h.get('layer'):
        errors.append(f'{rid}: runs on the {layer} layer, but its hypothesis is {h.get("layer")}')
    lay = layers.get(layer) or {}
    d = day(r.get('performed'))
    if d is False:
        errors.append(f'{rid}: performed is an ISO date, or DATE-PENDING until the board records it')
    elif d:
        dates.append(d)
    if not r.get('by') or not r.get('summary'):
        errors.append(f'{rid}: needs who ran it and a summary')
    w = r.get('window_days')
    if not isinstance(w, int) or not 1 <= w <= lay.get('max_window_days', 0):
        errors.append(f"{rid}: a window of {w} days is outside the {layer} layer's limit")
    searched = r.get('searched') or {}
    s_src, s_tab = set(searched.get('sources') or []), set(searched.get('xdr_tables') or [])
    for s in s_src:
        if sources.get(s, {}).get('status') != 'configured':
            errors.append(f'{rid}: searched {s}, which is not a configured Splunk source')
    tel = h.get('telemetry') or {}
    named = set(tel.get('sources') or []) | set(tel.get('xdr_tables') or [])
    skipped = {n.get('what'): n.get('why') for n in r.get('not_searched') or []}
    if (s_src | s_tab) - named:
        errors.append(f'{rid}: searched telemetry its hypothesis does not name')
    for n in named - s_src - s_tab:
        if not skipped.get(n):
            errors.append(f'{rid}: {n} was neither searched nor listed as not searched with its reason')
    qs = r.get('queries') or []
    if not qs:
        errors.append(f'{rid}: names no query')
    indexes = {sources[s]['index'] for s in s_src if s in sources}
    for q in qs:
        path = os.path.join(ROOT, q)
        if not q.startswith(str(lay.get('queries', '?')) + '/') or not os.path.isfile(path):
            errors.append(f"{rid}: query {q} is not a file in the {layer} layer's folder")
            continue
        text = open(path, encoding='utf-8').read()
        if layer == 'enterprise':
            body = re.sub(r'```.*?```', '', text, flags=re.S)
            for ix in set(re.findall(r'\bindex=(\w+)', body)) - indexes:
                errors.append(f'{rid}: query {os.path.basename(q)} reads index {ix}, which no source it searched lands in')
        else:
            body = '\n'.join(line.split('//', 1)[0] for line in text.splitlines())
            used = set(re.findall(r'\b((?:Device|Identity|Alert)[A-Za-z]*(?:Events|Info|Evidence))\b', body))
            if not used or used - s_tab:
                errors.append(f'{rid}: query {os.path.basename(q)} reads tables {sorted(used - s_tab)} the hunt does not list as searched')
    res = r.get('result')
    if res not in RESULTS:
        errors.append(f'{rid}: result {res} is not one of {sorted(RESULTS)}')
    cv = r.get('conversion') or {}
    kind = cv.get('kind')
    if kind == 'rule':
        c = custom_by_rule.get(cv.get('rule'))
        if cv.get('rule') not in detections:
            errors.append(f"{rid}: converts to {cv.get('rule')}, which is not a Splunk detection")
        elif not c or c.get('input') != 'hunt' or c.get('hunt') != rid:
            errors.append(f"{rid}: its rule must be in the correlation register with input hunt and hunt {rid}")
    elif kind == 'not-automatable':
        if not cv.get('why'):
            errors.append(f'{rid}: a not-automatable conversion says why')
    elif kind not in ('none', 'pending'):
        errors.append(f'{rid}: conversion kind {kind} is not rule, not-automatable, none, or pending')
    if res == 'signal' and kind not in ('rule', 'pending'):
        errors.append(f'{rid}: a durable signal becomes a detection rule')
    if res == 'blind-spot':
        if kind not in ('rule', 'not-automatable', 'pending'):
            errors.append(f'{rid}: a blind spot becomes a rule or is recorded as not automatable')
        if kind == 'not-automatable' and (gaps.get(cv.get('held_by')) or {}).get('status') != 'open':
            errors.append(f'{rid}: a blind spot that is not automatable is handed to an open coverage gap')
    if res == 'finding':
        if not r.get('incident'):
            errors.append(f'{rid}: a confirmed finding names the IRP incident it was handed to')
        if kind == 'none':
            errors.append(f'{rid}: a finding ends with a rule or a reason it is not automatable')
    if res in ('none',) and kind == 'pending':
        errors.append(f'{rid}: a hunt that found nothing has nothing to convert')
    if r.get('status') == 'closed':
        if kind == 'pending' or day(r.get('closed')) is False or r.get('closed') is None:
            errors.append(f'{rid}: a closed hunt has its conversion settled and its closing date')
    elif r.get('status') == 'open':
        if kind != 'pending':
            errors.append(f'{rid}: an open hunt is still waiting on its conversion')
    else:
        errors.append(f"{rid}: status {r.get('status')} is not open or closed")
for h in hunted:
    if not any(r.get('hypothesis') == h['id'] for r in hunts):
        errors.append(f"{h['id']}: marked hunted, but no hunt records it")

nd = day(pg.get('next_due'))
if not nd:
    errors.append('program: next_due is a date')
elif dates and not (max(dates) < nd <= max(dates) + datetime.timedelta(days=31)):
    errors.append('program: the next hunt falls due after the latest one and within 31 days of it')

# (6) CMP Section 11.
sec = re.search(r'^## 11\. .*?(?=^## |\Z)', cmp_page, re.S | re.M)
sec = sec.group(0) if sec else ''
if '**Threat hunting.**' not in sec or 'infra/detection/hunts.yaml' not in sec or 'each month' not in sec:
    errors.append('CMP Section 11 must describe the monthly threat hunting program and link its register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(hyps)} hypotheses ranked, {len(hunts)} hunts recorded, "
      f"{sum(1 for r in hunts if (r.get('conversion') or {}).get('kind') == 'rule')} converted to rules, matched in CMP Section 11.")
