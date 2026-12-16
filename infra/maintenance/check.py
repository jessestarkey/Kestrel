"""Check KESTREL's maintenance records, tools, and support. DI-2.4.2 to DI-2.4.4.

The rules, from the SADD's design for DI-2.4 and CMP Section 14:
  (1) Support: every component names a supplier in the supplier register, a recovery
      objective the business impact analysis sets, and a way to restore it. The faster
      of its agreement and its spare, plus its rebuild, fits inside the objective's
      recovery time. A component with no hardware agreement holds a spare.
  (2) Tools: every tool is approved by the Security Team within the review period on the
      clock's date, is inspected on entry, and, when it can hold program information,
      leaves only sanitized, destroyed, never, or under a recorded exemption. A
      vendor-owned tool that holds information leaves only under an exemption.
  (3) Records: the maintenance request carries the fields CMP Section 14 relies on, moves
      through its states in order, and gates approval, tools, escort, sanitization of
      removed components, and the post-maintenance compliance scan.

Run from the repository root: python infra/maintenance/check.py [--dir DIR] [--as-of YYYY-MM-DD]
"""
import argparse, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument('--dir', default=HERE)
ap.add_argument('--as-of')
args = ap.parse_args()
on = dt.date.fromisoformat(args.as_of or json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def load(name):
    return yaml.safe_load(open(os.path.join(args.dir, name), encoding='utf-8'))


support, tools, flow = load('support.yaml'), load('tools.yaml'), load('workflow.yaml')
suppliers = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'suppliers', 'suppliers.yaml'), encoding='utf-8'))['suppliers']
objectives = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'business-impact.yaml'), encoding='utf-8'))['objectives']
errors = []

# (1) Support agreements and spares.
for c in support['components']:
    where = c.get('id', '?')
    if c.get('supplier') not in suppliers:
        errors.append(f"{where}: {c.get('supplier')} is not in the supplier register")
    obj = objectives.get(c.get('objective'))
    if not obj:
        errors.append(f"{where}: {c.get('objective')} is not a recovery objective")
        continue
    ways = [h for h in ((c.get('agreement') or {}).get('replace_hours'), (c.get('spare') or {}).get('swap_hours')) if h is not None]
    if not ways:
        errors.append(f'{where}: has neither an agreement that replaces it nor a spare')
        continue
    if c.get('hardware_agreement') == 'none' and not (c.get('spare') or {}).get('held'):
        errors.append(f'{where}: no agreement covers its hardware, so it must hold a spare')
    restore = min(ways) + c.get('rebuild_hours', 0)
    if restore * 60 > obj['rto']:
        errors.append(f"{where}: restores in {restore} hours, beyond its {c['objective']} objective's recovery time")
    if not c.get('why'):
        errors.append(f'{where}: does not say why the mission cannot absorb its failure')

# (2) Tools.
EXITS = {'sanitized', 'destroyed', 'stays', 'exemption'}
for t in tools['tools']:
    where = t.get('id', '?')
    if t.get('approved_by') != 'Security Team' or not t.get('approved'):
        errors.append(f'{where}: must be approved by the Security Team')
    elif (on - dt.date.fromisoformat(str(t['approved']))).days > tools['review_days']:
        errors.append(f"{where}: its approval of {t['approved']} is past its yearly review")
    if not t.get('entry'):
        errors.append(f'{where}: states no inspection on entry')
    if t.get('exit') not in EXITS:
        errors.append(f"{where}: {t.get('exit')} is not an exit rule")
    if t.get('exit') == 'exemption' and not t.get('exemption'):
        errors.append(f'{where}: an exemption must be recorded')
    if t.get('vendor_owned') and t.get('holds_program_information') and t.get('exit') != 'exemption':
        errors.append(f'{where}: a vendor-owned tool that holds information leaves only under a recorded exemption')

# (3) The maintenance record.
fields = {f['name']: f for f in flow['fields']}
for need in ('Assets', 'Tools', 'Window', 'Post-maintenance check'):
    if not fields.get(need, {}).get('required'):
        errors.append(f'record: {need} must be a required field')
if 'Components removed' not in fields or 'Escort' not in fields:
    errors.append('record: must carry the components removed and the escort')
if flow['states'] != ['Requested', 'Approved', 'In progress', 'Post-maintenance check', 'Closed']:
    errors.append('record: the states must run Requested, Approved, In progress, Post-maintenance check, Closed')
gates = {k: ' '.join(v).lower() for k, v in flow['gates'].items()}
for state, words in (('Approved', ['owning team', 'tier 0']), ('In progress', ['tools.yaml', 'escort', 'sanitized']),
                     ('Post-maintenance check', ['sanitization certificate']), ('Closed', ['compliance scan', 'change record'])):
    for w in words:
        if w not in gates.get(state, ''):
            errors.append(f'record: the gate into {state} must cover {w}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Maintenance on {on}: {len(support['components'])} components restorable within their objectives, "
      f"{len(tools['tools'])} approved tools with exit rules, and a {len(flow['states'])}-state record with its gates")
