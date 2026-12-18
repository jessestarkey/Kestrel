"""Prove deployments.py records observed state and raises each drift class.

Run from the repository root: python infra/inventory/test_deployments.py
"""
import copy, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import deployments as d  # noqa: E402

A, B = 'sha256:' + 'a' * 64, 'sha256:' + 'b' * 64
RECORDS = {
    'mission-planning-agent': {'assets': 'KAPP-110', 'origin': 'first-party', 'lifecycle': 'fielded', 'environment': 'mt2-prod',
                               'version': '1.2.0', 'image': f'artifactory.kestrel.mil/platform/planning-agent@{A}'},
    'coding-agent': {'assets': 'KAPP-109', 'origin': 'first-party', 'lifecycle': 'in development'},
    'confluence': {'assets': 'KAPP-101', 'origin': 'third-party', 'lifecycle': 'fielded', 'version': '10.2.22'},
}


def pod(ns, image, digest, name='app'):
    return {'metadata': {'namespace': ns, 'name': f'{ns}-0', 'ownerReferences': [{'kind': 'StatefulSet', 'name': ns}]},
            'status': {'containerStatuses': [{'name': name, 'image': image, 'imageID': f"{image.split(':')[0]}@{digest}"},
                                             {'name': 'istio-proxy', 'image': 'mcr.microsoft.com/oss/istio/proxyv2:1.30', 'imageID': 'x'}]}}


def ns(name, app=None):
    return {'metadata': {'name': name, 'labels': {'kestrel.mil/app': app} if app else {}}}


NSS = [ns('planning-agent', 'planning-agent'), ns('confluence', 'confluence'), ns('coding-agent', 'coding-agent'), ns('mystery')]
TODAY = dt.date(2028, 9, 1)
failed = []


def run(pods, spoke, records=RECORDS):
    rows = d.collect(pods, NSS, spoke, records, TODAY)
    return rows, {f['class'] for f in d.drift(rows, spoke, records)}


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


good = pod('planning-agent', 'artifactory.kestrel.mil/platform/planning-agent:1.2.0', A)
rows, classes = run([good], 'mt2-prod')
expect('the certified release in its spoke raises nothing', classes == set())
expect('the mesh sidecar is not an application container', len(rows) == 1 and rows[0]['record'] == 'mission-planning-agent')
up = d.assets_updates(rows, RECORDS)['KAPP-110']
expect('observed state is written to its own attributes', up['observed_image'] == [f'artifactory.kestrel.mil/platform/planning-agent@{A}']
       and up['observed_environment'] == ['mt2-prod'] and 'image' not in up)
expect('another digest is an unauthorized version',
       run([pod('planning-agent', 'artifactory.kestrel.mil/platform/planning-agent:1.2.0', B)], 'mt2-prod')[1] == {'unauthorized-version'})
expect('the certified release in another spoke is in the wrong environment', run([good], 'mt1-prod')[1] == {'wrong-environment'})
expect('a fielded record with nothing running is missing', run([], 'mt2-prod')[1] == {'missing'})
expect('a namespace with no record is unrecorded',
       'unrecorded' in run([pod('mystery', 'artifactory.kestrel.mil/platform/x:1', A)], 'mt2-prod')[1])
expect('a record still in development running anywhere is unauthorized',
       'unauthorized-version' in run([good, pod('coding-agent', 'artifactory.kestrel.mil/platform/coding-agent:0.1', A)], 'mt2-prod')[1])
expect('a third-party product at another version is unauthorized',
       run([pod('confluence', 'artifactory.kestrel.mil/dockerhub/atlassian/confluence:10.2.21', A)], 'plat-prod')[1] >= {'unauthorized-version'})
expect('every drift finding carries its route', all(f['route'] for f in d.drift(run([], 'mt2-prod')[0], 'mt2-prod', RECORDS)))
expect('the configuration passes its check', d.check() == [])

BROKEN = {
    'an alias to a record that does not exist': lambda c: c['aliases'].update({'x': 'no-such-record'}),
    'a production cluster left out': lambda c: c['targets'].remove('ml-prod'),
    'a first-party record listed as third-party': lambda c: c['third_party'].update({'coding-agent': ['plat-prod']}),
    'unauthorized versions not routed to incident handling': lambda c: c['routes'].update({'unauthorized-version': 'the owning team'}),
}
for name, edit in BROKEN.items():
    c = copy.deepcopy(d.CFG)
    edit(c)
    expect(f'rejected: {name}', d.check(c) != [])

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every deployment inventory case passed')
