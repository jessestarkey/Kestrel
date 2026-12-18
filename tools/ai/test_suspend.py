"""Prove suspend.py names what a suspension reaches, and refuses what it should.

Run from the repository root: python tools/ai/test_suspend.py
"""
import copy, json, os, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import suspend  # noqa: E402

CAT = yaml.safe_load(open(os.path.join(HERE, 'catalog.yaml'), encoding='utf-8'))
USES = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
CVE = 'a confirmed critical or high CVE'
failed = []


def expect(label, ok):
    print(f"{'passed' if ok else 'FAILED'}: {label}")
    failed.extend([] if ok else [label])


text, models, cases, versions = suspend.worksheet(CAT, USES, 'onnxruntime', CVE)
expect('it names every model the catalog says relies on the entry', models == sorted(next(e for e in CAT['entries'] if e['id'] == 'onnxruntime')['used_by']))
want = sorted(u['id'] for u in USES['use_cases'] if u.get('status') != 'retired' and set(u.get('models') or []) & set(models))
expect('it names every current use case on those models', sorted(cases) == want)
expect('it gives the enforcement step for the entry\'s category', CAT['suspension']['enforcement']['library'] in text)
expect('it says the AI-BOMs were not searched when none are given', 'Not checked' in text)
try:
    suspend.worksheet(CAT, USES, 'onnxruntime', 'it is slow')
    expect('it refuses grounds the procedure does not list', False)
except ValueError:
    expect('it refuses grounds the procedure does not list', True)
try:
    suspend.worksheet(CAT, USES, 'no-such-entry', CVE)
    expect('it refuses an entry the catalog does not hold', False)
except ValueError:
    expect('it refuses an entry the catalog does not hold', True)
with tempfile.TemporaryDirectory() as tmp:
    bom = {'metadata': {'component': {'name': 'cloud-detection', 'version': '3', 'hashes': [{'content': 'a' * 64}]}},
           'components': [{'name': 'onnxruntime', 'version': '1.20.1', 'type': 'library'}]}
    json.dump(bom, open(os.path.join(tmp, 'cloud-detection-3.cdx.json'), 'w', encoding='utf-8'))
    other = copy.deepcopy(bom)
    other['components'] = [{'name': 'torch', 'version': '2.5.1', 'type': 'library'}]
    other['metadata']['component']['name'] = 'person-detection'
    json.dump(other, open(os.path.join(tmp, 'person-detection-1.cdx.json'), 'w', encoding='utf-8'))
    text, _, _, versions = suspend.worksheet(CAT, USES, 'onnxruntime', CVE, tmp)
    expect('it finds the model version whose AI-BOM names the entry, and only that one',
           len(versions) == 1 and versions[0].startswith('cloud-detection 3'))
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print('All 7 cases behaved as expected')
