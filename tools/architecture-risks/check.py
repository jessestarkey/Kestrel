"""Check the architecture risk register against the threat models and the acceptances. AP-5.1.1.

The rules, from ASP Section 2:
  (1) Every entry has a unique ID, a known disposition, an owner, a rationale, an opening
      date, and a review date. A closed entry keeps its date and reason.
  (2) Its threat model is in the threat model register, its finding is in that model's
      risk tracking, and its component is the asset the finding's ID names.
  (3) An accepted or partially mitigated entry names the acceptance of that same finding,
      takes its owner, and reads its compensating measures from it. A deferred entry has
      no acceptance and lists its own compensating measures.
  (4) An open entry's review date is never after its acceptance's expiry, so the register
      reviews a risk no later than the acceptance ends. An open entry's acceptance is
      still granted.
  (5) Every acceptance of a threat model finding has an entry, and every finding a model
      marks accepted has one too.
  (6) ASP Section 2 names this register and its trend report.

Run from the repository root: python tools/architecture-risks/check.py [register.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import risks as R  # noqa: E402

reg = R.load(sys.argv[1] if len(sys.argv) > 1 else None)
accs = R.acceptances()
models = {m['id']: m for m in yaml.safe_load(open(os.path.join(R.ROOT, 'threat-models', 'register.yaml'), encoding='utf-8'))['models']}
asp = open(os.path.join(R.ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
DISPOSITIONS = {'accepted', 'partially-mitigated', 'deferred'}
errors = []


def tracking(model):
    path = os.path.join(R.ROOT, 'threat-models', model['model'], '08-risk-tracking.yml')
    return (yaml.safe_load(open(path, encoding='utf-8')) or {}).get('risk_tracking') or {} if os.path.exists(path) else {}


entries = reg.get('entries') or []
ids = [e.get('id') for e in entries]
covered = set()
for e in entries:
    eid = e.get('id')
    # (1)
    if not re.fullmatch(r'ARK-\d{4}-\d{3}', str(eid)) or ids.count(eid) > 1:
        errors.append(f'{eid}: needs a unique ARK ID')
    if e.get('disposition') not in DISPOSITIONS:
        errors.append(f"{eid}: disposition {e.get('disposition')} is not one of {sorted(DISPOSITIONS)}")
    for k in ('owner', 'rationale', 'opened', 'review_by'):
        if not e.get(k):
            errors.append(f'{eid}: has no {k}')
    closed = e.get('closed')
    if closed and not (closed.get('date') and closed.get('reason')):
        errors.append(f'{eid}: a closed entry keeps the date and the reason it closed')
    # (2)
    m = models.get(e.get('threat_model'))
    if not m or m.get('status') != 'modeled':
        errors.append(f"{eid}: threat model {e.get('threat_model')} is not a modeled entry in the register")
        continue
    rt = tracking(m)
    if e.get('finding') not in rt:
        errors.append(f"{eid}: finding {e.get('finding')} is not in {e['threat_model']}'s risk tracking")
    if e.get('component') != str(e.get('finding', '')).rsplit('@', 1)[-1]:
        errors.append(f"{eid}: component {e.get('component')} is not the asset the finding names")
    covered.add((e['threat_model'], e.get('finding')))
    # (3)
    acc = accs.get(e.get('acceptance'))
    if e.get('disposition') == 'deferred':
        if e.get('acceptance') or not isinstance(e.get('compensating'), list) or not e['compensating']:
            errors.append(f'{eid}: a deferred entry has no acceptance and lists its own compensating measures')
        continue
    if not acc or acc['source'].get('ref') != e['threat_model'] or acc['source'].get('finding') != e.get('finding'):
        errors.append(f"{eid}: acceptance {e.get('acceptance')} is not the acceptance of this finding")
        continue
    if acc['owner'] != e.get('owner'):
        errors.append(f"{eid}: owner {e.get('owner')} is not the acceptance's owner, {acc['owner']}")
    if e.get('compensating') != 'from the acceptance' or not acc.get('compensating'):
        errors.append(f'{eid}: reads its compensating measures from the acceptance, which must list them')
    # (4)
    if not closed:
        if R.day(e['review_by']) > R.expiry(acc):
            errors.append(f"{eid}: review date {e['review_by']} is after its acceptance's expiry, {R.expiry(acc)}")
        if acc.get('status') != 'granted':
            errors.append(f"{eid}: is open while acceptance {acc['id']} is {acc.get('status')}")

# (5)
for a in accs.values():
    if a['source'].get('kind') == 'Threat model' and (a['source']['ref'], a['source']['finding']) not in covered:
        errors.append(f"{a['id']}: accepts a threat model finding that has no architecture risk entry")
for mid, m in models.items():
    if m.get('status') != 'modeled':
        continue
    for fid, f in tracking(m).items():
        if (f or {}).get('status') == 'accepted' and (mid, fid) not in covered:
            errors.append(f'{mid}: finding {fid} is accepted in the model and has no architecture risk entry')

# (6)
for what, needle in {'the register': 'tools/architecture-risks/register.yaml', 'the trend report': 'tools/architecture-risks/trend.py'}.items():
    if needle not in asp:
        errors.append(f'ASP: does not name {what}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(entries)} architecture risks, {sum(1 for e in entries if not e.get('closed'))} open, each tied to its "
      f"threat model finding and acceptance, and every accepted design risk in the register")
