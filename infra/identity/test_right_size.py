"""Prove right_size.py proposes and removes unused permissions as AMP Section 5 sets.

The exports are invented rows, dated against a fixed as-of date rather than today.
Run from the repository root: python infra/identity/test_right_size.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import right_size as r

pm, bg = r.rules()
AS_OF = dt.date(2028, 8, 15)
U = pm['unused_days']
d = lambda n: str(AS_OF - dt.timedelta(days=n))
memberships = [
    {'account': 'a.used', 'bundle': 'imagery-analyst', 'granted': d(400), 'last_used': d(5)},
    {'account': 'b.stale', 'bundle': 'developer', 'granted': d(400), 'last_used': d(U)},
    {'account': 'c.new', 'bundle': 'data-scientist', 'granted': d(20), 'last_used': ''},
    {'account': 'd.never', 'bundle': 'data-engineer', 'granted': d(U + pm['new_grace_days']), 'last_used': ''},
    {'account': 'bg-directory', 'bundle': 'platform-operator', 'granted': d(900), 'last_used': ''},
    {'account': 'e.undecided', 'bundle': 'developer', 'granted': d(400), 'last_used': d(200)},
    {'account': 'f.kept', 'bundle': 'developer', 'granted': d(400), 'last_used': d(200)},
    {'account': 'g.removed', 'bundle': 'security-analyst', 'granted': d(400), 'last_used': d(200)},
]
assignments = [
    {'principal': 'h.cloud', 'role': 'Reader', 'scope': '/subscriptions/ml-prod', 'granted': d(300), 'last_used': d(U + 1)},
    {'principal': 'i.cloud', 'role': 'Reader', 'scope': '/subscriptions/ml-prod', 'granted': d(300), 'last_used': d(U - 1)},
]
decisions = [
    {'kind': 'bundle', 'who': 'e.undecided', 'what': 'developer', 'proposed': d(pm['decision_days'] + 1), 'decision': ''},
    {'kind': 'bundle', 'who': 'f.kept', 'what': 'developer', 'proposed': d(10), 'decision': 'keep'},
    {'kind': 'bundle', 'who': 'g.removed', 'what': 'security-analyst', 'proposed': d(3), 'decision': 'remove'},
]
acts = {(x['who']): x['action'] for x in r.analyze(memberships, assignments, decisions, AS_OF, pm, bg)}
want = {'b.stale': 'propose', 'd.never': 'propose', 'e.undecided': 'remove', 'g.removed': 'remove', 'h.cloud': 'propose'}
fails = [f'{k}: got {acts.get(k)}, want {v}' for k, v in want.items() if acts.get(k) != v]
fails += [f'{k}: acted on, but should be left alone' for k in acts if k not in want]
for f in fails:
    print('FAILED:', f)
if fails:
    sys.exit(f'{len(fails)} failed')
print(f'{len(memberships) + len(assignments)} grants analyzed: {len(want)} acted on as AMP Section 5 sets, and a used grant, a new grant, a kept grant, and a break-glass account left alone')
