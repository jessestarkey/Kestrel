"""Find root causes that recur across closed incidents and exercises, with the compliance
review assistant, as candidate findings for the lessons-learned review. RS-3.7.3, under
IRP Section 7 and the AI/ML Governance Charter's Section 7.

Every six months the incident lead runs the incident-patterns task of the compliance
review assistant (tools/ai/review_assist.py). It reads:
  each incident record closed in the period, from the Jira Service Management export
  each exercise held, as its evidence record and its scenario packet
  each improvement item, open or closed, with the exercise or incident it came from
It names each cause that recurs in two or more of them, quoting each record behind it. A
candidate is verified only when every quote is in the record it cites and the records
cited come from at least two different incidents or exercises, since one event retold
twice is not a pattern.

Each candidate waits in patterns.yaml until the lessons-learned review decides it. An
accepted candidate becomes a finding, recorded as an improvement item whose pattern:
names it, so --check confirms that item exists. A candidate set aside gives its reason.

Run from the repository root:
  python infra/response/patterns.py --plan OUT.json [--incidents EXPORT.json]   (the requests)
  python infra/response/patterns.py --send REQUESTS.json                         (on the triage host)
  python infra/response/patterns.py --check [patterns.yaml]
"""
import glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist as RA  # noqa: E402

TASK = 'incident-patterns'
REGISTER = os.path.join(HERE, 'patterns.yaml')
IMPROVEMENTS = os.path.join(HERE, 'improvements.yaml')
INCIDENT = re.compile(r'INC-\d{4}-\d{4}')
EXERCISE = re.compile(r'\b(?:TTX|FX)-\d{4}-\d+\b')


def dump(x):
    return yaml.safe_dump(x, sort_keys=False, allow_unicode=True, width=1000)


def records(incidents=None, root=ROOT):
    """The closed incidents, the exercises held, and the improvement items, each with the
    incident or exercise it comes from."""
    out = []
    for inc in incidents or []:
        if inc.get('status') == 'Closed' and INCIDENT.fullmatch(inc.get('key', '')):
            out.append({'id': f"incident/{inc['key']}", 'origin': inc['key'], 'text': 'Closed incident record\n' + dump(inc)})
    ex = yaml.safe_load(open(os.path.join(root, 'infra', 'response', 'exercises.yaml'), encoding='utf-8'))
    packets = {p['id']: p for p in (ex.get('packets') or []) + (ex.get('functional_packets') or [])}
    held = [c for c in (ex.get('cycles') or []) + (ex.get('functional_cycles') or []) if c.get('held') not in (None, 'DATE-PENDING')]
    for c in held:
        text = 'Exercise\n' + dump(c) + 'Scenario packet\n' + dump(packets.get(c['packet'], {}))
        for path in sorted(glob.glob(os.path.join(root, 'evidence', 'RS', 'RS-1', 'RS-1.3', 'RS-1.3.*', '*.md'))):
            body = open(path, encoding='utf-8').read()
            if c['id'] in body:
                text += f"\nExercise record {os.path.relpath(path, root).replace(os.sep, '/')}\n{body}"
        out.append({'id': f"exercise/{c['id']}", 'origin': c['id'], 'text': text})
    imp = yaml.safe_load(open(os.path.join(root, 'infra', 'response', 'improvements.yaml'), encoding='utf-8'))
    for it in imp.get('items') or []:
        out.append({'id': f"improvement/{it['id']}", 'origin': str(it.get('source_ref')), 'text': 'Improvement item\n' + dump(it)})
    return out


def extra(recs):
    """The task's own test: a pattern rests on at least two incidents or exercises."""
    origin = {r['id']: r.get('origin') for r in recs}

    def test(p):
        n = len({origin.get(c['record']) for c in p['cites']})
        return None if n >= 2 else f'cites {n} incident or exercise, and a pattern needs two or more'
    return test


def applied(path=IMPROVEMENTS):
    """An accepted pattern must have become an improvement item that names it."""
    items = {i['id']: i for i in yaml.safe_load(open(path, encoding='utf-8')).get('items') or []}

    def test(flag):
        named = [i for i in items.values() if i.get('pattern') == flag['id']]
        return None if named else 'was accepted, but no improvement item names it as its pattern'
    return test


def check(path=REGISTER, improvements=IMPROVEMENTS, **kw):
    errors = RA.check_runs(path, TASK, applied=applied(improvements), **kw)
    # (6) An improvement item that names a pattern names one the review accepted.
    accepted = {i['id'] for r in (yaml.safe_load(open(path, encoding='utf-8')) or {}).get('runs') or []
                for i in r.get('items') or [] if i.get('disposition') == 'accepted'}
    for it in yaml.safe_load(open(improvements, encoding='utf-8')).get('items') or []:
        if it.get('pattern') and it['pattern'] not in accepted:
            errors.append(f"(6) {it['id']}: names pattern {it['pattern']}, which the review did not accept")
    return errors


if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), REGISTER)
        errs = check(path)
        if errs:
            sys.exit('Cross-incident pattern check failed:\n  ' + '\n  '.join(errs))
        runs = yaml.safe_load(open(path, encoding='utf-8')).get('runs') or []
        print(f'Cross-incident patterns: {len(runs)} assistant runs, every candidate decided by the review within its window, '
              'and every accepted pattern recorded as an improvement item')
    elif '--plan' in argv:
        inc = json.load(open(argv[argv.index('--incidents') + 1], encoding='utf-8')) if '--incidents' in argv else []
        recs = records(inc)
        bodies = RA.request(TASK, recs, note='Each record names the incident or exercise it comes from.')
        json.dump({'task': TASK, 'records': recs, 'requests': bodies}, open(argv[-1], 'w', encoding='utf-8'), indent=1)
        print(f'{len(recs)} records in {len(bodies)} requests, written to {argv[-1]}')
    elif '--send' in argv:
        plan = json.load(open(argv[-1], encoding='utf-8'))
        if len(plan['requests']) > 1:
            print('the records span more than one request, so a pattern across requests is left to the review', file=sys.stderr)
        test, out = extra(plan['records']), []
        for b in plan['requests']:
            text = RA.send(b)
            if text is None:
                sys.exit('the output guard withheld the answer, so the review reads the records side by side')
            out += RA.verify(text, plan['records'], test)
        print(yaml.safe_dump({'runs': [RA.run_record(TASK, out, 'PAT', RA.clock().isoformat(), RA.scope()['runs_on']['foundation'], 1)]},
                             sort_keys=False, allow_unicode=True))
    else:
        sys.exit(__doc__)
