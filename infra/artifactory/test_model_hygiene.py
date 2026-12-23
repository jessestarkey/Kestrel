"""Tests for model_hygiene.py. AI-9.7.1 and AI-9.7.2.

A notional ml-models listing holds a loaded version, its rollback target, an older
certified version, an open evaluation, an IL6 baseline, and stale candidates with their
Cosign tags. The plan must keep every referenced version, delete only the stale ones with
their tags, and mark each removed version's lineage. The report must flag a family whose
rollback target is missing.
Run from the repository root: python infra/artifactory/test_model_hygiene.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_hygiene as mh  # noqa: E402

TODAY = dt.date(2099, 6, 1)
OLD, NEW = '2098-01-01', '2099-05-20'
R = mh.rules()


def item(path, created, hexd, **props):
    return {'path': path, 'created': created, 'sha256': hexd, 'properties': [{'key': k.replace('_', '.', 1).replace('_', '-'), 'value': v} for k, v in props.items()]}


H = {k: c * 64 for k, c in zip(['serving', 'rollback', 'older', 'eval', 'il6', 'stale', 'fresh'], 'abcdef0')}
AQL = [
    item('cloud-detection/3.0.0', OLD, H['serving'], kestrel_model='KMOD-002', kestrel_certified='2098-03-01'),
    item('cloud-detection/2.0.0', OLD, H['rollback'], kestrel_model='KMOD-002', kestrel_certified='2098-02-01'),
    item('cloud-detection/1.0.0', OLD, H['older'], kestrel_model='KMOD-002', kestrel_certified='2098-01-15'),
    item('cloud-detection/3.1.0-rc1', OLD, H['eval'], kestrel_evaluation='open'),
    item('onboard-detection/1.0.0', OLD, H['il6'], kestrel_il6_baseline='true'),
    item('person-detection/0.9.0-rc2', OLD, H['stale']),
    item('person-detection/0.9.0-rc3', NEW, H['fresh']),
    item('person-detection/sha256-' + H['stale'] + '.sig', OLD, '9' * 64),
    item('person-detection/sha256-' + H['stale'] + '.att', OLD, '8' * 64),
    item('cloud-detection/sha256-' + H['older'] + '.att', OLD, '7' * 64),
]


def version(v, hexd, reg):
    return {'version': v, 'artifact': f'artifactory.kestrel.mil/ml-models/cloud-detection@sha256:{hexd}', 'registered': reg, 'environments': ['cloud']}


RECORDS = {'cloud-detection': {'versions': [version('1.0.0', H['older'], '2098-01-15'), version('2.0.0', H['rollback'], '2098-02-01'), version('3.0.0', H['serving'], '2098-03-01')]},
           'onboard-detection': {'versions': []}, 'person-detection': {'versions': []}}
LOADED = {'sha256:' + H['serving']}


def main():
    fails = []
    items = mh.items_from_aql(AQL)
    keep, short = mh.protected(items, RECORDS, LOADED, R['rollback_depth'])
    want = {'sha256:' + H['serving']: 'loaded', 'sha256:' + H['rollback']: 'rollback', 'sha256:' + H['eval']: 'evaluation', 'sha256:' + H['il6']: 'il6-baseline'}
    for d, why in want.items():
        if keep.get(d) != why:
            fails.append(f'{d[:14]} should be kept as {why}, got {keep.get(d)}')
    if short:
        fails.append(f'no family is short of its rollback depth here: {short}')
    deletions, held = mh.plan(items, keep, R, TODAY)
    paths = {d['path'] for d in deletions}
    expect = {'cloud-detection/1.0.0', 'person-detection/0.9.0-rc2', 'person-detection/sha256-' + H['stale'] + '.sig',
              'person-detection/sha256-' + H['stale'] + '.att', 'cloud-detection/sha256-' + H['older'] + '.att'}
    if paths != expect:
        fails.append(f'the plan deletes {sorted(paths)}, expected {sorted(expect)}')
    if {h['reason'] for h in held} != {'loaded', 'rollback', 'evaluation', 'il6-baseline'}:
        fails.append('every referenced version past its window is reported as held, with its reason')
    marks = mh.lineage_marks(deletions, TODAY)
    if sorted(m['version'] for m in marks) != ['0.9.0-rc2', '1.0.0'] or any(m['state'] != 'removed' for m in marks):
        fails.append('each removed version has its lineage marked removed, and no Cosign tag does')
    text, departs = mh.report(items, held, short, deletions, R, TODAY)
    if departs or '| cloud-detection | 180 |' not in text or '## Removed this period' not in text:
        fails.append('the report shows each family and its removals, with no departure')
    gone = [i for i in items if i['digest'] != 'sha256:' + H['rollback']]
    _, short2 = mh.protected(gone, RECORDS, LOADED, R['rollback_depth'])
    _, departs2 = mh.report(gone, [], short2, [], R, TODAY)
    if short2 != [('cloud-detection', 0)] or not departs2:
        fails.append('a family whose rollback target left the registry is below the minimum depth, and the report fails')
    try:
        mh.plan(mh.items_from_aql([item('new-model/1.0.0', OLD, '1' * 64)]), {}, R, TODAY)
        fails.append('a family with no retention window must not be cleaned')
    except ValueError:
        pass
    if fails:
        sys.exit('\n'.join(fails))
    print('model hygiene: references are kept, stale versions go with their tags and lineage marks, and the report flags a lost rollback target')


if __name__ == '__main__':
    main()
