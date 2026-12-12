"""Prove register_release.py refuses the releases it should, and fields the rest.

Run from the repository root: python infra/pipeline/scripts/test_register_release.py
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
from register_release import decide  # noqa: E402

apps = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))['applications']
DIGEST = 'artifactory.kestrel.mil/ml/cloud-detection@sha256:' + 'a' * 64
RELEASE = {'version': '1.0.0', 'environment': 'ML Prod', 'endpoints': 'cloud-detection.ml-prod.kestrel.mil',
           'repository': 'https://gitlab.kestrel.mil/ml/cloud-detection', 'commit': 'b' * 40, 'image': DIGEST}
TODAY = dt.date(2028, 1, 11)

REFUSED = {
    'no record': (None, RELEASE),
    'a third-party product': (apps['confluence'], RELEASE),
    'a proposed record': ({**apps['cloud-detection'], 'lifecycle': 'proposed'}, RELEASE),
    'a retired record': ({**apps['cloud-detection'], 'lifecycle': 'retired'}, RELEASE),
    'an image by tag': (apps['cloud-detection'], {**RELEASE, 'image': 'artifactory.kestrel.mil/ml/cloud-detection:1.0.0'}),
    'an image outside Artifactory': (apps['cloud-detection'], {**RELEASE, 'image': 'ghcr.io/x/y@sha256:' + 'a' * 64}),
    'no endpoints': (apps['cloud-detection'], {**RELEASE, 'endpoints': ''}),
}

failed = []
for name, (rec, rel) in REFUSED.items():
    try:
        decide(rec, rel, TODAY)
        failed.append(name)
        print(f'ACCEPTED: {name}')
    except ValueError:
        print(f'refused: {name}')
out = decide(apps['cloud-detection'], RELEASE, TODAY)
if out['lifecycle'] != 'fielded' or out['fielded'] != '2028-01-11' or out['image'] != DIGEST:
    failed.append('a valid release')
for k in ('owner', 'mission_criticality', 'classification'):
    if k in out:
        failed.append(f'a release that writes {k}')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(REFUSED)} bad releases refused, and a valid release is fielded without touching owner, mission criticality, or classification')
