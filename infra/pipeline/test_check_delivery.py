"""Prove check_delivery.py and the delivery scripts reject what they should.

Covers the check's broken copies, and rollback_gate.py, progressive.py, and
feature_flags.py on built cases, with dates far from the demo clock.

Run from the repository root: python infra/pipeline/test_check_delivery.py
"""
import copy, datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'scripts'))
from check_delivery import check, context  # noqa: E402
import feature_flags, progressive, rollback_gate  # noqa: E402

PROG = yaml.safe_load(open(os.path.join(HERE, 'progressive.yaml'), encoding='utf-8'))
FLAGS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'gitlab', 'feature-flags.yaml'), encoding='utf-8'))
CTX = context()
failed = []


def expect(name, ok):
    print(('ok      ' if ok else 'FAILED  ') + name)
    if not ok:
        failed.append(name)


def crit(p, cid):
    return next(c for c in p['criteria'] if c['id'] == cid)


CASES = {
    'a rollback that skips the gate': ('ctx', lambda c: c.update(bundle=c['bundle'].replace('rollback_gate.py', 'echo.py'))),
    'a rollback applied before the gate': ('ctx', lambda c: c.update(bundle=c['bundle'].replace(
        '    - kubectl -n "$NAMESPACE" apply -f "$BUNDLE_DIR/k8s"\n', '').replace('    - >\n      python3.12 infra/pipeline/scripts/rollback_gate.py',
        '    - kubectl -n "$NAMESPACE" apply -f "$BUNDLE_DIR/k8s"\n    - >\n      python3.12 infra/pipeline/scripts/rollback_gate.py'))),
    'a rollback on a team runner': ('ctx', lambda c: c.update(bundle=c['bundle'].replace(
        '.rollback:\n  stage: deploy\n  image: artifactory.kestrel.mil/platform/build-base:2028.01.1\n  tags: [release]',
        '.rollback:\n  stage: deploy\n  image: artifactory.kestrel.mil/platform/build-base:2028.01.1\n  tags: [mt1]'))),
    'a rollback with no SBOM check': ('ctx', lambda c: c.update(bundle=c['bundle'].replace('--type cyclonedx', '--type custom'))),
    'no rollback target kept': ('ctx', lambda c: c['retention'].update(rollback_depth=0)),
    'steps that never reach full traffic': ('prog', lambda p: p['steps'].pop()),
    'a step with no bake': ('prog', lambda p: p['steps'][1].update(bake_minutes=0)),
    'no authorization signal': ('prog', lambda p: p['criteria'].remove(crit(p, 'authorization-denials'))),
    'an authentication signal treated as health': ('prog', lambda p: crit(p, 'authentication-failures').update(kind='health')),
    'a progressive job that skips verification': ('ctx', lambda c: c.update(bundle=c['bundle'].replace(
        '    - !reference [.verify-bundle, script]\n    - kubectl apply -f "$BUNDLE_DIR/k8s"\n    - export SPLUNK_TOKEN',
        '    - kubectl apply -f "$BUNDLE_DIR/k8s"\n    - export SPLUNK_TOKEN'))),
    'diagnostics left out of the categories': ('flags', lambda f: f['categories'].pop('diagnostics')),
    'flags that live a year': ('flags', lambda f: f.update(max_days=365)),
    'no flag gate in the model': ('ctx', lambda c: c['model']['disqualifying']['gate_jobs'].remove('feature-flag-gate')),
    'flag files outside Security review': ('ctx', lambda c: c.update(codeowners=c['codeowners'].replace('/.kestrel/feature-flags.yaml\n', ''))),
}
expect('the real files pass', check(PROG, FLAGS, CTX) == [])
for name, (which, broken) in CASES.items():
    p, f, c = copy.deepcopy(PROG), copy.deepcopy(FLAGS), copy.deepcopy(CTX)
    broken({'prog': p, 'flags': f, 'ctx': c}[which])
    expect(f'rejects {name}', bool(check(p, f, c)))

# progressive.py
counts = lambda **k: {'requests': (1000, 9000), **{x.replace('_', '-'): v for x, v in k.items()}}
expect('a clean window advances', progressive.judge(PROG, counts(authentication_failures=(5, 40)), 0)[0] == 'advance')
expect('a doubled denial rate aborts', progressive.judge(PROG, counts(authorization_denials=(40, 90)), 0)[0] == 'abort')
expect('a denial rate under its floor advances', progressive.judge(PROG, counts(authorization_denials=(5, 0)), 0)[0] == 'advance')
expect('one grant to a denied role aborts', progressive.judge(PROG, counts(authorization_grants_to_denied_roles=(1, 0)), 0)[0] == 'abort')
expect('a thin window rebakes once', progressive.judge(PROG, {'requests': (50, 900)}, 0)[0] == 'rebake')
expect('a second thin window aborts', progressive.judge(PROG, {'requests': (50, 900)}, 1)[0] == 'abort')
expect('runtime protection waits for Phase 4', progressive.judge(PROG, counts(runtime_protection_events=(3, 0)), 0, phase=2)[0] == 'advance'
       and progressive.judge(PROG, counts(runtime_protection_events=(3, 0)), 0, phase=4)[0] == 'abort')
