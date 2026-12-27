"""Propose the controls each new evidence record supports, and flag controls with no
current evidence, for an ISSO to confirm. CO-1.3.5, under Continuous Monitoring Plan
Section 4 and the AI/ML Governance Charter's Section 7.

The evidence-mapping task of the compliance review assistant (tools/ai/review_assist.py)
reads each evidence record filed since the last run, with the controls its outcome claims
in the SADD as its candidate list. It also reads the completeness report for the next
assessment cycle, whose missing and stale controls are its gap list. It proposes:
  supports CONTROL      for a record, naming a candidate control the record shows
  no current evidence   for a control on the gap list
A proposal is verified only when its quote is in the record it cites and, beyond that,
when a supports proposal names one of that record's candidates and a gap proposal names a
control the report lists. The assistant cannot add a control the outcome does not claim,
so the SCTM's evidence map never gains a control by way of the model.

Every proposal waits in mapping.yaml until an ISSO, acting as the assessor between the
SCA's assessments, accepts or rejects it. An accepted supports proposal changes the
record's Controls supported row, so --check confirms the row carries the control. An
accepted gap becomes a task for the activity that should have filed evidence, as CO-1.3.3
directs.

Run from the repository root:
  python tools/evidence/mapping.py --plan [--since DATE] [--cycle ID] OUT.json   (the requests, for review or --send)
  python tools/evidence/mapping.py --send REQUESTS.json                          (on the triage host)
  python tools/evidence/mapping.py --check [mapping.yaml]
"""
import datetime as dt, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist as RA  # noqa: E402

TASK = 'evidence-mapping'
REGISTER = os.path.join(HERE, 'mapping.yaml')
CONTROL = re.compile(r'\b[A-Z]{2}-\d+(?:\(\d+\))?')


def claims():
    """Each outcome's claimed controls, from the SADD's control coverage table."""
    out = {}
    for line in open(os.path.join(ROOT, 'docs', '03-sadd', 'control-coverage.md'), encoding='utf-8'):
        m = re.match(r'\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| (?:Full|Partial) \| ([^|]+) \|', line)
        if m:
            for o in m[2].split(','):
                out.setdefault(o.strip(), set()).add(m[1])
    return out


def field(text, name):
    m = re.search(rf'^\| {name} \| (.+?) \|\s*$', text, re.M)
    return m.group(1) if m else ''


def body(text):
    """What a record says it did and how it was verified, without its tables."""
    keep, on = [], False
    for line in text.splitlines():
        if line.startswith('## '):
            on = line[3:].strip() in ('What Was Done', 'How It Was Verified')
            continue
        if on and not line.startswith('|'):
            keep.append(line)
    return '\n'.join(keep).strip()


def records(since=None, root=ROOT):
    """Evidence records dated after since, each with its text and candidate controls."""
    cl, out = claims(), []
    for path in sorted(glob.glob(os.path.join(root, 'evidence', '*', '*', '*', '*', 'README.md'))):
        text = open(path, encoding='utf-8').read()
        date = re.match(r'(\d{4}-\d{2}-\d{2})', field(text, 'As of'))
        if since and date and date.group(1) <= since:
            continue
        act = os.path.basename(os.path.dirname(path))
        outcome = '.'.join(act.split('.')[:2])
        cands = sorted(cl.get(outcome, set()))
        rid = os.path.relpath(path, root).replace(os.sep, '/')
        out.append({'id': rid, 'candidates': cands,
                    'text': f"Candidate controls: {', '.join(cands) or 'none, since the outcome claims no control'}\n{body(text)}"})
    return out


def gap_record(cycle):
    """The completeness report's missing and stale controls for a cycle, as one record."""
    sys.path.insert(0, HERE)
    import completeness as C
    import freshness as F
    from collect import conmon
    today, cal, _ = C.sources()
    c = cal[cycle] if cycle else C.next_cycle(cal, today)
    rep = C.report(c, F.manifest(), conmon(), F.ato_date(), today)
    gaps = sorted(set(rep['missing']) | set(rep['stale']))
    return {'id': f"completeness/{rep['cycle']}", 'gaps': gaps,
            'text': f"Gap list for {rep['cycle']}, opening {rep['opens']}: missing {', '.join(rep['missing']) or 'none'}. Stale {', '.join(rep['stale']) or 'none'}."}


def extra(recs):
    """The task's own test: a supports proposal names one of its record's candidates, and a
    gap proposal names a control the report lists."""
    cands = {r['id']: set(r.get('candidates') or []) for r in recs}
    gaps = {g for r in recs for g in r.get('gaps') or []}

    def test(p):
        m = re.fullmatch(r'supports (' + CONTROL.pattern + r')', p['claim'])
        if m:
            if m[1] not in cands.get(p['subject'], set()):
                return f"{m[1]} is not a control {p['subject']} may support, since its outcome does not claim it"
            return None
        if p['claim'] == 'no current evidence':
            return None if p['subject'] in gaps else f"{p['subject']} is not on the completeness report's gap list"
        return f"the claim {p['claim']!r} is neither a supports nor a gap proposal"
    return test


def applied(root=ROOT):
    """An accepted supports proposal must have reached its record's Controls supported row."""
    def test(item):
        m = re.fullmatch(r'supports (' + CONTROL.pattern + r')', item.get('claim', ''))
        if not m:
            return None
        path = os.path.join(root, item['subject'])
        if not os.path.exists(path):
            return f"names {item['subject']}, which is not an evidence record"
        row = field(open(path, encoding='utf-8').read(), 'Controls supported')
        if m[1] not in CONTROL.findall(row):
            return f"was accepted, but {item['subject']} does not list {m[1]} in its Controls supported row"
        return None
    return test


def check(path=REGISTER, root=ROOT, **kw):
    return RA.check_runs(path, TASK, deciders=RA.holders('ISSO'), applied=applied(root), **kw)


if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), REGISTER)
        errs = check(path)
        if errs:
            sys.exit('Evidence mapping check failed:\n  ' + '\n  '.join(errs))
        runs = RA.yaml.safe_load(open(path, encoding='utf-8')).get('runs') or []
        print(f'Evidence mapping: {len(runs)} assistant runs, every decision by an ISSO, no unverified proposal accepted, '
              'and every accepted control on its record')
    elif '--plan' in argv:
        since = argv[argv.index('--since') + 1] if '--since' in argv else None
        cycle = argv[argv.index('--cycle') + 1] if '--cycle' in argv else None
        recs = records(since) + [gap_record(cycle)]
        bodies = RA.request(TASK, recs, note='Candidate controls open each evidence record, and the gap list is its own record.')
        json.dump({'task': TASK, 'records': recs, 'requests': bodies}, open(argv[-1], 'w', encoding='utf-8'), indent=1)
        print(f'{len(recs) - 1} evidence records and one gap list in {len(bodies)} requests, written to {argv[-1]}')
    elif '--send' in argv:
        plan = json.load(open(argv[-1], encoding='utf-8'))
        test, out = extra(plan['records']), []
        for b in plan['requests']:
            text = RA.send(b)
            if text is None:
                print('the output guard withheld one batch, so its records go to the manual procedure', file=sys.stderr)
                continue
            out += RA.verify(text, plan['records'], test)
        today = RA.clock().isoformat()
        model = RA.scope()['runs_on']['foundation']
        print(RA.yaml.safe_dump({'runs': [RA.run_record(TASK, out, 'EVM', today, model, 1)]}, sort_keys=False, allow_unicode=True))
    else:
        sys.exit(__doc__)
