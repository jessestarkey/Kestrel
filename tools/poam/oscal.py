"""Build KESTREL's OSCAL POA&M from poam.yaml. RK-1.8, for GV-5.7's package, with each item's
risk register entry under RK-1.3.4.

Each register item becomes an OSCAL observation (how the weakness was found), a risk
(the weakness, its deadline, and the remediation with one task per milestone), and a
POA&M item linking the two. Each rebaseline and correction is a risk log entry, so the
export carries every item's full rebaseline history, as item 4 of the AO's decision on
IATT-2028-EXT requires of the package. The document imports the OSCAL SSP. Identifiers are UUIDv5
in the SSP's namespace, so the same register always builds the same file.

Run from the repository root: python tools/poam/oscal.py
With --check, it fails if the committed file differs from what it would write.
"""
import datetime as dt, json, os, sys, uuid

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'docs', '07-poam', 'kestrel-poam.oscal.json')
NS = uuid.UUID('6f1d4c2a-9b7e-4e1f-8a35-2c0d5e7b9a41')
METHOD = {'scan': 'TEST', 'test': 'TEST', 'inspection': 'EXAMINE', 'review': 'EXAMINE'}

items = yaml.safe_load(open(os.path.join(HERE, 'poam.yaml'), encoding='utf-8')).get('items') or []
# RK-1.3.4. Each item carries its risk register entry, from the link the register holds.
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
from links import risks_of_items  # noqa: E402
risk_of = risks_of_items(yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'register.yaml'), encoding='utf-8')))
NS_RISK = 'https://github.com/jessestarkey/Kestrel/ns/risk-register'
clock = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
ssp = json.load(open(os.path.join(ROOT, 'docs', '06-ssp', 'kestrel-ssp.oscal.json'), encoding='utf-8'))['system-security-plan']


def uid(*parts):
    return str(uuid.uuid5(NS, '/'.join(('poam',) + parts)))


def stamp(d):
    return f'{d}T00:00:00Z'


observations, risks, poam_items = [], [], []
for i in items:
    iid = i['id']
    obs, risk = uid(iid, 'observation'), uid(iid, 'risk')
    observations.append({
        'uuid': obs, 'title': f"{iid}: how the weakness was found",
        'description': f"Found by {i['method']} from {i['source']['kind']}, {i['source']['ref']}.",
        'methods': [METHOD[i['method']]], 'types': ['finding'], 'collected': stamp(i['opened'])})
    done = i['status'] == 'Completed'
    tasks = [{'uuid': uid(iid, 'milestone', str(n)), 'type': 'milestone', 'title': m['action'],
              'timing': {'on-date': {'date': stamp(m['due'])}}}
             for n, m in enumerate(i['milestones'], 1)]
    risks.append({
        'uuid': risk, 'title': iid, 'description': i['weakness'],
        'statement': f"Affects {', '.join(i['controls'])}. Severity {i['severity']} on the VPMP's scale. Owner: {i['owner']}.",
        'status': 'closed' if done else 'open',
        'deadline': stamp(i['scheduled_completion']),
        'remediations': [{'uuid': uid(iid, 'remediation'), 'lifecycle': 'completed' if done else 'planned',
                          'title': f'{iid} remediation', 'description': i['resources'], 'tasks': tasks}],
        'related-observations': [{'observation-uuid': obs}]})
    log = [{'uuid': uid(iid, kind, str(n)), 'title': f"{'Rebaseline' if kind == 'rebaseline' else 'Correction'} of {r['field']}",
            'start': stamp(r['date']), 'description': f"Moved from {r['from']} to {r['to']}. {r['reason']}"}
           for kind in ('rebaseline', 'correction') for n, r in enumerate(i.get(kind + 's') or [], 1)]
    if log:
        risks[-1]['risk-log'] = {'entries': log}
    poam_items.append({
        'uuid': uid(iid, 'item'), 'title': iid, 'description': i['weakness'],
        'props': [{'name': 'POAM-ID', 'value': iid}] + [{'name': 'risk-register-entry', 'ns': NS_RISK, 'value': r} for r in risk_of.get(iid, [])],
        'related-observations': [{'observation-uuid': obs}],
        'related-risks': [{'risk-uuid': risk}]})

doc = {'plan-of-action-and-milestones': {
    'uuid': uid('document'),
    'metadata': {'title': 'KESTREL Plan of Action and Milestones', 'last-modified': stamp(clock),
                 'version': clock, 'oscal-version': '1.1.2',
                 'remarks': 'Notional. Built from tools/poam/poam.yaml by tools/poam/oscal.py.'},
    'import-ssp': {'href': '../06-ssp/kestrel-ssp.oscal.json'},
    'system-id': ssp['system-characteristics']['system-ids'][0],
    'observations': observations, 'risks': risks, 'poam-items': poam_items}}
text = json.dumps(doc, indent=2, ensure_ascii=False) + '\n'

if '--check' in sys.argv:
    if not os.path.exists(OUT) or open(OUT, encoding='utf-8').read() != text:
        sys.exit('The OSCAL POA&M differs from poam.yaml. Run python tools/poam/oscal.py.')
    print(f'The OSCAL POA&M carries the register\'s {len(items)} items')
else:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
    print(f'Wrote {len(items)} items to {os.path.relpath(OUT, ROOT)}')
