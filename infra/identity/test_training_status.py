"""Prove training_status.py makes each decision the training procedures require.

Each case builds a small notional roster and completion record, runs the decider, and
checks the one decision the case is about. Dates are fixed, never today's.
Run from the repository root: python infra/identity/test_training_status.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from training_status import decide, from_issues, gate, required

NOW = '2028-07-15T06:00:00'
BASELINE = ['dod-cyber-awareness', 'dod-cui', 'kestrel-reporting']


def account(sam='ana.vale', **kw):
    a = {'sam': sam, 'dod_id': '1000000001', 'enabled': True, 'tier0': False, 'affiliation': 'performer',
         'bundles': [], 'privileged_tiers': [], 'description': ''}
    a.update(kw)
    return a


def done(courses, on='2028-01-10', dod_id='1000000001', verified=True):
    return [{'dod_id': dod_id, 'course': c, 'completed': on, 'verified': verified} for c in courses]


failed = []
def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'} {name}")
    if not ok:
        failed.append(name)


d = decide({'now': NOW, 'accounts': [account()], 'completions': done(BASELINE)})
expect('a current person is left alone', not any(d.values()))

d = decide({'now': NOW, 'accounts': [account()], 'completions': done(BASELINE, on='2027-07-14')})
expect('a course past its year suspends the account', [s['sam'] for s in d['suspend']] == ['ana.vale'])

d = decide({'now': NOW, 'accounts': [account()], 'completions': done(BASELINE, on='2027-07-15')})
expect('a course on its last day does not suspend', not d['suspend'])

d = decide({'now': NOW, 'accounts': [account()], 'completions': done(BASELINE, on='2027-08-14')})
expect('a reminder goes out 30 days before', len(d['remind']) == 2 and d['remind'][0]['due'] == '2028-08-14')

d = decide({'now': NOW, 'accounts': [account()], 'completions': done(BASELINE, verified=False)})
expect('an unverified certificate counts for nothing', d['suspend'] and not d['never_enrolled'])

d = decide({'now': NOW, 'accounts': [account()], 'completions': []})
expect('an account with no record is never enrolled and suspended', d['never_enrolled'] and d['suspend'])

d = decide({'now': NOW, 'accounts': [account(tier0=True, privileged_tiers=['tier0'])], 'completions': done(BASELINE)})
expect('a Tier 0 lapse opens a Tier 0 task instead', d['tier0'] and not d['suspend']
       and d['tier0'][0]['courses'] == ['privileged-administration'])

d = decide({'now': NOW, 'accounts': [account(bundles=['data-engineer'])], 'completions': done(BASELINE + ['model-and-data'])})
expect('a missing role curriculum suspends', d['suspend'] and d['suspend'][0]['courses'] == ['privacy-handling'])

held = account(enabled=False, description='Training hold: dod-cui lapsed on 2028-07-01')
d = decide({'now': NOW, 'accounts': [held], 'completions': done(BASELINE, on='2028-07-14')})
expect('a held account is restored once current', [r['sam'] for r in d['restore']] == ['ana.vale'])

d = decide({'now': NOW, 'accounts': [account(enabled=False, description='Departed 2028-07-01')],
            'completions': done(BASELINE, on='2028-07-14')})
expect('a disabled account not on training hold is never restored', not d['restore'])

d = decide({'now': NOW, 'accounts': [account()], 'completions': done(['dod-cyber-awareness', 'dod-cui'])})
expect('an account with no role is not held to the role briefing', not d['suspend'])

expect('a partner takes no DoD baseline course', required(account(affiliation='partner')) == [])

g = {'now': NOW, 'account': account(), 'completions': done(['dod-cyber-awareness'])}
expect('enrollment waits for the DoD CUI course', gate(g) == ['dod-cui'])
g['completions'] = done(['dod-cyber-awareness', 'dod-cui'])
expect('enrollment does not wait for the KESTREL briefing', gate(g) == [])
expect('a bundle waits for the briefing and its curricula', gate(g, 'developer') == ['kestrel-reporting', 'secure-development'])

F = {'dod_id': 'customfield_1', 'course': 'customfield_2', 'completed': 'customfield_3'}
issue = {'fields': {'customfield_1': '1000000001', 'customfield_2': {'value': 'dod-cui'}, 'customfield_3': '2028-01-10'}}
expect('a resolved service desk record reads as a verified completion',
       from_issues([issue], F) == done(['dod-cui']))

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('training_status.py made every expected decision')
