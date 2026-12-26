"""Check the AI/ML supplier tiers and the supplier finding register. GV-4.6.1 and GV-4.6.2,
under the AI/ML Governance Charter's Section 6.

The rules:
  (1) Every catalog model or dataset an outside party supplies belongs to a tiered
      supplier, and each supplier names what it covers. Each supplier's
      starting tier is the one its supplier register tier gives, or the open source
      start, and its AI tier is what the rule gives for its exposures. Every exposure it
      names is a defined one.
  (2) Every supplier and finding was decided by a board supplier decision held with the
      catalog quorum, which names it.
  (3) Every finding names a supplier, a source, its Section 1 severity, a treatment, an
      owner, a target, and a state. An open finding's target has not passed.
  (4) An accepted residual is routed to an acceptance that exists and names the finding,
      and closes only once that acceptance is granted. If the acceptance later expires,
      the finding stays closed only while an open POA&M item takes its place. A closed finding of any other
      treatment names the control or fix and the date it closed.
  (5) Every vendor-hosted model in the Assets inventory names a vendor in the supplier
      register, the AI tier here that covers its catalog entry, its terms in the vendor
      API register, the version the model integrity record pins, its endpoint, and
      certified use cases among its own. Once a model's catalog entry is tiered, it is
      registered rather than left waiting (GV-4.6.3).
  (6) AI-8.3.3. Every supplier behind a vendor API in the serving path has a posture
      review on the annual cadence, by the ISSM, covering every dimension, with its next
      review due within a year and not passed. Each attestation either covers the
      model-serving product or is pending with a delivery record that exists. Each lapse
      names a finding here against that supplier.

A date still reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/ai/check_vendor_risk.py [vendor-risk.yaml]
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'vendor-risk.yaml'), encoding='utf-8'))
suppliers = load('tools', 'suppliers', 'suppliers.yaml')['suppliers']
catalog = {e['id']: e for e in load('tools', 'ai', 'catalog.yaml')['entries']}
board = load('tools', 'ai', 'board.yaml')
# The test passes a copy of the acceptance register as the second argument.
acc = {a['id']: a for a in (yaml.safe_load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 else load('tools', 'risk', 'acceptances.yaml'))['acceptances']}
poam_open = {i['id'] for i in load('tools', 'poam', 'poam.yaml')['items'] if i.get('status') != 'Completed'}
inv = load('infra', 'inventory', 'applications.yaml')
api_reg = load('tools', 'ai', 'vendor-apis.yaml')['apis']
apis = {a['id'] for a in api_reg}
issm = {l['holder'] for l in load('tools', 'appointments', 'register.yaml')['letters'] if l['role'] == 'ISSM' and l['status'] == 'current'}
pinned = {h['catalog_id']: h for h in load('infra', 'pipeline', 'model-integrity.yaml')['hosted_models']}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TREATMENTS = ('supplier fix', 'compensating control', 'accepted residual', 'stop use')
QUORUM = [{'chair', 'pmo-isse'}, {'privacy', 'counsel'}, {'ml-lead'}]
errors = []


def day(v):
    if v == 'DATE-PENDING':
        return None
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return False


def band(score):
    return 'Very Low' if score <= 3 else 'Low' if score <= 6 else 'Moderate' if score <= 12 else 'High' if score <= 16 else 'Very High'


tiers = reg['tiers']
start, exposures = reg['start'], reg['exposures']
sup = {s['id']: s for s in reg['suppliers']}
fin = {f['id']: f for f in reg.get('findings') or []}

# (1) Tiers.
covered = {}
for sid, s in sup.items():
    ids = s.get('supplier')
    ids = [ids] if isinstance(ids, str) else ids or []
    for i in ids:
        if i not in suppliers:
            errors.append(f'{sid}: names {i}, which is not in the supplier register')
    if ids and all(i in suppliers for i in ids):
        want = start['supplier_tier'][min(suppliers[i]['tier'] for i in ids)]
    else:
        want = start['open_source']
    if s.get('starting_tier') != want:
        errors.append(f'{sid}: starts at {want} from the supplier register, not {s.get("starting_tier")}')
    bad = set(s.get('exposures') or []) - set(exposures)
    if bad:
        errors.append(f'{sid}: names undefined exposures {sorted(bad)}')
    raised = tiers[min(tiers.index(want) + (1 if s.get('exposures') else 0), len(tiers) - 1)]
    if s.get('ai_tier') != raised:
        errors.append(f'{sid}: its exposures make its AI tier {raised}, not {s.get("ai_tier")}')
    for c in s.get('catalog') or []:
        if c not in catalog:
            errors.append(f'{sid}: names catalog entry {c}, which does not exist')
        covered[c] = sid
    if not s.get('catalog') and not s.get('product'):
        errors.append(f'{sid}: names the catalog entries or the product it covers')
for cid, e in catalog.items():
    outside = e.get('category') in ('model', 'dataset') and not str(e.get('publisher', '')).startswith('KESTREL')
    if outside and cid not in covered:
        errors.append(f'{cid}: an outside model or dataset with no AI supplier tier')

# (2) Board decisions.
decided_s, decided_f = set(), set()
for d in board.get('supplier_decisions') or []:
    present = set(d.get('present') or [])
    if not all(present & g for g in QUORUM) or d.get('outcome') != 'approved':
        errors.append(f'{d.get("id")}: a supplier decision is approved with the catalog quorum present')
        continue
    decided_s |= set(d.get('suppliers') or [])
    decided_f |= set(d.get('findings') or [])
for sid in sorted(set(sup) - decided_s):
    errors.append(f'{sid}: no board supplier decision tiers it')
for fid in sorted(set(fin) - decided_f):
    errors.append(f'{fid}: no board supplier decision treats it')

# (3) and (4) Findings.
for fid, f in fin.items():
    for k in ('supplier', 'source', 'finding', 'treatment', 'owner', 'target', 'state'):
        if not f.get(k):
            errors.append(f'{fid}: missing {k}')
    if f.get('supplier') not in sup:
        errors.append(f'{fid}: names supplier {f.get("supplier")}, which is not tiered here')
    l, i = f.get('likelihood'), f.get('impact')
    if l not in range(1, 6) or i not in range(1, 6) or f.get('severity') != band(l * i):
        errors.append(f'{fid}: its severity is Section 1\'s rating of its likelihood and impact')
    if f.get('treatment') not in TREATMENTS:
        errors.append(f'{fid}: a treatment is one of {", ".join(TREATMENTS)}')
    t = day(f.get('target'))
    if f.get('state') == 'open' and (not t or t < clock):
        errors.append(f'{fid}: an open finding\'s target has passed or is not a date')
    if f.get('state') not in ('open', 'closed'):
        errors.append(f'{fid}: a state is open or closed')
    if f.get('treatment') == 'accepted residual':
        a = acc.get(f.get('routed'))
        if not a or a['source'].get('ref') != fid:
            errors.append(f'{fid}: an accepted residual is routed to an acceptance that names it')
        elif f.get('state') == 'closed' and a.get('status') != 'granted' and not (
                a.get('status') == 'expired' and a.get('reopened') in poam_open):
            errors.append(f'{fid}: closed as accepted before {a["id"]} was granted, or after it expired with no open POA&M item in its place')
    elif f.get('state') == 'closed' and (not f.get('control') or day(f.get('closed')) is False or 'closed' not in f):
        errors.append(f'{fid}: a closed finding names its control or fix and the date it closed')

# (5) Registration in the authoritative inventory.
for mid, r in (inv.get('models') or {}).items():
    if r.get('origin') != 'third-party':
        continue
    entries = [c for c, e in catalog.items() if mid in (e.get('used_by') or []) and e.get('category') == 'model']
    tier = sup.get(r.get('ai_tier')) or {}
    if r.get('vendor') not in suppliers:
        errors.append(f'{mid}: a vendor-hosted model names vendor {r.get("vendor")}, which is not in the supplier register')
    if not tier or not set(entries) & set(tier.get('catalog') or []) or r.get('ai_tier') not in decided_s:
        errors.append(f'{mid}: registered before the board recorded a tier covering its catalog entry')
    if r.get('terms') not in apis:
        errors.append(f'{mid}: names terms {r.get("terms")}, which the vendor API register does not hold')
    pins = {str(pinned[c]['version']) for c in entries if c in pinned}
    if str(r.get('version')) not in pins:
        errors.append(f'{mid}: registered at version {r.get("version")}, but the model integrity record pins {sorted(pins)}')
    if not r.get('endpoint') or not r.get('model'):
        errors.append(f'{mid}: a registration names the model and the endpoint KESTREL reaches it through')
    if set(r.get('certified') or []) - set(r.get('use_cases') or []):
        errors.append(f'{mid}: lists a certified use case that does not run on it')
tiered = {m for t in sup.values() for c in t.get('catalog') or [] for m in catalog.get(c, {}).get('used_by') or []}
for mid in sorted(set(inv.get('vendor_models') or {}) & tiered):
    errors.append(f'{mid}: its supplier is tiered, so it is registered under GV-4.6.3 rather than left waiting')

# (6) Posture reviews of the suppliers behind each vendor API.
post = reg.get('posture') or {}
COVERS = {'attestation scope', 'attestation exceptions', 'subprocessors', 'architecture changes', 'incident notification', 'retirement notices'}
if post.get('cadence') != 'Periodic (Annual)' or post.get('reviewer') != 'ISSM' or not COVERS <= set(post.get('covers') or []):
    errors.append('posture: the review is annual, by the ISSM, and covers every dimension')
reviews = post.get('reviews') or []
for a in api_reg:
    behind = {sid for sid, s in sup.items() if set(a['catalog_ids']) & set(s.get('catalog') or [])}
    for sid in sorted(behind):
        if not any(r.get('supplier') == sid and r.get('api') == a['id'] for r in reviews):
            errors.append(f"posture: {sid} stands behind the {a['id']} API but has no posture review")
# Only the latest review of a supplier and API must still be current. An earlier one
# keeps the next date it set, which the later review met.
latest = {}
for r in reviews:
    k, rd = (r.get('supplier'), r.get('api')), day(r.get('date'))
    if rd and (k not in latest or rd > day(latest[k].get('date'))):
        latest[k] = r
for r in reviews:
    tag = f"posture {r.get('supplier')}"
    if r.get('supplier') not in sup or r.get('api') not in apis:
        errors.append(f'{tag}: names a supplier or API that does not exist')
    if r.get('by') not in issm:
        errors.append(f'{tag}: reviewed by {r.get("by")}, who is not the current ISSM')
    d, nd = day(r.get('date')), day(r.get('next_due'))
    passed = nd and nd < clock and latest.get((r.get('supplier'), r.get('api'))) is r
    if d is False or (d and d > clock) or not nd or passed or (nd - (d or clock)).days > 366:
        errors.append(f'{tag}: the review is dated on or before the clock, and the next falls within a year of it and has not passed')
    if not r.get('attestations'):
        errors.append(f'{tag}: names the attestations it read')
    for at in r.get('attestations') or []:
        if at.get('delivery') and not os.path.exists(os.path.join(ROOT, at['delivery'])):
            errors.append(f"{tag}: {at.get('name')} names a delivery record that does not exist")
        if at.get('covers_product') is True:
            continue
        if at.get('covers_product') != 'pending' or not at.get('delivery'):
            errors.append(f"{tag}: {at.get('name')} must cover the model-serving product, or be pending with a delivery record")
    for k in ('exceptions', 'subprocessors', 'architecture', 'incident_notification'):
        if not r.get(k):
            errors.append(f'{tag}: records what it found for {k}')
    for fid in r.get('lapses') or []:
        if fin.get(fid, {}).get('supplier') != r.get('supplier'):
            errors.append(f'{tag}: lapse {fid} is not a finding against this supplier')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
by = ', '.join(f"{t} {sum(s['ai_tier'] == t for s in sup.values())}" for t in reversed(tiers))
print(f'{len(sup)} AI suppliers tiered ({by}), and {sum(f["state"] == "open" for f in fin.values())} of {len(fin)} findings open, each treated by the board')
