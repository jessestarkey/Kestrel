"""Flag stale evidence and the controls it leaves uncovered. AP-5.11.2, under ASP Section 6
and tools/evidence/pipeline.yaml.

Two kinds of evidence count. Pipeline artifacts, which collect.py files with their type,
project, release or date, controls, and production time, stay current under their type's
run rule in pipeline.yaml. Evidence records, which check.py --manifest lists with their
activity, controls, and date, stay current for their activity's ConMon period plus the
grace period. A continuous, event-driven, or one-time record does not age.

The report puts every control the Application focus area claims in the SADD in one of
three states:
  current   at least one current artifact or record supports it
  stale     everything that supports it has passed its window
  missing   nothing supports it, which is the more serious state and is listed first
The nightly job runs it after the runtime audit's collection and sends stale and missing
controls to the Platform Team's queue. Run with --inventory to read a saved listing of the
repository's pipeline/ folder in place of the live one.

Usage: python tools/evidence/freshness.py [--inventory LISTING.json] [--as-of DATE]
"""
import datetime as dt, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from collect import REG, claims, conmon  # noqa: E402

DAY = dt.timedelta(days=1)


def _date(s):
    return dt.date.fromisoformat(s[:10])


def _key(a):
    """What a newer artifact supersedes: the same type for the same project, and for a
    daily matrix job, the same instance."""
    return (a['project'], a['type'], a['path'].split('/')[-2] if a['runs'] == 'daily' else '')


def artifact_state(artifacts, today):
    """Each artifact's state: current, superseded, or stale."""
    newest = {}
    for a in artifacts:
        if _key(a) not in newest or a['produced_at'] > newest[_key(a)]['produced_at']:
            newest[_key(a)] = a
    out = []
    for a in artifacts:
        age = (today - _date(a['produced_at'])).days
        if newest[_key(a)] is not a:
            state = 'superseded'
        elif age > REG['runs'][a['runs']]['at_most_days']:
            state = 'stale'
        else:
            state = 'current'
        out.append(a | {'state': state, 'age_days': age})
    return out


def record_state(records, cadence, ato, today):
    """Each activity's newest record or cycle record, with its due date and state."""
    newest = {}
    for r in records:
        if r['activity'] not in newest or r['date'] > newest[r['activity']]['date']:
            newest[r['activity']] = r
    out = []
    for a, r in sorted(newest.items()):
        days = REG['periodic_days'].get(cadence.get(a, ''))
        if days is None:
            out.append(r | {'state': 'current', 'due': None})
            continue
        start = max(_date(r['date']), _date(ato))
        due = start + dt.timedelta(days=days + REG['grace_days'])
        out.append(r | {'state': 'current' if today <= due else 'stale', 'due': due.isoformat()})
    return out


def report(artifacts, records, scope, cadence, ato, today):
    arts = artifact_state(artifacts, today)
    recs = record_state(records, cadence, ato, today)
    support = {c: set() for c in scope}
    for x in arts + recs:
        if x['state'] == 'superseded':
            continue
        controls = x['controls'] if isinstance(x['controls'], list) else [c.strip() for c in x['controls'].split(',')]
        for c in controls:
            if c in support:
                support[c].add(x['state'])
    controls = {'missing': sorted(c for c, s in support.items() if not s),
                'stale': sorted(c for c, s in support.items() if s and 'current' not in s),
                'current': sorted(c for c, s in support.items() if 'current' in s)}
    return {'as_of': today.isoformat(), 'controls': controls,
            'stale_artifacts': [a['path'] for a in arts if a['state'] == 'stale'],
            'stale_records': [r['activity'] for r in recs if r['state'] == 'stale'],
            'superseded': sum(a['state'] == 'superseded' for a in arts)}


def scope():
    """Every control an Application focus area outcome claims."""
    return sorted({c for o, cs in claims().items() if o.startswith('AP-') for c in cs})


def ato_date():
    text = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Continuous-Monitoring-Plan.md'), encoding='utf-8').read()
    return re.search(r'first cycle starts after the ATO decision on (\d{4}-\d{2}-\d{2})', text).group(1)


def manifest():
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), '--manifest'], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'The evidence check fails, so freshness cannot be judged:\n{r.stdout}')
    return json.loads(r.stdout)


def inventory(argv):
    if '--inventory' in argv:
        return json.load(open(argv[argv.index('--inventory') + 1], encoding='utf-8'))
    from collect import list_pipeline
    return list_pipeline()


if __name__ == '__main__':
    argv = sys.argv[1:]
    clock = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    today = _date(argv[argv.index('--as-of') + 1] if '--as-of' in argv else clock)
    rep = report(inventory(argv), manifest(), scope(), conmon(), ato_date(), today)
    print(json.dumps(rep, indent=1))
    c = rep['controls']
    print(f"{len(c['current'])} controls current, {len(c['stale'])} stale, {len(c['missing'])} with no evidence", file=sys.stderr)
