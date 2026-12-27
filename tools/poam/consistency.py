"""Review open POA&M items for disagreements with their sources, with the compliance review
assistant, for each item's owner to correct. RK-1.8.4, under the Plan of Action and
Milestones page, Section 2, and the AI/ML Governance Charter's Section 7.

Before each monthly milestone review, the ISSM runs the poam-consistency task of the
compliance review assistant (tools/ai/review_assist.py). For each open item it reads:
  the item itself, as eMASS holds it (poam.yaml)
  every other item, open or closed, that shares one of its controls
  each file the item names, such as its closure evidence or a finding's checklist
  the last monthly milestone review record
  each risk register entry that names the item
  each AI Cyber T&E finding the item names, from the jailbreak and injection registers
It flags each item whose milestones, dates, or severity disagree with one of those
records, quoting both. A flag is verified only when its quotes are in the records it
cites and its subject is an open item in the request.

Every flag waits in consistency.yaml until the ISSM decides it with the item's owner. An
accepted flag changes the item, and the change cites the flag: a moved date is a
rebaseline, and any other correction is an entry under the item's corrections, each with
flag: set to the flag's ID. --check confirms each accepted flag has its cited change, and
that every change citing a flag cites an accepted one. The
milestone review itself, under RK-1.8.2, still runs whatever the assistant finds.

Run from the repository root:
  python tools/poam/consistency.py --plan OUT.json        (the requests, for review or --send)
  python tools/poam/consistency.py --send REQUESTS.json   (on the triage host)
  python tools/poam/consistency.py --check [consistency.yaml]
"""
import glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist as RA  # noqa: E402

TASK = 'poam-consistency'
REGISTER = os.path.join(HERE, 'consistency.yaml')
POAM = os.path.join(HERE, 'poam.yaml')
PATH = re.compile(r'\b((?:evidence|tools|infra|threat-models)/[\w./-]+\.(?:md|yaml|json|cklb))')


def dump(item):
    return yaml.safe_dump(item, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=False)


def records(poam=POAM, root=ROOT):
    """Each open item and the records it is read against, once each."""
    items = yaml.safe_load(open(poam, encoding='utf-8'))['items']
    open_items = [i for i in items if i['status'] != 'Completed']
    out, seen = [], set()

    def add(rid, text, **kw):
        if rid not in seen:
            seen.add(rid)
            out.append({'id': rid, 'text': text, **kw})

    reviews = sorted(glob.glob(os.path.join(root, 'evidence', 'RK', 'RK-1', 'RK-1.8', 'RK-1.8.2', '[0-9]*.md')))
    risks = yaml.safe_load(open(os.path.join(root, 'tools', 'risk', 'register.yaml'), encoding='utf-8')).get('risks') or []
    # SAR-2030-003. The T&E registers, so a finding's due date and state are read beside
    # the item that carries it.
    te = {}
    for f in ('jailbreak.yaml', 'injection.yaml'):
        for run in (yaml.safe_load(open(os.path.join(root, 'tools', 'ai', f), encoding='utf-8')) or {}).values():
            for x in (run.get('findings') or []) if isinstance(run, dict) else []:
                if isinstance(x, dict) and x.get('id'):
                    te[x['id']] = x
    for it in open_items:
        add(f"poam/{it['id']}", 'Open item\n' + dump(it), open_item=True)
    for it in open_items:
        for other in items:
            if other['id'] != it['id'] and set(other['controls']) & set(it['controls']):
                add(f"poam/{other['id']}", f"Related item, sharing {', '.join(sorted(set(other['controls']) & set(it['controls'])))}\n" + dump(other))
        for p in sorted(set(PATH.findall(dump(it)))):
            full = os.path.join(root, p)
            if os.path.exists(full):
                add(p, open(full, encoding='utf-8').read())
        for r in risks:
            if it['id'] in dump(r):
                add(f"risk/{r['id']}", 'Risk register entry\n' + dump(r))
        for fid, x in te.items():
            if re.search(rf'\b{re.escape(fid)}\b', dump(it)):
                add(f'te/{fid}', 'AI Cyber T&E finding\n' + dump(x))
    if open_items and reviews:
        add(os.path.relpath(reviews[-1], root).replace(os.sep, '/'), open(reviews[-1], encoding='utf-8').read())
    return out


def extra(recs):
    """The task's own test: a flag's subject is an open item in the request."""
    subjects = {r['id'][5:] for r in recs if r.get('open_item')}

    def test(p):
        return None if p['subject'] in subjects else f"{p['subject']} is not an open item in the request"
    return test


def applied(poam=POAM):
    """An accepted flag must have reached its item as a rebaseline or a correction citing it."""
    items = {i['id']: i for i in yaml.safe_load(open(poam, encoding='utf-8'))['items']}

    def test(flag):
        it = items.get(flag.get('subject'))
        if not it:
            return f"names {flag.get('subject')}, which is not a POA&M item"
        cited = [c for c in (it.get('rebaselines') or []) + (it.get('corrections') or []) if c.get('flag') == flag['id']]
        if not cited:
            return f"was accepted, but {it['id']} carries no rebaseline or correction citing it"
        return None
    return test


def check(path=REGISTER, poam=POAM, **kw):
    errors = RA.check_runs(path, TASK, applied=applied(poam), **kw)
    # (6) A change that cites a flag cites one the ISSM accepted, so no item changes on
    # the assistant's word alone.
    accepted = {i['id'] for r in (yaml.safe_load(open(path, encoding='utf-8')) or {}).get('runs') or []
                for i in r.get('items') or [] if i.get('disposition') == 'accepted'}
    for it in yaml.safe_load(open(poam, encoding='utf-8'))['items']:
        for c in (it.get('rebaselines') or []) + (it.get('corrections') or []):
            if c.get('flag') and c['flag'] not in accepted:
                errors.append(f"(6) {it['id']}: a change cites flag {c['flag']}, which is not an accepted flag")
    return errors


if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), REGISTER)
        errs = check(path)
        if errs:
            sys.exit('POA&M consistency check failed:\n  ' + '\n  '.join(errs))
        runs = yaml.safe_load(open(path, encoding='utf-8')).get('runs') or []
        print(f'POA&M consistency: {len(runs)} assistant runs, every flag decided within its window, '
              'no unverified flag accepted, and every accepted flag cited by its item')
    elif '--plan' in argv:
        recs = records()
        bodies = RA.request(TASK, recs, note='Each open item opens with the words Open item. The other records are what it is read against.')
        json.dump({'task': TASK, 'records': recs, 'requests': bodies}, open(argv[-1], 'w', encoding='utf-8'), indent=1)
        print(f"{sum(1 for r in recs if r.get('open_item'))} open items and {len(recs)} records in {len(bodies)} requests, written to {argv[-1]}")
    elif '--send' in argv:
        plan = json.load(open(argv[-1], encoding='utf-8'))
        test, out = extra(plan['records']), []
        for b in plan['requests']:
            text = RA.send(b)
            if text is None:
                print('the output guard withheld one batch, so the ISSM reads its items by hand', file=sys.stderr)
                continue
            out += RA.verify(text, plan['records'], test)
        print(yaml.safe_dump({'runs': [RA.run_record(TASK, out, 'PCR', RA.clock().isoformat(), RA.scope()['runs_on']['foundation'], 1)]},
                             sort_keys=False, allow_unicode=True))
    else:
        sys.exit(__doc__)