weights, aborted = [], []
out = progressive.rollout(PROG, weights.append, lambda m: None,
                          lambda m: counts(server_errors=(50, 10)) if len(weights) == 2 else counts(), lambda: aborted.append(1))
expect('a failed criterion at the second step aborts and reverses', out[0] == 'aborted' and weights == [5, 25] and aborted == [1])
weights = []
expect('a clean rollout reaches full traffic', progressive.rollout(PROG, weights.append, lambda m: None, lambda m: counts(), lambda: None)[0] == 'promoted'
       and weights == [5, 25, 50, 100])

# feature_flags.py
RULES = FLAGS
TODAY = dt.date(2099, 1, 1)
good = {'name': 'strict-citations', 'owner': 'Mission Team 1', 'mechanism': 'release-config', 'security_relevant': True,
        'category': 'validation', 'switches': 'Refuses unresolved citations', 'added': '2098-12-01', 'retire_by': '2099-05-01', 'value': True}
expect('a well-formed flag passes', feature_flags.problems([good], RULES, TODAY) == [])
for name, change in {'a security flag served at run time': {'mechanism': 'gitlab', 'value': None},
                     'a security flag with no category': {'category': None},
                     'a validation flag called not security relevant': {'security_relevant': False},
                     'a flag past its retirement': {'retire_by': '2098-12-31'},
                     'a flag meant to live a year': {'retire_by': '2099-12-30'},
                     'a release-config flag with no value': {'value': None}}.items():
    f = {k: v for k, v in {**good, **change}.items() if v is not None}
    expect(f'rejects {name}', bool(feature_flags.problems([f], RULES, TODAY)))
expect('rejects a flag declared twice', bool(feature_flags.problems([good, good], RULES, TODAY)))

# rollback_gate.py
MODEL = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'release-risk', 'model.yaml'), encoding='utf-8'))
D = 'sha256:' + 'a' * 64
items = [{'path': 'mt1/portal/v1.3.0/manifest.json', 'created': '2098-11-01', 'digest': D, 'props': {'kestrel.app': 'KAPP-900', 'kestrel.certified': '2098-11-02'}}]
apps = {'portal': {'assets': 'KAPP-900', 'image': 'artifactory.kestrel.mil/mt1/portal@sha256:' + 'b' * 64}}
rec = {'project': 'mt1/portal', 'release': 'v1.3.0', 'decision': 'proceed', 'doubled': False, 'blocking': [],
       'scored': [{'key': 'iac|x|main.tf', 'input': 'iac', 'severity': 'Medium'}], 'never_overridden': [], 'override': None}
A = {'app': 'KAPP-900', 'project': 'mt1/portal', 'target': 'v1.3.0', 'image': 'artifactory.kestrel.mil/mt1/portal@' + D, 'evidence': []}
never = lambda acc: None
expect('a certified prior release with clean evidence may return', rollback_gate.decide(A, items, apps, rec, MODEL, [], never)[0])
for name, (a, it, ap, r) in {
        'a release never certified': (A, [dict(items[0], props={'kestrel.app': 'KAPP-900'})], apps, rec),
        'a revoked certification for another application': (A, [dict(items[0], props={'kestrel.app': 'KAPP-901', 'kestrel.certified': '2098-11-02'})], apps, rec),
        'the fielded release itself': (A, items, {'portal': {'assets': 'KAPP-900', 'image': A['image']}}, rec),
        'missing provenance': (dict(A, evidence=['provenance: missing']), items, apps, rec),
        'a target the gate blocked': (A, items, apps, dict(rec, decision='block')),
        'a decision record for another release': (A, items, apps, dict(rec, release='v1.2.0')),
        'a finding today\'s model blocks': (A, items, apps, dict(rec, scored=[{'key': 'dast|CWE-89|/q', 'input': 'dast', 'severity': 'High'}])),
        'an override no longer in force': (A, items, apps, dict(rec, decision='proceed-under-override', override={'acceptance': 'ACC-2098-001'})),
}.items():
    expect(f'refuses {name}', not rollback_gate.decide(a, it, ap, r, MODEL, [], never)[0])
ovr = [{'id': 'OVR-2098-001', 'project': 'mt1/portal', 'release': 'v1.3.0', 'acceptance': 'ACC-2098-002', 'findings': ['dast|CWE-89|/q']}]
expect('an override in force lets a blocked finding return',
       rollback_gate.decide(A, items, apps, dict(rec, scored=[{'key': 'dast|CWE-89|/q', 'input': 'dast', 'severity': 'High'}]), MODEL, ovr, lambda acc: {'id': acc})[0])

if failed:
    sys.exit(f'{len(failed)} failed: {failed}')
print(f'all {len(CASES)} broken copies rejected, and the rollback, progressive, and feature flag rules hold')
