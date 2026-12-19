"""Check the design risks in KESTREL's risk register against the threat models. AP-5.1.1.

check_register.py holds every entry to the register's procedure. This check adds the rules
ASP Section 2 sets for a design risk, an entry with an architecture block:
  (1) A design risk arrives through the architecture-risk intake route, and every entry on
      that route carries an architecture block with a known disposition.
  (2) Its threat model is in the threat model register, its finding is in that model's
      risk tracking, and its component is the asset the finding's ID names.
  (3) An accepted or partially mitigated design risk is accepted in the register, links to
      the acceptance of that same finding, and reads its compensating measures from it. A
      deferred one has no acceptance, stays open, and lists its own compensating measures.
  (4) An open design risk's review date is never after its acceptance's expiry, so the
      register reviews it no later than the acceptance ends.
  (5) Every acceptance of a threat model finding, and every finding a model marks
      accepted, has a design risk entry, so no accepted design risk sits outside the register.
  (6) ASP Section 2 names the register and the trend report.

Run from the repository root: python tools/risk/check_architecture.py [register.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import architecture as R  # noqa: E402

reg = R.register(sys.argv[1] if len(sys.argv) > 1 else None)
accs = R.acceptances()
models = {m['id']: m for m in yaml.safe_load(open(os.path.join(R.ROOT, 'threat-models', 'register.yaml'), encoding='utf-8'))['models']}
asp = open(os.path.join(R.ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
errors = []


def tracking(model):
    path = os.path.join(R.ROOT, 'threat-models', model['model'], '08-risk-tracking.yml')
    return (yaml.safe_load(open(path, encoding='utf-8')) or {}).get('risk_tracking') or {} if os.path.exists(path) else {}


covered = set()
for e in reg.get('risks') or []:
    rid, a = e.get('id', '?'), e.get('architecture')
    # (1)
    on_route = (e.get('source') or {}).get('route') == 'architecture-risk'
    if on_route != bool(a):
        errors.append(f'{rid}: a design risk comes through the architecture-risk route, and every entry on it carries an architecture block')
    if not a:
        continue
    if a.get('disposition') not in R.DISPOSITIONS:
        errors.append(f"{rid}: disposition {a.get('disposition')} is not one of {sorted(R.DISPOSITIONS)}")
    # (2)
    m = models.get(a.get('threat_model'))
    if not m or m.get('status') != 'modeled':
        errors.append(f"{rid}: threat model {a.get('threat_model')} is not a modeled entry in the register")
        continue
    if a.get('finding') not in tracking(m):
        errors.append(f"{rid}: finding {a.get('finding')} is not in {a['threat_model']}'s risk tracking")
    if a.get('component') != str(a.get('finding', '')).rsplit('@', 1)[-1]:
        errors.append(f"{rid}: component {a.get('component')} is not the asset the finding names")
    covered.add((a['threat_model'], a.get('finding')))
    # (3)
    if a.get('disposition') == 'deferred':
        if e.get('acceptance') or e.get('treatment') == 'accept' or e.get('status') == 'accepted' \
                or not isinstance(a.get('compensating'), list) or not a['compensating']:
            errors.append(f'{rid}: a deferred design risk has no acceptance, stays open, and lists its own compensating measures')
        continue
    acc = accs.get(e.get('acceptance'))
    if e.get('treatment') != 'accept' or not acc or acc['source'].get('ref') != a['threat_model'] \
            or acc['source'].get('finding') != a.get('finding'):
        errors.append(f"{rid}: an accepted design risk links to the acceptance of its own finding, not {e.get('acceptance')}")
        continue
    if a.get('compensating') != 'from the acceptance' or not acc.get('compensating'):
        errors.append(f'{rid}: reads its compensating measures from the acceptance, which must list them')
    # (4)
    if e.get('status') != 'closed' and R.day(e['review_date']) > R.expiry(acc):
        errors.append(f"{rid}: review date {e['review_date']} is after its acceptance's expiry, {R.expiry(acc)}")

# (5)
for acc in accs.values():
    if acc['source'].get('kind') == 'Threat model' and (acc['source']['ref'], acc['source']['finding']) not in covered:
        errors.append(f"{acc['id']}: accepts a threat model finding that has no design risk entry in the register")
for mid, m in models.items():
    if m.get('status') != 'modeled':
        continue
    for fid, f in tracking(m).items():
        if (f or {}).get('status') == 'accepted' and (mid, fid) not in covered:
            errors.append(f'{mid}: finding {fid} is accepted in the model and has no design risk entry in the register')

# (6)
for what, needle in {'the register': 'tools/risk/register.yaml', 'the trend report': 'tools/risk/architecture_trend.py'}.items():
    if needle not in asp:
        errors.append(f'ASP: does not name {what}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
risks = R.design_risks(reg)
print(f"{len(risks)} design risks in the risk register, {sum(e.get('status') != 'closed' for e in risks)} open, each tied to "
      'its threat model finding and acceptance, and every accepted design risk entered')
