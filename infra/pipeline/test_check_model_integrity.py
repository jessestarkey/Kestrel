"""Prove check_model_integrity.py passes the real register and rejects each broken copy.

The clock is read from tools/clock.json, and pin dates are built from it.
Run from the repository root: python infra/pipeline/test_check_model_integrity.py
"""
import copy, datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_model_integrity as cm  # noqa: E402

REAL = cm.load_all()
SOON = (REAL['clock'] + datetime.timedelta(days=30)).isoformat()


def reg(change):
    def f(d):
        change(d['reg'])
    return f


def text(key, old, new):
    def f(d):
        assert old in d[key], old
        d[key] = d[key].replace(old, new)
    return f


ext = lambda r: r['external_models'][0]  # noqa: E731
CASES = {
    'a catalog model with no integrity entry': (reg(lambda r: r['external_models'].clear()), '(1)'),
    'a model in both lists': (reg(lambda r: r['hosted_models'].append({**r['hosted_models'][0], 'catalog_id': 'torchvision-detection-checkpoint'})), 'exactly one'),
    'a model the catalog does not approve': (reg(lambda r: r['external_models'].append({**r['external_models'][0], 'catalog_id': 'detr-resnet50'})), 'not an approved model'),
    'a download from a mirror': (reg(lambda r: ext(r)['distribution'].update(url=ext(r)['distribution']['url'].replace('download.pytorch.org', 'mirror.example.org'))), 'approved host'),
    'a plain HTTP download': (reg(lambda r: ext(r)['distribution'].update(url=ext(r)['distribution']['url'].replace('https', 'http'))), 'approved host'),
    'a prefix the URL does not carry': (reg(lambda r: ext(r)['publisher_evidence'].update(value='0badc0de')), 'digest prefix'),
    'a prefix shorter than eight digits': (reg(lambda r: ext(r)['publisher_evidence'].update(value='dd69')), 'digest prefix'),
    'evidence with no verifier': (reg(lambda r: ext(r)['publisher_evidence'].update(kind='model card')), 'no verifier'),
    'a full digest the prefix does not begin': (reg(lambda r: ext(r).update(full_sha256='a' * 64)), 'prefix begins'),
    'automatic upgrades left on': (reg(lambda r: r['hosted_models'][0].update(version_upgrade_option='OnceNewDefaultVersionAvailable')), 'upgrades must be off'),
    'a version the selection did not approve': (reg(lambda r: r['hosted_models'][0].update(version='2024-08-06')), 'selection record approved'),
    'a plan rule allowing another version': (text('rego', '"version": "2024-11-20"', '"version": "2024-08-06"'), 'OPA plan rule allows'),
    'a plan rule without the upgrade rule': (text('rego', '"NoAutoUpgrade"', '"OnceCurrentVersionExpired"'), 'require NoAutoUpgrade'),
    'an intake that scans before checking origin': (text('tpl', '    - python3 infra/pipeline/scripts/model_provenance.py verify', '    - true #'), 'before it classifies'),
    'an intake that attests no provenance': (text('tpl', '--type "$MODEL_PROVENANCE_TYPE" --predicate', '--type "$MODEL_SCAN_TYPE" --predicate'), 'attest the provenance'),
    'a submit job without the base gate': (text('tpl', 'base_gate.py decide', 'base_gate.py skip'), 'base gate'),
    'an entry point that does not re-check the base': (text('entry', 'model_provenance.load_problems', 'model_provenance.skip'), 're-check the base'),
    'a promotion without the record digest': (text('tpl', '-a "kestrel.record-sha256=$RECORD" "$MODEL_REGISTRY/reference/$MODEL_NAME@$DIGEST"\n    - cosign attest',
                                                     '"$MODEL_REGISTRY/reference/$MODEL_NAME@$DIGEST"\n    - cosign attest'), 'kestrel.record-sha256'),
    'a promotion without intake': (text('tpl', 'model_intake.py admit checkpoint', 'true checkpoint'), 'model_intake.py admit'),
    'a record missing its approver': (text('ref_script', "'requested_by', 'approved_by',", "'requested_by',"), 'must hold approved_by'),
    'a package without its certification record': (reg(lambda r: r['offline_packages']['required_members'].remove('certification')), 'carries weights'),
    'a destination requiring an undefined signature': (reg(lambda r: r['offline_packages']['destinations'][0]['requires'].append('manifest.vendor.sig')), 'no signature defines'),
    'a spare with no pinned fleet key': (reg(lambda r: r['offline_packages'].update(pins=[p for p in r['offline_packages']['pins'] if p['destination'] != 'spare-aircraft'])), 'has no pin'),
    'a pin due within 60 days': (reg(lambda r: r['offline_packages']['pins'][0].update(rotate_by=SOON)), 'within 60 days'),
    'a pin with no approver': (reg(lambda r: r['offline_packages']['pins'][0].pop('approved_by')), 'no approver'),
    'a package job that lets a key travel inside': (text('tpl', '-name "*.pub"', '-name "*.key"'), '*.pub'),
}

failed = []
found = cm.check(REAL)
print(f"{'passed' if not found else 'FAILED'}: the real register {found if found else ''}")
failed += ['the real register'] if found else []
for label, (change, expect) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = cm.check(d)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
