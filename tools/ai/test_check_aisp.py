"""Prove check_aisp.py passes the real review record and rejects each broken copy.

The clock is read from tools/clock.json.
Run from the repository root: python tools/ai/test_check_aisp.py
"""
import copy, datetime, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_aisp as ca  # noqa: E402

REC = yaml.safe_load(open(os.path.join(HERE, 'aisp-reviews.yaml'), encoding='utf-8'))
AISP = open(ca.AISP, encoding='utf-8').read()
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def ago(days):
    return (CLOCK - datetime.timedelta(days=days)).isoformat()


CASES = {
    'another owner': (lambda d: d['rec'].update(owner='PMO ISSE'), None, '(1) the ML Team lead reviews'),
    'a review without the board': (lambda d: d['rec'].update(reviewers=['ISSM']), None, '(1) the ML Team lead reviews'),
    'a plan with no annual cadence': (None, lambda a: a.replace('**Review Cadence:** Annually', '**Review Cadence:** As needed'), 'annual review cadence'),
    'a trigger the plan no longer lists': (None, lambda a: a.replace('- A change to the foundation model, or the provider', '- A change to the provider'), 'differ from the plan'),
    'no review within a year of approval': (lambda d: d['rec'].update(approved=str(min(ca.day(r['date'], CLOCK) for r in d['rec']['reviews']) - datetime.timedelta(days=400))), None, 'more than a year after'),
    'no review in the last year': (lambda d: d['rec'].update(reviews=[dict(d['rec']['reviews'][0], date=ago(380))]), None, 'no review since'),
    'a review after the clock': (lambda d: d['rec']['reviews'][0].update(date=ago(-2)), None, 'after the clock'),
    'a section left unweighed': (lambda d: d['rec']['reviews'][0]['sections'].pop('7'), None, 'does not weigh section 7'),
    'a section weighed with no reason': (lambda d: d['rec']['reviews'][0]['sections'].update({'5': 'OK'}), None, 'does not weigh section 5'),
    'a review with no outcome': (lambda d: d['rec']['reviews'][0].pop('outcome'), None, 'names no reviewer'),
    'an event of no listed trigger': (lambda d: d['rec']['events'][0].update(trigger='A new moon'), None, 'names no listed trigger'),
    'an event no version answers': (lambda d: d['rec']['events'][0].update(answered_by='9.9'), None, 'answered by no version'),
    'an event answered by an earlier review': (lambda d: d['rec']['events'].append({'date': ago(-1), 'trigger': REC['triggers'][0], 'what': 'x',
                                                                                     'answered_by': 'AISP-R-2028-1'}), None, 'answered by no version'),
}

failed = []
found = ca.check(REC, AISP, CLOCK)
print(f"{'passed' if not found else 'FAILED'}: the real record {found if found else ''}")
failed += ['the real record'] if found else []
for label, (rchange, achange, expect) in CASES.items():
    d = {'rec': copy.deepcopy(REC)}
    if rchange:
        rchange(d)
    found = ca.check(d['rec'], achange(AISP) if achange else AISP, CLOCK)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
