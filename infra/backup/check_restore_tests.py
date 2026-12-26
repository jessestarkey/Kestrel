"""Check the restore testing strategy and every quarter's restore record. RC-3.2.1 and RC-3.2.2.

The strategy's rules:
  (1) Every sampled system is in the coverage baseline and not a gap. A quarter that has
      opened by the demo clock samples only systems in place by the quarter's end, from
      each system's in_place_since date where the baseline gives one.
  (2) Every quarter samples each recovery objective, and the year's quarters are
      consecutive. A quarter that has opened skips an objective with no system in place
      by its end.
  (3) Across the year, every system at the 4h objective is restored at least once, every
      service export in place is restored at least once, and each yearly full restore is
      held. A fleet capture is sampled only from the fleet workstream's start, by Fleet
      Operations.
  (4) The pass criterion, the isolated environment, and the prerequisites are stated,
      and the Contingency Plan's Section 5 links this strategy.

Each record's rules, for restore-tests/<quarter>.yaml:
  (5) It restores every system its quarter samples, each by its named procedure, in an
      isolated environment, performed by someone other than the procedure's author.
  (6) Each restore records its elapsed time and data lost, which match its measurement in
      objective-validation.yaml, and every improvised step names the defect raised
      against the procedure.

Run from the repository root: python infra/backup/check_restore_tests.py [strategy]
"""
import datetime, glob, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
strat = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'restore-testing.yaml'), encoding='utf-8'))
systems = {s['name']: s for s in yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))['systems']}
exports = yaml.safe_load(open(os.path.join(HERE, 'exports.yaml'), encoding='utf-8'))['exports']
validation = yaml.safe_load(open(os.environ.get('RESTORE_VALIDATION') or os.path.join(HERE, 'objective-validation.yaml'), encoding='utf-8'))
records_dir = os.environ.get('RESTORE_RECORDS') or os.path.join(HERE, 'restore-tests')
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
day = lambda v: v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
OBJECTIVES = ['4h', '24h', '7d']
errors = []
quarters = strat.get('quarters') or []
fleet = strat.get('fleet') or {}

# (1) and (2) Each quarter.
for i, q in enumerate(quarters):
    qn, opens = q.get('quarter', '?'), day(q['opens'])
    ends = opens + datetime.timedelta(days=91)
    in_place = lambda s: s.get('status') == 'in-place' and day(s.get('in_place_since') or opens) < ends
    seen = set()
    for smp in q.get('samples') or []:
        s = systems.get(smp.get('system'))
        if not s or s.get('status') == 'gap':
            errors.append(f'(1) {qn}: samples {smp.get("system")!r}, which is not a protected system in the baseline')
            continue
        if opens <= clock and not in_place(s):
            errors.append(f'(1) {qn}: has opened, but samples {smp["system"]}, which is not yet in place')
        if not str(smp.get('procedure', '')).strip():
            errors.append(f'(1) {qn}: names no written procedure for {smp["system"]}')
        if smp['system'] in fleet.get('systems', []):
            if opens < day(fleet['from']) or smp.get('performer') != fleet.get('performer'):
                errors.append(f'(3) {qn}: a fleet capture is restored only from {fleet.get("from")}, by {fleet.get("performer")}')
        seen.add(str(s['recovery_objective']))
    # A quarter already open cannot restore what is not built, so it samples only the
    # objectives that have a system in place. A later quarter samples every objective.
    live = {str(s['recovery_objective']) for s in systems.values() if in_place(s)}
    for o in OBJECTIVES:
        if o not in seen and (opens > clock or o in live):
            errors.append(f'(2) {qn}: samples nothing at the {o} objective')
    if i and (opens - day(quarters[i - 1]['opens'])).days not in range(89, 93):
        errors.append(f'(2) {qn}: does not follow the quarter before it')

# (3) The year.
sampled = {smp['system'] for q in quarters for smp in q.get('samples') or []}
fulls = {smp['system'] for q in quarters for smp in q.get('samples') or [] if smp.get('kind') == 'full'}
for n, s in systems.items():
    if str(s['recovery_objective']) == '4h' and s.get('status') != 'gap' and n not in sampled:
        errors.append(f'(3) {n}: is at the 4h objective, but no quarter restores it')
for e in exports:
    if e['status'] == 'in-place' and e['system'] not in sampled:
        errors.append(f"(3) {e['system']}: its {e['id']} export is never restored")
for f in strat.get('yearly_full') or []:
    if f not in fulls:
        errors.append(f'(3) {f}: no quarter holds its yearly full restore')

# (4) What the strategy states.
for k in ('pass', 'environment', 'prerequisites'):
    if not strat.get(k):
        errors.append(f'(4) the strategy states no {k}')
for p in strat.get('prerequisites') or []:
    if p not in systems:
        errors.append(f'(4) prerequisite {p!r} is not in the baseline')
sec5 = cp.split('## 5.', 1)[1].split('## 6.', 1)[0] if '## 5.' in cp else ''
if 'infra/backup/restore-testing.yaml' not in sec5:
    errors.append("(4) the Contingency Plan's Section 5 does not link the restore testing strategy")

# (5) and (6) The records.
meas = {m.get('id'): m for m in validation.get('measurements') or []}
by_quarter = {q['quarter']: q for q in quarters}
records = sorted(glob.glob(os.path.join(records_dir, '*.yaml')))
for path in records:
    rec = yaml.safe_load(open(path, encoding='utf-8'))
    qn = rec.get('quarter')
    q = by_quarter.get(qn)
    if not q:
        errors.append(f'(5) {os.path.basename(path)}: quarter {qn} is not in the strategy')
        continue
    restored = {r.get('system') for r in rec.get('restores') or []}
    for smp in q.get('samples') or []:
        if smp['system'] not in restored:
            errors.append(f'(5) {qn}: {smp["system"]} was sampled but not restored')
    want = {smp['system']: smp['procedure'] for smp in q.get('samples') or []}
    for r in rec.get('restores') or []:
        who = f'{qn} {r.get("system")}'
        if r.get('procedure') != want.get(r.get('system')):
            errors.append(f'(5) {who}: did not follow its named procedure')
        if r.get('environment') != 'isolated':
            errors.append(f'(5) {who}: was not restored into an isolated environment')
        if not r.get('performer') or r.get('performer') == r.get('procedure_author'):
            errors.append(f'(5) {who}: was performed by the procedure\'s own author')
        if not isinstance(r.get('elapsed'), int) or not isinstance(r.get('data_lost'), int):
            errors.append(f'(6) {who}: needs its elapsed time and data lost in minutes')
        m = meas.get(r.get('measurement'))
        if not m or m.get('system') != r.get('system') or m.get('elapsed') != r.get('elapsed') or m.get('data_lost') != r.get('data_lost'):
            errors.append(f'(6) {who}: its measurement in objective-validation.yaml is missing or differs')
        for st in r.get('improvised_steps') or []:
            if not st.get('defect'):
                errors.append(f'(6) {who}: an improvised step names no defect against the procedure')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(quarters)} quarters from {quarters[0]["quarter"]}, each sampling every objective with a system in place, restoring all '
      f'{sum(1 for s in systems.values() if str(s["recovery_objective"]) == "4h")} systems at the 4h objective and every export in a year, '
      f'and {len(records)} quarterly records checked')
