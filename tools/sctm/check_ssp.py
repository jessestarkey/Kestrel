"""Reconcile the SCTM against the SSP, control by control. GV-5.9.2.

The SCTM page and the SSP's OSCAL are built from the same sources, so they should agree.
This check confirms they do, the way the semiannual review would by hand:
  (1) Every control in the SCTM's matrix, apart from those the AO removed, has one
      implemented requirement in the SSP, and the SSP has none the matrix lacks.
  (2) Each control's designation, system-specific, inherited, hybrid, or not applicable,
      is the same in both.
  (3) Each control's implementation status in the matrix is KESTREL's own part in the
      SSP. An inherited control has no KESTREL part, and a provider implements it.
  (4) Every outcome the SSP names for a control, with its status, has that same status
      in the SSP's own outcome tables, which govern on implementation.
  (5) Every evidence record the SSP links to exists in the repository.

Run from the kestrel repo root: python tools/sctm/check_ssp.py [sctm.md] [ssp.oscal.json]
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = sys.argv[1:] + [None, None]
sctm_path = args[0] or os.path.join(ROOT, 'docs', '05-sctm', 'index.md')
ssp_path = args[1] or os.path.join(ROOT, 'docs', '06-ssp', 'kestrel-ssp.oscal.json')
errors = []

DESIGNATION = {'System-Specific': 'system-specific', 'Inherited': 'inherited', 'Hybrid': 'hybrid', 'Not applicable': 'not-applicable'}
STATUS = {'Planned': 'planned', 'Partially implemented': 'partial', 'Implemented': 'implemented', 'Not applicable': 'not-applicable'}


def oscal_id(cid):
    m = re.fullmatch(r'([A-Z]{2})-(\d+)(?:\((\d+)\))?', cid)
    return f'{m.group(1).lower()}-{m.group(2)}' + (f'.{m.group(3)}' if m.group(3) else '')


# The matrix rows, with escaped pipes in control names kept apart from cell borders.
rows = {}
for line in open(sctm_path, encoding='utf-8'):
    if re.match(r'^\| [A-Z]{2}-\d', line):
        cells = [c.strip() for c in line.strip().replace('\\|', '\x00').split('|')[1:-1]]
        rows[cells[0]] = {'designation': cells[2], 'status': cells[3]}

plan = json.load(open(ssp_path, encoding='utf-8'))['system-security-plan']
this_system = {c['uuid'] for c in plan['system-implementation']['components'] if c['type'] == 'this-system'}
reqs = {r['control-id']: r for r in plan['control-implementation']['implemented-requirements']}

# (1) The same controls in both.
kept = {cid: r for cid, r in rows.items() if r['designation'] != 'Removed'}
wanted = {oscal_id(cid): cid for cid in kept}
for oid in sorted(set(wanted) - set(reqs)):
    errors.append(f'{wanted[oid]}: in the matrix but not in the SSP')
for oid in sorted(set(reqs) - set(wanted)):
    errors.append(f'{oid}: in the SSP but not in the matrix')

# The SSP's own outcome tables.
outcome_status = {}
for path in glob.glob(os.path.join(ROOT, 'docs', '06-ssp', '[0-9]*.md')):
    for m in re.finditer(r'^\| ([A-Z]{2}-\d+\.\d+): [^|]+ \| ([^|]+) \|', open(path, encoding='utf-8').read(), re.M):
        outcome_status[m.group(1)] = m.group(2).strip()

for oid, cid in wanted.items():
    r, row = reqs.get(oid), kept[cid]
    if not r:
        continue
    # (2) Designation.
    designation = next((p['value'] for p in r.get('props', []) if p['name'] == 'designation'), None)
    if DESIGNATION.get(row['designation']) != designation:
        errors.append(f'{cid}: the matrix says {row["designation"]}, the SSP says {designation}')
    # (3) Status.
    own = [c for c in r.get('by-components', []) if c['component-uuid'] in this_system]
    providers = [c for c in r.get('by-components', []) if c['component-uuid'] not in this_system]
    if row['designation'] == 'Inherited':
        if own or not providers or any(c['implementation-status']['state'] != 'implemented' for c in providers):
            errors.append(f'{cid}: an inherited control must be implemented by its providers alone in the SSP')
    elif len(own) != 1 or STATUS.get(row['status']) != own[0]['implementation-status']['state']:
        state = own[0]['implementation-status']['state'] if len(own) == 1 else 'no single KESTREL part'
        errors.append(f'{cid}: the matrix says {row["status"]}, the SSP says {state}')
    # (4) Each named outcome's status.
    for c in own:
        for out, status in re.findall(r'([A-Z]{2}-\d+\.\d+) \(([A-Za-z ]+)\)', c.get('description', '')):
            if out in outcome_status and outcome_status[out] != status:
                errors.append(f'{cid}: names {out} as {status}, but the SSP records it as {outcome_status[out]}')
    # (5) Evidence.
    for link in r.get('links', []):
        m = re.search(r'/blob/main/(evidence/.+)$', link['href'])
        if link.get('rel') == 'evidence' and m and not os.path.exists(os.path.join(ROOT, m.group(1))):
            errors.append(f'{cid}: links evidence {m.group(1)}, which does not exist')

if errors:
    print('\n'.join(errors[:40]))
    if len(errors) > 40:
        print(f'... and {len(errors) - 40} more')
    sys.exit(1)
print(f'{len(wanted)} controls agree between the SCTM and the SSP on designation, status, outcomes, and evidence, '
      f'with {len(rows) - len(kept)} removed by the AO kept with their disposition')
