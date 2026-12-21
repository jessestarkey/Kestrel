"""Prove alert_quality.py proposes the right tuning action for each kind of rule.

The rows are notional report rows, built here from native.yaml's own thresholds, so a
threshold change does not break the cases.
Run from the repository root: python infra/detection/test_alert_quality.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alert_quality as A  # noqa: E402

Q = A.quality()
N = Q['min_findings'] * 4
SLOW = Q['disposition_hours']['medium'] * 60 * 2


def row(name, incidents=0, explained=0, fp=0, shared=0, minutes=10, findings=N, severity='medium'):
    return {'rule_name': name, 'severity': severity, 'findings': str(findings), 'incidents': str(incidents),
            'explained': str(explained), 'false_positives': str(fp), 'shared': str(shared), 'median_minutes': str(minutes)}


CASES = {
    # name: (row, the action expected, or None for no proposal)
    'a noisy rule': (row('noisy', fp=N, explained=0), 'rewrite'),
    'a rule that duplicates another': (row('twin', incidents=N // 2, explained=N // 2, shared=N), 'merge'),
    'a rule that fires on expected activity': (row('expected', explained=N), 're-tier'),
    'a rule analysts take too long on': (row('slow', incidents=N // 2, explained=N // 2, minutes=SLOW), 'attention'),
    'a useful rule': (row('useful', incidents=N // 2, explained=N // 2), None),
    'too few findings to judge': (row('quiet', fp=1, findings=Q['min_findings'] - 1), None),
    'false positives outrank duplication': (row('both', fp=N, shared=N), 'rewrite'),
    'one incident keeps a rule paging': (row('rare', incidents=1, explained=N - 1), None),
}
got = {p['rule']: p['action'] for p in A.propose([c[0] for c in CASES.values()], Q)}
failed = []
for name, (r, want) in CASES.items():
    have = got.get(r['rule_name'])
    print(f"{'ok' if have == want else 'WRONG'}: {name} -> {have}")
    if have != want:
        failed.append(name)
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} rules given the action the thresholds call for')
