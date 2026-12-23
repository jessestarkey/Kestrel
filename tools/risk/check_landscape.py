"""Check KESTREL's threat landscape register. RK-2.2.1 to RK-2.2.3, under Section 4 of the
Risk Management Program Charter.

The rules:
  (1) The tracked set holds no more than its limit of ten, and the tracking criteria are
      stated.
  (2) Every tracked actor or campaign has a unique TA-number ID, a kind, the requirements
      it informs, the register sources that report it, what it targets, how it gains and
      keeps access, MITRE technique IDs, and what KESTREL would observe in Splunk sources
      that exist. Its review date is an ISO date or DATE-PENDING.
  (3) Every new technique has a unique TTP-year-number ID and a MITRE ID in its stated
      taxonomy. It names a register source, tracked actors that exist, and controls in the
      SCTM. Its coverage is the status infra/detection/coverage.yaml gives it, or
      not-listed when the coverage statement does not name it, and each detection it
      cites is a Splunk detection or a native service.
  (4) A technique that would succeed names its finding, an open register entry that came
      through the threat-brief route from it, or whose latest note names it. One that
      would not says why. A technique nothing detects goes to Addressing Detection Gaps.
  (5) Every technique names its recommendation and who decides it, and an urgent one
      names when the ISSM was told.
  (6) Every register entry on the threat-brief route traces to a technique here that
      would succeed.
  (7) The brief is monthly, goes to the steering committee and the ISSM, carries the three
      sections the charter's Section 4 lists, and names the urgent path. Each brief filed
      names its month and the techniques it covered, each of which exists.

Run from the repository root: python tools/risk/check_landscape.py [landscape.yaml]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
# MITRE's ID forms for each taxonomy KESTREL maps to. Mobile IDs run from T1400.
TAXONOMIES = {'enterprise': r'T1\d{3}(\.\d{3})?', 'ics': r'T0\d{3}', 'mobile': r'T1[4-6]\d{2}(\.\d{3})?',
              'atlas': r'AML\.T\d{4}(\.\d{3})?'}
ANY_ID = re.compile('|'.join(f'(?:{v})' for v in TAXONOMIES.values()))
KINDS = ('actor', 'campaign')
GAPS = 'Addressing Detection Gaps'


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def detection_names():
    out = set()
    d = os.path.join(ROOT, 'infra', 'splunk', 'detections')
    for f in sorted(os.listdir(d)):
        if f.endswith('.yaml'):
            out |= {x['name'] for x in yaml.safe_load(open(os.path.join(d, f), encoding='utf-8'))['detections']}
    return out


def sources(path=None):
    ti = y('tools', 'risk', 'threat-intel.yaml')
    return dict(landscape=yaml.safe_load(open(path or os.path.join(HERE, 'landscape.yaml'), encoding='utf-8')),
                register=y('tools', 'risk', 'register.yaml'),
                coverage={k: v.get('status') for k, v in (y('infra', 'detection', 'coverage.yaml').get('techniques') or {}).items()},
                detections=detection_names() | {s['id'] for s in y('infra', 'detection', 'native.yaml')['services']},
                splunk={s['id'] for s in y('infra', 'splunk', 'sources.yaml')['sources']},
                intel={s['id'] for s in ti['sources']},
                requirements={r['id'] for r in ti['requirements']},
                sctm=set(re.findall(r'^\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| ', open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read(), re.M)),
                charter=open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md'), encoding='utf-8').read().replace('\r\n', '\n'))


def dated(v):
    return v == 'DATE-PENDING' or bool(DATE.fullmatch(str(v)))


def names(entry, tid):
    """True when a register entry came from technique tid, or its latest note names it."""
    src = entry.get('source') or {}
    if src.get('route') == 'threat-brief' and src.get('ref') == tid:
        return True
    return tid in str(((entry.get('updates') or [{}])[-1]).get('note'))


def check(s):
    errors = []
    L = s['landscape']
    tr = L.get('tracking') or {}
    tracked = L.get('tracked') or []
    # (1)
    if not isinstance(tr.get('max_entries'), int) or tr['max_entries'] > 10 or len(tracked) > tr['max_entries']:
        errors.append(f'(1) the tracked set holds {len(tracked)}, and its limit is ten or fewer')
    if not tr.get('criteria'):
        errors.append('(1) the tracking criteria are not stated')
    # (2)
    ta_ids = set()
    for t in tracked:
        tid = t.get('id', '?')
        if not re.fullmatch(r'TA-\d{2}', str(tid)) or tid in ta_ids:
            errors.append(f'(2) {tid}: IDs are TA-number and unique')
        ta_ids.add(tid)
        if t.get('kind') not in KINDS:
            errors.append(f'(2) {tid}: is an actor or a campaign')
        for k in ('name', 'targets', 'access', 'persistence'):
            if not t.get(k):
                errors.append(f'(2) {tid}: names no {k}')
        if not t.get('answers') or set(t['answers']) - s['requirements']:
            errors.append(f'(2) {tid}: informs intelligence requirements that exist')
        if not t.get('sources') or set(t['sources']) - s['intel']:
            errors.append(f'(2) {tid}: is reported by sources in the threat intelligence register')
        if not t.get('techniques') or any(not ANY_ID.fullmatch(str(x)) for x in t['techniques']):
            errors.append(f'(2) {tid}: names MITRE technique IDs')
        exp = t.get('expect') or []
        if not exp or any(not e.get('observe') or not e.get('in') or set(e['in']) - s['splunk'] for e in exp):
            errors.append(f'(2) {tid}: says what KESTREL would observe, in Splunk sources that exist')
        if not dated(t.get('reviewed')):
            errors.append(f'(2) {tid}: its review date is an ISO date or DATE-PENDING')
    # (3) to (5)
    risks = {r['id']: r for r in s['register'].get('risks') or []}
    ttp_ids, succeeding = set(), set()
    for x in L.get('techniques') or []:
        xid = x.get('id', '?')
        if not re.fullmatch(r'TTP-\d{4}-\d{3}', str(xid)) or xid in ttp_ids:
            errors.append(f'(3) {xid}: IDs are TTP-year-number and unique')
        ttp_ids.add(xid)
        tech, tax = str(x.get('technique')), x.get('taxonomy')
        if tax not in TAXONOMIES or not re.fullmatch(TAXONOMIES[tax], tech):
            errors.append(f'(3) {xid}: {tech} is not a MITRE ID in the {tax} taxonomy')
        if x.get('reported_by') not in s['intel'] or not dated(x.get('reported')) or not x.get('seen'):
            errors.append(f'(3) {xid}: names what was seen, a register source that reported it, and when')
        if set(x.get('actors') or []) - ta_ids:
            errors.append(f'(3) {xid}: names a tracked actor that is not in the tracked set')
        if not x.get('controls') or set(x['controls']) - s['sctm']:
            errors.append(f'(3) {xid}: names controls, each in the SCTM')
        if not x.get('bears_on'):
            errors.append(f'(3) {xid}: names what KESTREL runs that it bears on')
        want = s['coverage'].get(tech, 'not-listed')
        if x.get('coverage') != want:
            errors.append(f"(3) {xid}: the coverage statement gives {tech} as {want}, not {x.get('coverage')}")
        for d in x.get('detections') or []:
            if d not in s['detections']:
                errors.append(f'(3) {xid}: {d} is not a Splunk detection or native service')
        # (4)
        if not x.get('why'):
            errors.append(f'(4) {xid}: says why it would or would not succeed')
        if x.get('would_succeed') is True:
            succeeding.add(xid)
            r = risks.get(x.get('finding'))
            if not r or r.get('status') == 'closed' or not names(r, xid):
                errors.append(f"(4) {xid}: would succeed, so it names an open register entry that came from it or whose latest note names it")
        elif x.get('would_succeed') is not False:
            errors.append(f'(4) {xid}: says whether it would succeed today')
        # An uncovered technique has nothing raising it, and one the coverage statement does
        # not name needs its next review, so both go to Addressing Detection Gaps.
        if want in ('uncovered', 'not-listed') and x.get('handed_to') != GAPS:
            errors.append(f'(4) {xid}: the coverage statement gives it as {want}, so it goes to {GAPS}')
        # (5)
        if not x.get('recommendation') or not x.get('decider'):
            errors.append(f'(5) {xid}: names its recommendation and who decides it')
        if x.get('urgent') is True and not dated(x.get('issm_told')):
            errors.append(f'(5) {xid}: is urgent, so it names when the ISSM was told')
    # (6)
    for r in risks.values():
        if (r.get('source') or {}).get('route') == 'threat-brief' and r['source'].get('ref') not in succeeding:
            errors.append(f"(6) {r['id']}: comes through the threat-brief route, but {r['source'].get('ref')} is no technique here that would succeed")
    # (7)
    b = L.get('brief') or {}
    sec = re.search(r'^## 4\. .*?(?=^## |\Z)', s['charter'], re.S | re.M)
    sec = sec.group(0) if sec else ''
    bullets = re.findall(r'^- (.+)$', sec.split('**The threat brief.**', 1)[-1], re.M)
    if b.get('cadence') != 'monthly' or not {'Steering committee', 'ISSM'} <= set(b.get('to') or []) or not b.get('urgent'):
        errors.append('(7) the brief is monthly, goes to the steering committee and the ISSM, and names the urgent path')
    if [x.strip() for x in bullets[:3]] != (b.get('sections') or []):
        errors.append("(7) the brief's sections must be the three the charter's Section 4 lists")
    if 'tools/risk/landscape.yaml' not in sec:
        errors.append("(7) the charter's Section 4 does not point to the landscape register")
    for br in L.get('briefs') or []:
        if not re.fullmatch(r'\d{4}-\d{2}', str(br.get('month'))) or not dated(br.get('issued')) or set(br.get('techniques') or []) - ttp_ids:
            errors.append(f"(7) brief {br.get('month')}: names its month, its issue date, and techniques that exist")
    return errors


if __name__ == '__main__':
    s = sources(sys.argv[1] if len(sys.argv) > 1 else None)
    errors = check(s)
    if errors:
        sys.exit('Threat landscape check failed:\n  ' + '\n  '.join(errors))
    L = s['landscape']
    print(f"Threat landscape: {len(L['tracked'])} tracked actors and campaigns, {len(L['techniques'])} new techniques mapped, "
          f"{sum(x['would_succeed'] for x in L['techniques'])} entered as findings, {len(L.get('briefs') or [])} briefs filed")
