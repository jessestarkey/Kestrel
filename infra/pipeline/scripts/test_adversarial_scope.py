"""Prove adversarial_scope.py finds high-risk changes and holds them until a complete review.

Run from the repository root: python infra/pipeline/scripts/test_adversarial_scope.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adversarial_scope as S  # noqa: E402

CFG = S.load(os.path.join(HERE, 'adversarial-review.yaml'))
NOTE = """## Adversarial review
Criteria: AR-1
Attempted:
- AR-1: Replayed a token issued for another audience: sound
- AR-1: Called the route with no token through the health check's path: finding ARF-2028-001
Findings:
- ARF-2028-001: High, ticket APPSEC-12
"""
MR = {'team': 'mt1', 'author': 'dev1', 'approvers': ['praman'], 'notes': [{'author': 'praman', 'body': NOTE}]}


def mr(**kw):
    return {**MR, **kw}


CASES = [
    ('an auth folder is in scope', 'AR-1' in S.scope({'app/auth/tokens.py': []}, CFG), True),
    ('a paved road crypto module is in scope', 'AR-2' in S.scope({'app/platform/crypto.py': []}, CFG), True),
    ('an added hashlib import is in scope', 'AR-2' in S.scope({'app/util.py': ['import hashlib']}, CFG), True),
    ('an added tool decorator is in scope', 'AR-5' in S.scope({'agent/search.py': ['@tool']}, CFG), True),
    ('a new proto file is in scope', 'AR-6' in S.scope({'api/v1/detections.proto': []}, CFG), True),
    ('an agent instruction file is in scope', 'AR-5' in S.scope({'services/portal/AGENTS.md': []}, CFG), True),
    ('a README change is out of scope', S.scope({'README.md': ['Fix a typo']}, CFG), {}),
    ('a folder named authoring is out of scope', S.scope({'docs/authoring/guide.md': []}, CFG), {}),
    ('nothing matched needs no review', S.judge({}, mr(approvers=[]), CFG), []),
    ('a complete review passes', S.judge({'AR-1': ['x']}, MR, CFG), []),
    ('no approval holds the merge', bool(S.judge({'AR-1': ['x']}, mr(approvers=[]), CFG)), True),
    ('an undesignated approver holds it', bool(S.judge({'AR-1': ['x']}, mr(approvers=['kvoss'], notes=[{'author': 'kvoss', 'body': NOTE}]), CFG)), True),
    ('a reviewer from the authoring team holds it', bool(S.judge({'AR-1': ['x']}, mr(team='security'), CFG)), True),
    ('the author approving holds it', bool(S.judge({'AR-1': ['x']}, mr(author='praman'), CFG)), True),
    ('an approval with no note holds it', bool(S.judge({'AR-1': ['x']}, mr(notes=[]), CFG)), True),
    ('a note missing a criterion holds it', bool(S.judge({'AR-1': ['x'], 'AR-2': ['y']}, MR, CFG)), True),
    ('an unsettled attempt holds it', bool(S.judge({'AR-1': ['x']}, mr(notes=[{'author': 'praman', 'body': NOTE.replace(': sound', '')}]), CFG)), True),
    ('a finding neither fixed nor ticketed holds it', bool(S.judge({'AR-1': ['x']}, mr(notes=[{'author': 'praman', 'body': NOTE.replace('ticket APPSEC-12', 'later')}]), CFG)), True),
    ('a finding with no severity holds it', bool(S.judge({'AR-1': ['x']}, mr(notes=[{'author': 'praman', 'body': NOTE.replace('High,', 'Serious,')}]), CFG)), True),
    ('a review that read the AI analysis and attempted independently passes',
     S.judge({'AR-1': ['x']}, mr(notes=[{'author': 'praman', 'body': NOTE.replace('Attempted:', 'AI analysis: read\nAttempted:').replace('audience: sound', 'audience, from AI-2: sound')}]), CFG), []),
    ('a review made only of AI leads holds it',
     bool(S.judge({'AR-1': ['x']}, mr(notes=[{'author': 'praman', 'body': NOTE.replace('Attempted:', 'AI analysis: read\nAttempted:').replace('audience: sound', 'audience, from AI-2: sound').replace("health check's path", "health check's path in AI-3")}]), CFG)), True),
    ('an AI analysis line with another value holds it',
     bool(S.judge({'AR-1': ['x']}, mr(notes=[{'author': 'praman', 'body': NOTE.replace('Attempted:', 'AI analysis: skimmed\nAttempted:')}]), CFG)), True),
    ('the PMO ISSE reviews the Security Team', S.judge({'AR-1': ['x']}, mr(team='security', approvers=['jellery'], notes=[{'author': 'jellery', 'body': NOTE}]), CFG), []),
]
failed = [name for name, got, want in CASES if got != want]
for name, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
