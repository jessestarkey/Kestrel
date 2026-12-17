"""Check the threat model register and each model's design gate. AP-1.4.3 and AP-1.4.4.

The rules, from ASP Section 2:
  (1) The register names one engine, pinned to a full commit, and the threat model
      workflow builds that same commit.
  (2) Every Application Intake record has exactly one register entry, under its own name,
      and the entry's rigor is the one the record's answers require. AP-1.4.3.
  (3) Every model folder has exactly one modeled entry, and every modeled entry's folder
      exists. A pending entry has a due date the clock has not passed.
  (4) A modeled entry's gate was reviewed by the PMO ISSE named in the review board
      register, on or after the intake approval and not after the clock.
  (5) The gate snapshot is the model's run on the register's engine.
  (6) Every Critical or High finding is mitigated in the design, inherited, a false
      positive, or accepted. A mitigation names a security design row of the model or
      states the control. An acceptance names its expiration. Anything else is open.
  (7) Every Elevated finding has a tracking entry with an owner, a due date, and a ticket,
      unless it is resolved.
  (8) The gate's decision is cleared only with nothing open, and returned otherwise. The
      review lists exactly the findings left open.
  (9) Every tracking entry matches at least one finding of the run, so no stale decision
      lingers in the ledger.

Usage:
    python tools/threat-models/check_gate.py [--root DIR] [--risks risks.json --model ID]

With --risks, the given run of one model is gated instead of its snapshot, which is how
the threat model workflow gates a fresh run.
"""
import datetime
import fnmatch
import glob
import json
import os
import re
import sys

import yaml

ARGS = sys.argv[1:]


def opt(name):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else None


ROOT = opt('--root') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TM = os.path.join(ROOT, 'threat-models')
sys.path.insert(0, os.path.join(ROOT, 'infra', 'jira'))
import intake as I  # noqa: E402

errors = []
reg = yaml.safe_load(open(os.path.join(TM, 'register.yaml'), encoding='utf-8'))
form = I.load(os.path.join(ROOT, 'infra', 'jira', 'intake.yaml'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
board = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'board.yaml'), encoding='utf-8'))
isse = next((m.get('holder') for m in board.get('members', []) if m.get('position') == 'pmo-isse'), None)


def day(v):
    # DATE-PENDING is a lane's placeholder for a review the coordinator dates. Until it is
    # filled it reads as the clock's date.
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


# (1) The engine.
commit = str(reg.get('engine', {}).get('commit', ''))
if not re.fullmatch(r'[0-9a-f]{40}', commit):
    errors.append('engine: the Threagile fork must be pinned to a full commit')
wf_path = os.path.join(ROOT, '.github', 'workflows', 'threat-models.yml')
if not os.path.isfile(wf_path) or commit not in open(wf_path, encoding='utf-8').read():
    errors.append('engine: the threat model workflow does not build the pinned commit')

# (2) and (3) Entries against intake records and model folders.
records = {os.path.basename(p): yaml.safe_load(open(p, encoding='utf-8'))
           for p in glob.glob(os.path.join(ROOT, 'infra', 'jira', 'records', '*.yaml'))}
entries = reg.get('models') or []
seen = {}
for e in entries:
    seen.setdefault(e.get('intake'), []).append(e['id'])
for rec in sorted(records):
    if len(seen.get(rec, [])) != 1:
        errors.append(f'{rec}: needs exactly one register entry, and has {len(seen.get(rec, []))}')
folders = {os.path.basename(d) for d in glob.glob(os.path.join(TM, 'models', 'modular-apps-repo', '*')) if os.path.isdir(d)}
modeled = [os.path.basename(e.get('model', '')) for e in entries if e.get('status') == 'modeled']
for f in sorted(folders):
    if modeled.count(f) != 1:
        errors.append(f'models/modular-apps-repo/{f}: needs exactly one modeled register entry')

