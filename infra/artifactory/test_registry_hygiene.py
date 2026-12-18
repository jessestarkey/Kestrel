"""Prove registry_hygiene.py keeps every referenced image and deletes the rest past their window.

Run from the repository root: python infra/artifactory/test_registry_hygiene.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import registry_hygiene as h  # noqa: E402

R = h.rules()
TODAY = dt.date(2028, 11, 1)
OLD = str(TODAY - dt.timedelta(days=R['windows']['candidate'] + 10))
MID = str(TODAY - dt.timedelta(days=R['windows']['devtest'] + 5))
NEW = str(TODAY - dt.timedelta(days=2))


def d(c):
    return 'sha256:' + c * 64


IMG = 'artifactory.kestrel.mil/platform/planning-agent'
APPS = {'mission-planning-agent': {'origin': 'first-party', 'lifecycle': 'fielded', 'image': f'{IMG}@{d("a")}'},
        'confluence': {'origin': 'third-party', 'lifecycle': 'fielded', 'version': '10.2.22'}}
RELEASES = [{'app': 'mission-planning-agent', 'version': '1.2.0', 'image': f'{IMG}@{d("a")}', 'certified': '2028-08-01'},
            {'app': 'mission-planning-agent', 'version': '1.1.0', 'image': f'{IMG}@{d("b")}', 'certified': '2028-05-01'},
            {'app': 'mission-planning-agent', 'version': '1.0.0', 'image': f'{IMG}@{d("c")}', 'certified': '2028-02-01'}]
ITEMS = [
    {'path': 'planning-agent/1.2.0', 'created': OLD, 'digest': d('a')},   # fielded
    {'path': 'planning-agent/1.1.0', 'created': OLD, 'digest': d('b')},   # rollback
    {'path': 'planning-agent/1.0.0', 'created': OLD, 'digest': d('c')},   # past depth, deleted
    {'path': 'planning-agent/sha256-' + 'c' * 64 + '.sig', 'created': OLD, 'digest': d('9')},
    {'path': 'planning-agent/sha256-' + 'a' * 64 + '.sig', 'created': OLD, 'digest': d('8')},
    {'path': 'planning-agent/feature-x-3f2a', 'created': MID, 'digest': d('d')},  # devtest past 30 days
    {'path': 'planning-agent/feature-y-77aa', 'created': NEW, 'digest': d('e')},  # devtest inside window
    {'path': 'planning-agent/0.9.0', 'created': OLD, 'digest': d('f')},   # IL6 baseline
    {'path': 'planning-agent/hotfix-1', 'created': MID, 'digest': d('0')},  # running in a spoke
]
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


keep, short = h.protected(APPS, RELEASES, [{'digest': d('0')}], [d('f')], R['rollback_depth'])
dels, held = h.plan(ITEMS, keep, R, TODAY)
gone = {x['path'] for x in dels}
expect('the fielded release is kept past its window', 'planning-agent/1.2.0' not in gone)
expect('the certified release before it is kept for rollback', 'planning-agent/1.1.0' not in gone)
expect('an older certified release past its window is deleted', 'planning-agent/1.0.0' in gone)
expect("a deleted image's signature goes with it", 'planning-agent/sha256-' + 'c' * 64 + '.sig' in gone)
expect("a kept image's signature stays", 'planning-agent/sha256-' + 'a' * 64 + '.sig' not in gone)
expect('a development build past 30 days is deleted', 'planning-agent/feature-x-3f2a' in gone)
expect('a development build inside its window stays', 'planning-agent/feature-y-77aa' not in gone)
expect('an IL6 baseline is kept', 'planning-agent/0.9.0' not in gone)
expect('an image running in a spoke is kept', 'planning-agent/hotfix-1' not in gone)
expect('each held image says why', {x['reason'] for x in held} >= {'fielded', 'rollback', 'il6-baseline', 'running'})
expect('the depth is met with one prior release', short == [])
text, departs = h.report(ITEMS, held, short, dels, APPS, TODAY)
expect('a compliant registry reports no departure', not departs and 'planning-agent/1.0.0' in text)
k2, short2 = h.protected(APPS, RELEASES[:1], [], [], R['rollback_depth'])
expect('an application with no prior release is below the rollback depth', short2 == [('mission-planning-agent', 0)])
_, departs2 = h.report([i for i in ITEMS if i['digest'] != d('a')], [], [], [], APPS, TODAY)
expect('a fielded release missing from the registry is a departure', departs2)

raw = [{'path': 'planning-agent/1.1.0', 'created': OLD, 'sha256': 'b' * 64,
        'properties': [{'key': 'kestrel.app', 'value': 'KAPP-110'}, {'key': 'kestrel.certified', 'value': '2028-05-01'}]},
       {'path': 'planning-agent/0.9.0', 'created': OLD, 'sha256': 'f' * 64, 'properties': [{'key': 'kestrel.il6-baseline', 'value': 'true'}]}]
rel, il6 = h.releases_from(h.items_from_aql(raw))
expect('certified releases and IL6 baselines come from manifest properties',
       rel == [{'app': 'KAPP-110', 'image': 'x@' + d('b'), 'certified': '2028-05-01'}] and il6 == [d('f')])
apps2 = {'mission-planning-agent': dict(APPS['mission-planning-agent'], assets='KAPP-110',
                                        observed_image=[f'{IMG}@{d("0")}'])}
k3, s3 = h.protected(apps2, rel, [], il6, R['rollback_depth'])
expect('a release keyed by its Assets number is a rollback target', k3.get(d('b')) == 'rollback' and s3 == [])
expect("an image Assets observed running is kept", k3.get(d('0')) == 'running')

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every registry hygiene case passed')
