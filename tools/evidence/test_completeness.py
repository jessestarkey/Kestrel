"""Prove completeness.py separates missing from stale evidence and rejects a lapsed review. CO-1.3.3.

The committed quality record passes. The other cases build a cycle, its records, and a
review in memory, dated from the clock, so they hold however the calendar and the
evidence grow.
Run from the repository root: python tools/evidence/test_completeness.py
"""
import copy, datetime as dt, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import completeness as C  # noqa: E402

clock, cal, issos = C.sources()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


q = yaml.safe_load(open(os.path.join(HERE, 'quality.yaml'), encoding='utf-8'))
expect('the committed reviews pass', C.check(q, cal, C.F.manifest() if q.get('reviews') else [], issos, clock) == [])

# A cycle 60 days out, covering two controls, and its records.
day = dt.timedelta(days=1)
cyc = {'id': 'test-cycle', 'opens': clock + 60 * day, 'controls': ['SC-8', 'SC-12', 'SC-13']}
tcal = {'test-cycle': cyc}
recs = [{'record': f'evidence/T-1.1.{n}/README.md', 'activity': f'T-1.1.{n}', 'outcome': 'T-1.1', 'controls': ['SC-8'],
         'date': (clock - 10 * day).isoformat(), 'cycle': 'x'} for n in range(1, 6)]
recs.append({'record': 'evidence/T-1.2.1/README.md', 'activity': 'T-1.2.1', 'outcome': 'T-1.2', 'controls': ['SC-12'],
             'date': (clock - 400 * day).isoformat(), 'cycle': 'x'})
cadence = {'T-1.2.1': 'Periodic (Quarterly)'}
rep = C.report(cyc, recs, cadence, (clock - 500 * day).isoformat(), clock)
expect('a control with no record is missing', rep['missing'] == ['SC-13'])
expect('a control whose only record has aged out is stale, not missing', rep['stale'] == ['SC-12'])
expect('a control with a record inside its window is current', rep['current'] == ['SC-8'])

good = {'lead_days': 30, 'sample_size': 5, 'first_cycle_opens': cyc['opens'].isoformat(), 'reviews': [
    {'cycles': ['test-cycle'], 'date': clock, 'reviewer': issos[0], 'missing': 1, 'stale': 1,
     'samples': [{'record': r['record'], 'result': 'shows'} for r in recs[:5]]}]}
expect('a complete review passes', C.check(good, tcal, recs, issos, clock) == [])


def case(name, change, rule):
    g = copy.deepcopy(good)
    change(g)
    expect(f'rejected: {name}', any(e.startswith(rule) for e in C.check(g, tcal, recs, issos, clock)))


case('a review of a cycle the calendar lacks', lambda g: g['reviews'][0].update(cycles=['test-cycle', 'nope']), '(1)')
case('a review made by someone who is not an ISSO', lambda g: g['reviews'][0].update(reviewer='Jordan Ellery'), '(1)')
case('a review held too close to the cycle', lambda g: g['reviews'][0].update(date=cyc['opens'] - 5 * day), '(1)')
case('a review dated after the clock', lambda g: g['reviews'][0].update(date=clock + day), '(1)')
case('too few samples', lambda g: g['reviews'][0].update(samples=g['reviews'][0]['samples'][:2]), '(2)')
case('a sample supporting no control in the cycle',
     lambda g: g['reviews'][0]['samples'].__setitem__(0, {'record': 'evidence/NOPE/README.md', 'result': 'shows'}), '(2)')
case('a record that does not show its control, with no follow-up',
     lambda g: g['reviews'][0]['samples'][0].update(result='does-not-show'), '(2)')
case('a sample with no judgement', lambda g: g['reviews'][0]['samples'][0].update(result='fine'), '(2)')
case('a review that drops the report\'s counts', lambda g: g['reviews'][0].pop('stale'), '(3)')
case('a cycle whose review window began with no review',
     lambda g: (g.update(reviews=[], first_cycle_opens=clock.isoformat()), tcal['test-cycle'].update(opens=clock + 10 * day)), '(4)')
tcal['test-cycle']['opens'] = clock + 60 * day
ok = copy.deepcopy(good)
ok['reviews'][0]['samples'][0].update(result='does-not-show', follow_up='KST-0000')
expect('a record that does not show its control passes once it names its follow-up', C.check(ok, tcal, recs, issos, clock) == [])

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print('the completeness report held and 10 broken reviews were rejected')
