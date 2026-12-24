"""Prove check_emerging.py rejects broken assessments and broken register links.
RK-1.9.1 to RK-1.9.3.

Each case copies the assessments and the register in memory, breaks one thing, and
expects the check to name the rule. Nothing is written to the repository, and no case
depends on the demo clock.
Run from the repository root: python tools/risk/test_check_emerging.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_emerging as C  # noqa: E402

base = C.sources()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def fresh():
    s = {k: json.loads(json.dumps(v, default=str)) for k, v in base.items() if k in ('emerging', 'register')}
    s.update({k: set(v) for k, v in base.items() if k not in ('emerging', 'register')})
    return s


def eta(s, aid):
    return next(a for a in s['emerging']['assessments'] if a['id'] == aid)


def exposure(s, aid, xid):
    return next(x for x in eta(s, aid)['exposures'] if x['id'] == xid)


def risk(s, rid):
    return next(r for r in s['register']['risks'] if r['id'] == rid)


def ai(s):
    return next(a for a in s['emerging']['assessments'] if a.get('ai'))


def other(s):
    return next(a for a in s['emerging']['assessments'] if not a.get('ai'))


def gap(s):
    """The first gap with a register entry, in an assessment still pending."""
    for a in s['emerging']['assessments']:
        for x in a['exposures']:
            if a['decision'] == 'pending' and x['coverage'] == 'gap' and x.get('risk'):
                return a, x
    raise LookupError


expect('the committed assessments pass', C.check(base) == [])


def case(name, change, rule):
    s = fresh()
    change(s)
    expect(f'rejected: {name}', any(e.startswith(rule) for e in C.check(s)))


case('a process with no trigger', lambda s: s['emerging']['process'].pop('trigger'), '(1)')
case('a process routing to no SIP outcome', lambda s: s['emerging']['process']['routes'].update({'ZZ-9.9': 'Nowhere'}), '(1)')
case('two assessments sharing an ID', lambda s: s['emerging']['assessments'][1].update(id=s['emerging']['assessments'][0]['id']), '(2)')
case('an assessment nobody proposed', lambda s: ai(s).pop('proposed_by'), '(2)')
case('an assessment dated in words', lambda s: ai(s).update(assessed='last spring'), '(2)')
case('an exposure rated off Section 1', lambda s: gap(s)[1].update(rating='Low'), '(3)')
case('an exposure naming a control outside the SCTM', lambda s: gap(s)[1]['controls'].append('ZZ-99'), '(3)')
case('a gap with no design answer', lambda s: gap(s)[1].pop('design_answer'), '(3)')
case('a covered exposure naming nothing that covers it',
     lambda s: next(x for a in s['emerging']['assessments'] for x in a['exposures'] if x['coverage'] == 'covered').pop('covered_by'), '(3)')
case('an AI technology not handed to the use case inventory',
     lambda s: ai(s).update(routes=[r for r in ai(s)['routes'] if r['to'] != 'GV-4.1']), '(4)')
case('an AI technology handed to a supplier that does not exist',
     lambda s: [r.update(ref='AIV-99') for r in ai(s)['routes'] if r['to'] == 'GV-4.6'], '(4)')
case('a system change not handed to the Security Impact Analysis', lambda s: other(s).update(routes=[]), '(4)')
case('an excluded environment the process does not list',
     lambda s: other(s)['excluded_environments'].append({'environment': 'the moon', 'why': 'no reason'}), '(4)')
case('a material exposure with no register entry', lambda s: gap(s)[1].update(risk=None), '(5)')
case('a register entry from another route', lambda s: risk(s, gap(s)[1]['risk'])['source'].update(route='threat-brief'), '(5)')
case('a register entry scored differently', lambda s: risk(s, gap(s)[1]['risk']).update(likelihood=1, rating='Low'), '(5)')
case('a register entry missing a control the exposure names', lambda s: risk(s, gap(s)[1]['risk'])['controls'].pop(), '(5)')
case('a register entry on the route that no exposure names', lambda s: gap(s)[1].update(risk=None, coverage='covered', covered_by='x', rating='Low',
                                                                                         likelihood=1, impact=1) or gap(s), '(5)')
case('a decision the process does not list', lambda s: ai(s).update(decision='maybe'), '(6)')
case('a declined technology with no reason', lambda s: other(s).pop('reason'), '(6)')
case('a declined technology whose register entry stays open',
     lambda s: [risk(s, x['risk']).update(status='treating') for x in other(s)['exposures'] if x.get('risk')], '(6)')
case('a pending technology whose gap entry was closed', lambda s: risk(s, gap(s)[1]['risk']).update(status='closed'), '(6)')


# RK-1.9.1. The watch list's cases.
def watch(s):
    return s['emerging']['watch']


def entry(s, status):
    return next(x for x in watch(s)['entries'] if x['status'] == status)


case('a watch list refreshed yearly', lambda s: watch(s).update(cadence='Periodic (Annual)'), '(7)')
case('a watch list with no sources', lambda s: watch(s).update(sources=[]), '(7)')
case('a next refresh more than a half-year out', lambda s: watch(s).update(refreshed='DATE-PENDING', next_due='2099-12-31'), '(7)')
case('a next refresh already past', lambda s: watch(s).update(refreshed='2001-01-10', next_due='2001-06-30'), '(7)')
case('two entries sharing an ID', lambda s: watch(s)['entries'][1].update(id=watch(s)['entries'][0]['id']), '(7)')
case('an entry from a source the list does not name', lambda s: entry(s, 'watching').update(source='a conference hallway'), '(7)')
case('an entry in a class the list does not name', lambda s: entry(s, 'watching').update(**{'class': 'weather balloons'}), '(7)')
case('an assessed entry naming no assessment', lambda s: entry(s, 'assessed').update(assessment='ETA-2099-999'), '(7)')
case('an assessment no entry traces to', lambda s: entry(s, 'assessed').update(status='watching'), '(7)')
case('a dropped entry with no reason', lambda s: entry(s, 'watching').update(status='dropped'), '(7)')

if failed:
    sys.exit(f'{len(failed)} expectations failed: {failed}')
print('the emerging technology assessments and watch list held and 32 broken copies were rejected')
