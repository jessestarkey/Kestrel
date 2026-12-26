"""Tests for acceptance_events.py. AI-6.4.2.

The committed ledger must replay to the committed register. A register changed without an
event must fail, and syncing must bring the ledger back. Each extension must be its own
event, and every event must make a record the shared logging library accepts. Dates are
in 2099, so no case depends on the demo clock.
Run from the repository root: python tools/risk/test_acceptance_events.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'logging'))
import acceptance_events as ae  # noqa: E402
import kestrel_log  # noqa: E402

REG = ae.load(ae.REGISTER)
EVENTS = ae.load(ae.LEDGER)['events']
failed = []


def expect(name, ok, detail=''):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(f'{name} {detail}')


def entry(reg, acc):
    return next(e for e in reg['acceptances'] if e['id'] == acc)


expect('the committed ledger replays to the register', not ae.problems(REG, EVENTS), ae.problems(REG, EVENTS))

reg = copy.deepcopy(REG)
# Add a review to whatever the register already holds, so the case does not depend on its count.
entry(reg, 'ACC-2028-006')['reviews'] = list(entry(reg, 'ACC-2028-006')['reviews'] or []) + [{'date': '2099-01-10', 'by': 'PMO ISSE', 'decision': 'continue', 'note': 'Notional'}]
expect('a review with no event fails', any('reviews' in p for p in ae.problems(reg, EVENTS)))
new = ae.pending(reg, EVENTS, '2099-01-10')
expect('sync adds one reviewed event', [e['action'] for e in new] == ['reviewed'] and new[0]['source'] == 'trail')
expect('and the ledger then replays', not ae.problems(reg, EVENTS + new))

reg = copy.deepcopy(REG)
e = entry(reg, 'ACC-2028-006')
e['extensions'] = (e.get('extensions') or []) + [{'date': f'2099-0{m}-01', 'by': 'AO', 'expires': f'2099-0{m + 1}-01', 'reason': 'Notional'} for m in (1, 2, 3)]
new = ae.pending(reg, EVENTS, '2099-03-01')
expect('three extensions are three events', [x['action'] for x in new] == ['extended'] * 3)
expect('the replayed expiry is the last extension', ae.replay(EVENTS + new)['ACC-2028-006']['expires'] == '2099-04-01')
expect('a wrong expiry fails', any('expires' in p for p in ae.problems(reg, EVENTS + new[:2])) or any('extensions' in p for p in ae.problems(reg, EVENTS + new[:2])))

reg = copy.deepcopy(REG)
entry(reg, 'ACC-2028-006')['status'] = 'closed'
expect('a closure with no event fails', any('status' in p for p in ae.problems(reg, EVENTS)))
new = ae.pending(reg, EVENTS, '2099-01-10')
expect('sync adds the closure', [x['action'] for x in new] == ['closed'] and not ae.problems(reg, EVENTS + new))

reg = copy.deepcopy(REG)
reg['acceptances'] = [x for x in reg['acceptances'] if x['id'] != 'ACC-2028-001']
expect('a deleted entry fails', any('never deleted' in p for p in ae.problems(reg, EVENTS)))

reg = copy.deepcopy(REG)
# A copy of an entry the AO decided, put back to a request with no decision.
reg['acceptances'].append(dict(copy.deepcopy(entry(REG, 'ACC-2029-001')), id='ACC-2099-001', status='requested', decided=None))
expect('a new entry with no event fails', any('no event' in p for p in ae.problems(reg, EVENTS)))
expect('sync records its creation', [x['action'] for x in ae.pending(reg, EVENTS, '2099-01-10')] == ['created'])

old = copy.deepcopy(entry(REG, 'ACC-2028-006'))
new = dict(old, compensating=old['compensating'] + ['Notional'])
expect('a changed compensating measure is a modification', [x['action'] for x in ae.changes(old, new, '2099-01-10')] == ['modified'])
expect('an unknown action fails', any('unknown event' in p for p in ae.problems(REG, EVENTS + [dict(EVENTS[0], action='deleted')])))

for x in EVENTS[:5]:
    r = ae.record(x, None, None)
    rec = dict(app='risk-acceptance-log', release='test', env='test', host='runner', time=kestrel_log.now(), trace_id='a' * 32,
               **{'class': r.pop('cls')}, **r)
    expect(f"the {x['action']} event makes a schema-valid record", not kestrel_log.problems(rec), kestrel_log.problems(rec))

if failed:
    sys.exit('\n'.join(failed))
print('The ledger replays to the register, unrecorded changes fail, and every event makes a valid record')