for e in entries:
    where = e.get('id', '(no id)')
    r = records.get(e.get('intake'))
    if not r:
        errors.append(f'{where}: names intake record {e.get("intake")}, which is not filed')
        continue
    if e.get('application') != r.get('record'):
        errors.append(f'{where}: is named {e.get("application")}, but its intake record is {r.get("record")}')
    if e.get('rigor') != I.rigor(form, r):
        errors.append(f'{where}: records {e.get("rigor")} rigor, but its intake answers require {I.rigor(form, r)}')
    if e.get('status') == 'pending':
        if not e.get('due'):
            errors.append(f'{where}: is pending with no due date')
        elif day(e['due']) < clock:
            errors.append(f'{where}: its threat model was due {e["due"]} and is not modeled')
        continue
    if e.get('status') != 'modeled':
        errors.append(f'{where}: has status {e.get("status")}, not modeled or pending')
        continue
    folder = os.path.join(TM, e.get('model', ''))
    if not os.path.isdir(folder):
        errors.append(f'{where}: its model folder {e.get("model")} does not exist')
        continue

    # (4) The review.
    g = e.get('gate') or {}
    if not isse or g.get('reviewer') != isse:
        errors.append(f'{where}: the gate must be reviewed by the PMO ISSE, {isse}')
    if not g.get('date') or day(g['date']) < day(r.get('approved')) or day(g['date']) > clock:
        errors.append(f'{where}: the gate review date must fall between the intake approval and the clock')

    # (5) The run.
    run_path = opt('--risks') if opt('--model') == e['id'] else None
    if run_path:
        risks = [{'id': x['synthetic_id'], 'severity': x.get('severity') or 'none'} for x in json.load(open(run_path, encoding='utf-8'))]
    else:
        snap_path = os.path.join(TM, g.get('snapshot', ''))
        if not os.path.isfile(snap_path):
            errors.append(f'{where}: its gate snapshot {g.get("snapshot")} does not exist')
            continue
        snap = json.load(open(snap_path, encoding='utf-8'))
        if snap.get('model') != e['id'] or snap.get('engine_commit') != commit:
            errors.append(f'{where}: the gate snapshot is not this model run on the pinned engine')
        risks = snap.get('risks') or []

    model = {}
    for name in ('02-abuse-and-reqs.yml', '08-risk-tracking.yml'):
        model.update(yaml.safe_load(open(os.path.join(folder, name), encoding='utf-8')) or {})
    rows = {row.get('name') for rs in (model.get('security_design') or {}).values() for row in rs or []}
    tracking = model.get('risk_tracking') or {}

    def entry(rid):
        if rid in tracking:
            return rid, tracking[rid]
        for k, v in tracking.items():
            if '*' in k and fnmatch.fnmatchcase(rid, k):
                return k, v
        return None, None

    # (6) and (7) The severity table.
    opened = []
    used = set()
    for x in risks:
        key, t = entry(x['id'])
        if key:
            used.add(key)
        sev = x['severity']
        status = (t or {}).get('status')
        text = ' '.join(str((t or {}).get('justification') or '').split())
        if sev in ('critical', 'high'):
            if status == 'mitigated':
                cited = [n for n in rows if n and n in text]
                if ' row' in text and not cited:
                    errors.append(f'{where}: {x["id"]} cites a design row the model does not have')
                if ' row' not in text and not (text.startswith('Mitigated:') or text.startswith('Inherited')):
                    errors.append(f'{where}: {x["id"]} is mitigated without naming a design row or stating the control')
            elif status == 'accepted':
                if 'Expiration:' not in text or not (t or {}).get('ticket'):
                    errors.append(f'{where}: {x["id"]} is accepted with no expiration or no ticket')
            elif status == 'false-positive':
                if len(text) < 40:
                    errors.append(f'{where}: {x["id"]} is a false positive with no reason')
            else:
                opened.append(x['id'])
        elif sev == 'elevated':
            if status in ('mitigated', 'false-positive', 'accepted'):
                continue
            if not t or not t.get('ticket') or 'Owner:' not in text or not re.search(r'Due: [0-9]{4}-[0-9]{2}-[0-9]{2}', text):
                errors.append(f'{where}: {x["id"]} is Elevated with no owner, due date, and ticket')

    # (8) The decision.
    if g.get('decision') == 'cleared' and opened:
        errors.append(f'{where}: the gate is cleared, but {len(opened)} Critical or High findings are open: {", ".join(opened)}')
    if g.get('decision') == 'returned' and not opened:
        errors.append(f'{where}: the gate is returned, but no Critical or High finding is open')
    if sorted(g.get('open') or []) != sorted(opened):
        errors.append(f'{where}: the open findings are not the ones the gate review lists: {", ".join(sorted(opened)) or "none"}')
    if g.get('decision') not in ('cleared', 'returned'):
        errors.append(f'{where}: the gate decision must be cleared or returned')

    # (9) No stale decisions.
    for k in sorted(set(tracking) - used):
        errors.append(f'{where}: tracking entry {k} matches no finding of the run')
    e['_open'] = opened

if errors:
    sys.exit('\n'.join(errors))
mod = [e for e in entries if e.get('status') == 'modeled']
print(f'Threat model register: {len(entries)} entries for {len(records)} intake records, {len(mod)} modeled, '
      + ', '.join(f'{e["id"]} {e["gate"]["decision"]} with {len(e["_open"])} open' for e in mod))
