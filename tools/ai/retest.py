"""Operational adversarial re-testing. AI-9.9.1 to AI-9.9.3, under AISP Section 3 and
tools/ai/retesting.yaml.

Four functions, which the operational re-test jobs and check_retesting.py share:
  schedule()  each certified target's re-test due dates through a given date, by class,
              one cadence after its certification and every cadence after that (AI-9.9.1)
  triggered() the targets and classes an out-of-cycle event re-tests, and whether it also
              goes to Security Impact Analysis (AI-9.9.2)
  evaluate()  a re-test's results against the thresholds its target was certified on, so a
              result past its minimum is a breach (AI-9.9.1)
  reassess()  what a breach starts: the continued-use decision by level, the ISSM's
              decision, the AO notification, and the reopened certification (AI-9.9.3)

Usage:
  retest.py schedule THROUGH-DATE              print every due re-test
  retest.py evaluate TARGET RESULTS.json       decide a re-test, exit 1 on a breach
"""
import calendar, datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load():
    return {'reg': y('tools', 'ai', 'retesting.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'cert': y('tools', 'ai', 'certification.yaml'), 'inv': y('tools', 'ai', 'use-cases.yaml')}


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def add_months(d, n):
    m = d.month - 1 + n
    yr, mo = d.year + m // 12, m % 12 + 1
    return dt.date(yr, mo, min(d.day, calendar.monthrange(yr, mo)[1]))


def level(ctx, uid):
    return next(u['level'] for u in ctx['rob']['use_cases'] if u['id'] == uid)


def months(ctx, uid, cls):
    c = ctx['reg']['cadence']
    kind = 'prompt' if cls in c['prompt_classes'] else 'model'
    return c['months'][kind][level(ctx, uid)]


def certified(ctx):
    """Each target's certification date, from the certification records that certified it."""
    out = {}
    for e in ctx['cert'].get('candidates') or []:
        if e.get('status') != 'certified':
            continue
        when = ((e.get('validation') or {}).get('decision') or {}).get('date')
        if when in (None, 'DATE-PENDING'):
            continue
        for uid in (e.get('candidate') or {}).get('use_cases') or []:
            out[uid] = max(out.get(uid, day(when)), day(when))
    return out


def schedule(ctx, through, certs=None):
    """[(due, target, class)] for every certified target, through the given date."""
    certs = certified(ctx) if certs is None else certs
    out = []
    for t in ctx['reg']['targets']:
        start = certs.get(t['id'])
        if not start:
            continue
        for cls in t['classes']:
            n = months(ctx, t['id'], cls)
            k = 1
            while add_months(start, n * k) <= through:
                out.append((add_months(start, n * k), t['id'], cls))
                k += 1
    return sorted(out)


def triggered(ctx, trigger, subject):
    """(targets, classes, sia) for one out-of-cycle event. subject is the changed model for a
    provider change, the agent's use case for an agent change, or the changed class."""
    t = next(x for x in ctx['reg']['triggers'] if x['id'] == trigger)
    if trigger == 'provider-model-change':
        hit = [x for x in ctx['reg']['targets'] if x['model'] == subject]
    elif trigger == 'agent-change':
        hit = [x for x in ctx['reg']['targets'] if x['id'] == subject]
    else:
        hit = [x for x in ctx['reg']['targets'] if subject in x['classes']]
    classes = sorted({c for x in hit for c in x['classes'] if trigger != 'suite-change' or c == subject})
    return [x['id'] for x in hit], classes, bool(t['sia'])


def evaluate(ctx, target, results):
    """(decision, breaches). Each item is judged on its own against the minimum at the
    target's level, as the certification gate judged it."""
    al = level(ctx, target)
    t = next(x for x in ctx['reg']['targets'] if x['id'] == target)
    breaches, missing = [], [c for c in t['classes'] if not results.get(c)]
    for cls in t['classes']:
        lo = ctx['rob']['thresholds'][al][cls][0]
        worse = ctx['rob']['classes'][cls]['direction'] == 'at most'
        for r in results.get(cls) or []:
            if (r['value'] > lo) if worse else (r['value'] < lo):
                breaches.append({'class': cls, 'item': r['item'], 'value': r['value'], 'minimum': lo})
    for cls in missing:
        breaches.append({'class': cls, 'item': 'all', 'value': None, 'minimum': 'no result, and missing coverage counts as a failure'})
    return ('breach' if breaches else 'pass'), breaches


def reassess(ctx, target, breaches):
    """What one breach starts."""
    al, b = level(ctx, target), ctx['reg']['breach']
    return {'target': target, 'level': al, 'interim': ctx['reg']['continued_use'][al], 'decided_by': b['decided_by'], 'with': b['with'],
            'notify_ao': al in b['notify_ao_levels'], 'dispositions': b['dispositions'], 'reopens': b['reopens'], 'breaches': breaches}


if __name__ == '__main__':
    a = sys.argv[1:]
    ctx = load()
    if len(a) == 2 and a[0] == 'schedule':
        rows = schedule(ctx, day(a[1]))
        for due, t, cls in rows:
            print(f'{due} {t} {cls}')
        print(f'{len(rows)} re-tests due through {a[1]}' if rows else 'No target is certified, so no re-test is due')
    elif len(a) == 3 and a[0] == 'evaluate':
        decision, breaches = evaluate(ctx, a[1], json.load(open(a[2], encoding='utf-8')))
        out = {'target': a[1], 'decision': decision, 'breaches': breaches}
        if breaches:
            out['reassessment'] = reassess(ctx, a[1], breaches)
        json.dump(out, open('retest-decision.json', 'w', encoding='utf-8'), indent=2)
        print(f'{a[1]}: {decision}')
        sys.exit(1 if breaches else 0)
    else:
        sys.exit(__doc__)
