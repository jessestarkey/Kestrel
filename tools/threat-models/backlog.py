"""Turn every accepted threat model finding into a backlog item. AP-1.4.7, under ASP Section 2.

A finding the design gate accepts as real, rather than mitigated in the design or ruled a
false positive, must leave the model as work someone owns. This script reads each
modeled register entry's gate snapshot and risk tracking, and writes threat-models/backlog.json,
one item per ticket:

  - a remediation item, from tracking entries in progress or in discussion, with its
    owning team, its highest severity, its due date, and every finding it carries
  - an acceptance item, from findings accepted under Risk Acceptance Process (RK-1.4),
    owned by the PMO ISSE and due on the acceptance's expiration, when the finding must
    be fixed or accepted again
  - a coverage item, from an AI threat model's coverage gap in threat-models/ai-profiles.yaml,
    a taxonomy class the model should address and does not yet (AI-1.7.3)

An item that carries an AI finding or gap also names its routes from the AI threat
taxonomy (threat-models/ai-taxonomy.yaml): data engineering, the serving interface owner,
or the selection decision, and Robustness Requirements Definition (AI-1.6) where the class
changes what the model must withstand. ML findings route in more directions than
application ones, so the route goes with the item (AI-1.7.3).

The rules it holds the ledger to:
  (1) Every Critical, High, Elevated, Medium, or Low finding is mitigated, inherited, a
      false positive, or carried by a ticket. None is left only in the model.
  (2) A remediation entry names an owner from a KESTREL team and a due date. An item
      whose findings are all Medium or Low is due within 180 days of its conversion, the
      earliest tracking date among them.
  (3) An acceptance names its ACC ticket and its expiration.
  (4) One ticket carries one owner, so a backlog item never has two.
  (5) backlog.json is current, so the Jira import and the ledger agree.

Items past due are listed, not refused, since the gate decided them and the owner's
deadline is a separate measure. The PMO ISSE reviews them under ASP Section 2.

Usage: python tools/threat-models/backlog.py [--check] [--root DIR]
"""
import datetime, fnmatch, json, os, re, sys

import yaml

ARGS = sys.argv[1:]
ROOT = ARGS[ARGS.index('--root') + 1] if '--root' in ARGS else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TM = os.path.join(ROOT, 'threat-models')
OUT = os.path.join(TM, 'backlog.json')
TEAMS = ('Platform Team', 'Data Team', 'ML Team', 'Mission Team 1', 'Mission Team 2', 'Fleet Operations', 'Security Team', 'Program Office')
RANK = {'critical': 5, 'high': 4, 'elevated': 3, 'medium': 2, 'low': 1}
RESOLVED = ('mitigated', 'false-positive')
MEDIUM_DAYS = 180


def day(v):
    # DATE-PENDING is a lane's placeholder for a review the coordinator dates. Until it is
    # filled it reads as the clock's date.
    if str(v).strip() == 'DATE-PENDING':
        return datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def ai_routes():
    """Each AI rule's routes, from the taxonomy, or nothing when the taxonomy is absent."""
    path = os.path.join(TM, 'ai-taxonomy.yaml')
    if not os.path.exists(path):
        return {}, {}
    tax = yaml.safe_load(open(path, encoding='utf-8'))['classes']
    by_class = {k: [c['route']] + (['robustness requirements (AI-1.6)'] if c.get('robustness') else []) for k, c in tax.items()}
    return {r: by_class[k] for k, c in tax.items() for r in c['rules']}, by_class


