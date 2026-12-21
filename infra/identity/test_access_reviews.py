"""Test access_reviews.py: building a record, verifying removals, and escalating.

Each case builds its input from Graph's decision item shape or the register's own
schedule, so none depends on the demo clock.
Run from the repository root: python infra/identity/test_access_reviews.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import access_reviews as ar

failed = []
def expect(name, ok):
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok:
        failed.append(name)

grp = {'displayName': 'KESTREL-FLT-UAS-Operators'}
page = {'value': [
    {'principal': {'userPrincipalName': 'op1@kestrel.mil'}, 'reviewedBy': {'userPrincipalName': 'lead@kestrel.mil'}, 'resource': grp, 'decision': 'Approve', 'justification': 'Flies weekly'},
    {'principal': {'userPrincipalName': 'op2@kestrel.mil'}, 'reviewedBy': {'userPrincipalName': 'lead@kestrel.mil'}, 'resource': grp, 'decision': 'Deny', 'justification': None},
    {'principal': {'userPrincipalName': 'op3@kestrel.mil'}, 'reviewedBy': None, 'resource': grp, 'decision': 'NotReviewed'},
]}
opened, closed = dt.date(2099, 1, 4), dt.date(2099, 1, 18)
rec = ar.build_record('operators', '2099-Q1', opened, closed, [page])
expect('every item becomes a decision', len(rec['decisions']) == 3)
expect('a denial and an undecided item both become removals', sorted(r['subject'] for r in rec['removals']) == ['op2@kestrel.mil', 'op3@kestrel.mil'])
expect('an approval keeps its justification', rec['decisions'][0]['justification'] == 'Flies weekly')
expect('a new removal awaits its ticket and is not verified', all(r['ticket'] == '' and r['verified'] is False for r in rec['removals']))

for r in rec['removals']:
    r['applied'], r['ticket'] = dt.date(2099, 1, 20), 'KSD-1'
still = ar.verify(rec, {'KESTREL-FLT-UAS-Operators': ['op1@kestrel.mil', 'op3@kestrel.mil']})
expect('a subject still in the group is reported', [r['subject'] for r in still] == ['op3@kestrel.mil'])
expect('a subject gone from the group is verified', [r['verified'] for r in rec['removals']] == [True, False])

reg = ar.load_register()
schedule = reg['reminders']['schedule']
pending = [{'campaign': 'operators', 'scope': 'KESTREL Operators review: uas-operator', 'opened': str(opened), 'reviewer_group': 'fleet-ops-lead', 'pending': 4},
           {'campaign': 'team-members', 'scope': 'KESTREL Team members review: data-engineer', 'opened': str(opened), 'reviewer_group': 'data-lead', 'pending': 0}]
for step in schedule:
    out = ar.escalations(pending, opened + dt.timedelta(days=step['day']), reg)
    expect(f"day {step['day']} sends one {step['action']}, and nothing for an instance with no undecided items", len(out) == 1 and out[0]['action'] == step['action'])
first, middle, last = (ar.escalations(pending, opened + dt.timedelta(days=s['day']), reg)[0]['to'] for s in schedule)
expect('the first reminder goes to the reviewer group', first == reg['reviewer_groups']['fleet-ops-lead']['group'])
expect('the second goes to the reviewer group\'s escalation contact', middle == reg['reviewer_groups'][reg['reviewer_groups']['fleet-ops-lead']['escalate_to']]['group'])
expect('the last goes to the ISSM', last == reg['reviewer_groups']['issm']['group'])
expect('a day off the schedule sends nothing', ar.escalations(pending, opened + dt.timedelta(days=2), reg) == [])

raw = [[[{'item': {'displayName': 'KESTREL Operators review: uas-operator', 'descriptionForAdmins': 'AMP Section 6. campaign=operators reviewers=fleet-ops-lead'}},
         {'startDateTime': '2099-01-04T08:00:00Z'}], {'@odata.count': 4}]]
expect('a playbook row names its campaign, reviewer group, opening, and count',
       ar.pending_rows(raw) == [{'campaign': 'operators', 'reviewer_group': 'fleet-ops-lead', 'scope': 'KESTREL Operators review: uas-operator', 'opened': '2099-01-04', 'pending': 4}])

if failed:
    sys.exit(1)
print('access_reviews.py passed every case')
