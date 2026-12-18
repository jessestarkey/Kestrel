"""STIG Risk Tracking: the finding register, its POA&M linkage, and the monthly trend.
AP-5.2.1 and AP-5.2.2, under ASP Section 5.

  register  Rebuild the register from each fielded release's asd-stig-results.json. A
            finding is any rule open or held under a deviation. A finding keeps the date
            it was first seen from the previous register, and one that disappears is
            recorded as a closure, fixed or moved under a deviation.
  check     Every open finding names a POA&M item whose source is STIG and whose
            reference reads "<STIG ID> on <project>", and that item is not Completed.
            Every held finding names its deviation's board decision, as the mapping does.
  trend     Compare two registers: counts by category, new and closed findings, the age
            of what stays open, and the escalations tracking.yaml sets. A finding whose
            POA&M item has an open milestone past due, or a category above its tolerance,
            is escalated to the PMO ISSE and the ISSM.

  python stig_tracking.py sources APPLICATIONS.yaml   # "<project path> <release tag>" per fielded release
  python stig_tracking.py register RESULTS... --previous register.yaml --out register.yaml --as-of DATE
  python stig_tracking.py check [register.yaml]
  python stig_tracking.py trend PREVIOUS CURRENT --as-of DATE --report out.md
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CATS = ('I', 'II', 'III')


def load(p):
    return yaml.safe_load(open(p, encoding='utf-8'))


def poam_items(root=ROOT):
    return load(os.path.join(root, 'tools', 'poam', 'poam.yaml')).get('items') or []


def owner(stig_id, project, items):
    want = f'{stig_id} on {project}'
    for it in items:
        if it['source'].get('kind') == load(os.path.join(HERE, 'tracking.yaml'))['poam_source'] and want in str(it['source'].get('ref')):
            return it
    return None


def build(results, previous, items, today):
    prev = {f['id']: f for f in previous.get('findings') or []}
    findings = []
    for res in results:
        for r in res['results']:
            if r['status'] not in ('open', 'exempt'):
                continue
            fid = f"{r['stig_id']} on {res['project']}"
            it = owner(r['stig_id'], res['project'], items)
            findings.append({'id': fid, 'project': res['project'], 'stig_id': r['stig_id'], 'category': r['category'],
                             'status': 'open' if r['status'] == 'open' else 'deviation',
                             'release': prev.get(fid, {}).get('release', res['release']),
                             'first_seen': prev.get(fid, {}).get('first_seen', str(today)),
                             'deviation': r['detail'].split(',')[0].replace('deviation ', '') if r['status'] == 'exempt' else None,
                             'poam': it['id'] if it else None})
    now = {f['id']: f for f in findings}
    closures = list(previous.get('closures') or [])
    for fid, f in prev.items():
        if fid not in now:
            closures.append({'id': fid, 'closed': str(today), 'how': 'fixed'})
        elif f['status'] == 'open' and now[fid]['status'] == 'deviation':
            closures.append({'id': fid, 'closed': str(today), 'how': 'deviation', 'decision': now[fid]['deviation']})
    return {'findings': sorted(findings, key=lambda f: f['id']), 'closures': closures}


def check(reg, items, mapping):
    errors, by_id = [], {i['id']: i for i in items}
    for f in reg.get('findings') or []:
        if f['status'] == 'open':
            it = by_id.get(f.get('poam'))
            if not it:
                errors.append(f"{f['id']}: an open finding must name the POA&M item that owns it")
            elif it.get('status') == 'Completed':
                errors.append(f"{f['id']}: {it['id']} is Completed while the finding is still open")
            elif owner(f['stig_id'], f['project'], [it]) is None:
                errors.append(f"{f['id']}: {it['id']} does not name this finding as its STIG source")
        elif f['status'] == 'deviation':
            rule = mapping['rules'].get(f['stig_id']) or {}
            if not f.get('deviation') or rule.get('decision') != f['deviation']:
                errors.append(f"{f['id']}: a held finding must name the deviation decision the mapping records")
        else:
            errors.append(f"{f['id']}: status must be open or deviation")
    for c in reg.get('closures') or []:
        if c.get('how') not in ('fixed', 'deviation'):
            errors.append(f"{c['id']}: a closure is fixed or moved under a deviation")
    return errors


def trend(prev, cur, items, today, cfg):
    p = {f['id']: f for f in prev.get('findings') or []}
    c = {f['id']: f for f in cur.get('findings') or []}
    by_id = {i['id']: i for i in items}
    counts = {k: sum(1 for f in c.values() if f['category'] == k and f['status'] == 'open') for k in CATS}
    before = {k: sum(1 for f in p.values() if f['category'] == k and f['status'] == 'open') for k in CATS}
    esc = []
    for k in CATS:
        if counts[k] > cfg['tolerance'][k]:
            esc.append(f'CAT {k}: {counts[k]} open, above the tolerance of {cfg["tolerance"][k]}')
    for f in c.values():
        it = by_id.get(f.get('poam'))
        late = [m for m in (it or {}).get('milestones') or [] if not m.get('done') and dt.date.fromisoformat(str(m['due'])) < today]
        if f['status'] == 'open' and late:
            esc.append(f"{f['id']}: {it['id']} missed its milestone due {late[0]['due']}")
    ages = sorted((today - dt.date.fromisoformat(str(f['first_seen']))).days for f in c.values() if f['status'] == 'open')
    lines = [f'# STIG risk trend, {today}', '', '| Category | Open last period | Open now | Change |', '|---|---|---|---|']
    lines += [f'| CAT {k} | {before[k]} | {counts[k]} | {counts[k] - before[k]:+d} |' for k in CATS]
    lines += ['', f"New this period: {len(set(c) - set(p))}. Closed this period: {len(set(p) - set(c))}. "
              f"Held under a deviation: {sum(1 for f in c.values() if f['status'] == 'deviation')}.",
              f"Open finding age in days: oldest {ages[-1] if ages else 0}, median {ages[len(ages) // 2] if ages else 0}.", '',
              f"## Escalated to {' and '.join(cfg['escalate_to'])}", '']
    lines += [f'- {e}' for e in esc] or ['None.']
    return '\n'.join(lines) + '\n', esc


def sources(apps):
    """The project path and release tag of every fielded first-party release."""
    out = []
    for rec in apps.values():
        if rec.get('origin') == 'first-party' and rec.get('lifecycle') == 'fielded':
            path = str(rec['repository']).split('://', 1)[-1].split('/', 1)[1]
            out.append(f"{path} {rec['version']}")
    return out


def main(argv):
    cfg = load(os.path.join(HERE, 'tracking.yaml'))
    if argv[:1] == ['sources']:
        print('\n'.join(sources(load(argv[1])['applications'])))
        return
    if argv[:1] == ['check']:
        path = argv[1] if len(argv) > 1 else os.path.join(HERE, 'register.yaml')
        errors = check(load(path), poam_items(), load(os.path.join(HERE, 'mapping.yaml')))
        if errors:
            sys.exit('\n'.join(errors))
        reg = load(path)
        print(f"{len(reg.get('findings') or [])} STIG findings in the register, each open one bound to its POA&M item")
        return
    pos = [a for a in argv[1:] if not a.startswith('--')]
    opts = {k: v for k, v in zip(argv, argv[1:]) if k.startswith('--')}
    pos = [a for a in pos if a not in opts.values()]
    today = dt.date.fromisoformat(opts['--as-of'])
    if argv[:1] == ['register']:
        # An unmatched glob, when nothing is fielded, names no file.
        results = [json.load(open(p, encoding='utf-8')) for p in pos if os.path.exists(p)]
        reg = build(results, load(opts['--previous']), poam_items(), today)
        open(opts['--out'], 'w', encoding='utf-8').write(yaml.safe_dump(reg, sort_keys=False))
        print(f"{len(reg['findings'])} findings, {sum(1 for f in reg['findings'] if f['status'] == 'open' and not f['poam'])} without a POA&M item")
    elif argv[:1] == ['trend']:
        text, esc = trend(load(pos[0]), load(pos[1]), poam_items(), today, cfg)
        open(opts['--report'], 'w', encoding='utf-8').write(text)
        print(text)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