def build():
    errors, items = [], {}
    reg = yaml.safe_load(open(os.path.join(TM, 'register.yaml'), encoding='utf-8'))
    routes, class_routes = ai_routes()
    for e in reg.get('models') or []:
        if e.get('status') != 'modeled':
            continue
        snap = json.load(open(os.path.join(TM, e['gate']['snapshot']), encoding='utf-8'))
        tracking = (yaml.safe_load(open(os.path.join(TM, e['model'], '08-risk-tracking.yml'), encoding='utf-8')) or {}).get('risk_tracking') or {}

        def entry(rid):
            if rid in tracking:
                return tracking[rid]
            return next((v for k, v in tracking.items() if '*' in k and fnmatch.fnmatchcase(rid, k)), None)

        for x in snap['risks']:
            sev = x.get('severity')
            if sev not in RANK:
                continue
            t = entry(x['id']) or {}
            status = t.get('status')
            if status in RESOLVED:
                continue
            text = ' '.join(str(t.get('justification') or '').split())
            where = f"{e['id']} {x['id']}"
            ticket = t.get('ticket')
            if not ticket:
                errors.append(f'{where}: a {sev} finding with no ticket, left only in the model')
                continue
            if status == 'accepted':
                exp = re.search(r'Expiration: ([0-9]{4}-[0-9]{2}-[0-9]{2})', text)
                if not re.fullmatch(r'ACC-[0-9]{4}-[0-9]{3}', ticket) or not exp:
                    errors.append(f'{where}: an acceptance needs its ACC ticket and its expiration')
                    continue
                kind, owner, due = 'acceptance', 'Program Office (PMO ISSE)', exp.group(1)
            elif status in ('in-progress', 'in-discussion'):
                own = re.search(r'Owner: ([^.]+)\.', text)
                due = re.search(r'Due: ([0-9]{4}-[0-9]{2}-[0-9]{2})', text)
                if not own or not own.group(1).startswith(TEAMS) or not due:
                    errors.append(f'{where}: a remediation needs an owner from a KESTREL team and a due date')
                    continue
                kind, owner, due = 'remediation', own.group(1), due.group(1)
            else:
                errors.append(f'{where}: tracked as {status}, which is neither resolved nor a backlog item')
                continue
            it = items.setdefault(ticket, {'ticket': ticket, 'model': e['id'], 'application': e['application'], 'kind': kind,
                                           'owner': owner, 'severity': sev, 'due': due, 'converted': str(t.get('date')),
                                           'categories': [], 'findings': []})
            if it['owner'] != owner or it['kind'] != kind:
                errors.append(f'{ticket}: carries findings for {it["owner"]} and {owner}, so it has no single owner')
            if RANK[sev] > RANK[it['severity']]:
                it['severity'] = sev
            it['due'] = min(it['due'], due)
            it['converted'] = min(it['converted'], str(t.get('date')))
            if x['category'] not in it['categories']:
                it['categories'].append(x['category'])
            it['findings'].append(x['id'])
    # AI-1.7.3. Each AI threat model's coverage gaps.
    gates = {e['id']: e for e in reg.get('models') or []}
    prof_path = os.path.join(TM, 'ai-profiles.yaml')
    profiles = (yaml.safe_load(open(prof_path, encoding='utf-8')) or {}).get('profiles') or [] if os.path.exists(prof_path) else []
    for p in profiles:
        e = gates.get(p.get('register')) or {}
        for cls, g in (p.get('gaps') or {}).items():
            where = f"{p.get('register')} coverage of {cls}"
            if not g.get('ticket') or not str(g.get('owner', '')).startswith(TEAMS) or not g.get('due') or g.get('severity') not in RANK:
                errors.append(f'{where}: a coverage gap needs a ticket, an owner from a KESTREL team, a severity, and a due date')
                continue
            it = items.setdefault(g['ticket'], {'ticket': g['ticket'], 'model': p['register'], 'application': e.get('application', ''),
                                                'kind': 'coverage', 'owner': g['owner'], 'severity': g['severity'], 'due': str(g['due']),
                                                'converted': str((e.get('gate') or {}).get('date', '')), 'categories': [], 'findings': []})
            if it['owner'] != g['owner'] or it['kind'] != 'coverage':
                errors.append(f"{g['ticket']}: carries findings for {it['owner']} and {g['owner']}, so it has no single owner")
            it['due'] = min(it['due'], str(g['due']))
            it['categories'].append(f'coverage:{cls}')
            it['findings'].append(f"coverage:{cls}@{p['register']}")
            it.setdefault('_routes', set()).update(class_routes.get(cls, []))
    out = []
    for t in sorted(items, key=lambda k: (items[k]['model'], k)):
        it = items[t]
        it['categories'].sort()
        it['findings'].sort()
        r = set(it.pop('_routes', set()))
        for c in it['categories']:
            r.update(routes.get(c, []))
        if r:
            it['routes'] = sorted(r)
        it['summary'] = f"{it['application']} threat model: {', '.join(it['categories'])}"
        if it['kind'] == 'remediation' and RANK[it['severity']] <= 2 and (day(it['due']) - day(it['converted'])).days > MEDIUM_DAYS:
            errors.append(f"{t}: a {it['severity']} item is due {it['due']}, more than {MEDIUM_DAYS} days after its conversion")
        out.append(it)
    return out, errors


if __name__ == '__main__':
    items, errors = build()
    text = json.dumps({'items': items}, indent=1) + '\n'
    if '--check' in ARGS:
        if not os.path.exists(OUT) or open(OUT, encoding='utf-8').read() != text:
            errors.append('threat-models/backlog.json is out of date; run python tools/threat-models/backlog.py')
    else:
        open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
    if errors:
        sys.exit('\n'.join(errors))
    clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    late = [i['ticket'] for i in items if day(i['due']) < clock]
    n = sum(len(i['findings']) for i in items)
    print(f'{n} accepted findings in {len(items)} backlog items, each with one owner, a severity, and a due date. '
          f'{len(late)} past due on {clock}: {", ".join(late) or "none"}')
