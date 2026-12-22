"""Decide which source a system may be restored from after an incident. RS-3.6.1, under
IRP Section 5 and infra/response/recovery.yaml.

The incident lead runs this before the Contingency Plan's restoration of a system
begins, and its answer goes on the incident record. A candidate qualifies when it was
created before the earliest confirmed adversary activity, less the register's margin,
and its scan for the incident's indicators came back clean. The newest qualifying
candidate is approved. With none, the answer is to rebuild and restore data only.

Input, as JSON:
  {"incident": "INC-YYYY-NNNN", "system": "...", "earliest_activity": "YYYY-MM-DDTHH:MM:SSZ",
   "candidates": [{"id": "...", "kind": "veeam|azure-backup|artifactory|golden-image|opentofu",
                   "created": "YYYY-MM-DDTHH:MM:SSZ", "scan": "clean|found|not-run"}]}
Run: python infra/response/restore_gate.py gate.json
It exits 0 with a source approved, 2 when the system must be rebuilt, and 1 on bad input.
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def when(s):
    return dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))


def decide(req, reg=None):
    reg = reg or yaml.safe_load(open(os.path.join(HERE, 'recovery.yaml'), encoding='utf-8'))
    pattern = yaml.safe_load(open(os.path.join(HERE, 'eradication.yaml'), encoding='utf-8'))['incident_pattern']
    gate = reg['gate']
    problems = []
    if not re.fullmatch(pattern, str(req.get('incident', ''))):
        problems.append(f"{req.get('incident')!r} is not an incident record key")
    try:
        cutoff = when(req['earliest_activity']) - dt.timedelta(hours=gate['margin_hours'])
    except (KeyError, ValueError):
        problems.append('the earliest confirmed adversary activity must be a timestamp')
    if problems:
        return {'refused': problems}
    approved, rejected = [], []
    for c in req.get('candidates') or []:
        why = []
        if c.get('kind') not in gate['sources']:
            why.append(f"{c.get('kind')!r} is not a source kind the gate knows how to scan")
        try:
            if when(c.get('created')) >= cutoff:
                why.append('created after the earliest confirmed activity, less the margin')
        except ValueError:
            why.append('carries no creation time')
        if c.get('scan') != 'clean':
            why.append(f"its indicator scan is {c.get('scan', 'not-run')}, not clean")
        (rejected.append({'id': c.get('id'), 'why': why}) if why else approved.append(c))
    out = {'incident': req['incident'], 'system': req.get('system'), 'cutoff': cutoff.isoformat(), 'rejected': rejected,
           'decided_by': gate['decided_by'], 'recorded_on': gate['recorded_on']}
    if approved:
        best = max(approved, key=lambda c: when(c['created']))
        out.update(decision='restore', source=best['id'], scan=gate['sources'][best['kind']]['scan'])
    else:
        out.update(decision='rebuild', source=None, instead=gate['no_clean_source'])
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    res = decide(json.load(open(sys.argv[1], encoding='utf-8')))
    print(json.dumps(res, indent=2))
    sys.exit(1 if 'refused' in res else (0 if res['decision'] == 'restore' else 2))
