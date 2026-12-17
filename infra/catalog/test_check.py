"""Prove check.py rejects a broken discovery scope, and reconcile.py finds each kind of
broken sweep result. DA-1.1.1.

Each check case edits a copy of stores.yaml or labels.yaml. Each reconcile case edits
one record of the sample sweep. Every case must fail for its own reason.
Run from the repository root: python infra/catalog/test_check.py
"""
import copy, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = {'stores': open(os.path.join(HERE, 'stores.yaml'), encoding='utf-8').read(),
        'labels': open(os.path.join(HERE, 'labels.yaml'), encoding='utf-8').read()}
SAMPLE = json.load(open(os.path.join(HERE, 'fixtures', 'sweep-sample.json'), encoding='utf-8'))
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CHECK = {
    'a label set missing a CCSD row': ('labels', "  16: { categories: [Controlled Technical Information], dissemination: FEDCON }\n", '', 'CCSD Section 2 does not, or lacks them'),
    'a row with no CUI category': ('labels', '  6: { categories: [Operations Security], dissemination: NOFORN }', '  6: { categories: [], dissemination: NOFORN }', 'names no CUI category'),
    'a dissemination control the label set lacks': ('labels', '  15: { categories: [General Privacy], dissemination: FEDCON }', '  15: { categories: [General Privacy], dissemination: PUBLIC }', 'not a control the label set allows'),
    'a row no store holds': ('stores', '    rows: [13]\n', '    rows: [12]\n', 'no store in the register holds it'),
    'a store holding a row the CCSD lacks': ('stores', '    rows: [9]\n', '    rows: [9, 19]\n', 'that CCSD Section 2 does not list'),
    'a content store with no connector': ('stores', '    connector: Postgres\n    endpoint: psql-kestrel-dtrack', '    endpoint: psql-kestrel-dtrack', 'names its OpenMetadata connector'),
    'a content store that can write': ('stores', '    identity: { principal: kestrel_catalog_scan, access: read, grant: pg_read_all_data }\n    status: in-place\n  - id: confluence-database',
                                       '    identity: { principal: kestrel_catalog_scan, access: write, grant: pg_write_all_data }\n    status: in-place\n  - id: confluence-database', 'read-only identity'),
    'a zone missing from the scope': ('stores', '  - id: kestrel-ml-training\n', '  - id: kestrel-ml-training-old\n', 'a data lake zone missing'),
    'a zone read by a writer': ('stores', '    identity: { principal: catalog-scan, access: read }\n    status: in-place\n  - id: kestrel-shared-reports',
                                '    identity: { principal: data-team, access: read }\n    status: in-place\n  - id: kestrel-shared-reports', 'admits with read access'),
    'a keyed store missing': ('stores', '  - id: aci-agent-tools\n', '  - id: agent-tools\n', 'missing from the discovery scope'),
    'a store narrower than its key': ('stores', '    rows: [11, 14]\n', '    rows: [11]\n', 'which the store does not list'),
    'a planned store with no phase': ('stores', '    status: planned\n    phase: 3\n    note: Built with the mission-planning agent', '    status: planned\n    note: Built with the mission-planning agent', 'names its phase'),
    'labeling before tuning': ('stores', '    rows: [10]\n', '    rows: [10]\n    mode: labeling\n', 'before anyone recorded its tuning'),
    'an exclusion covering nothing': ('stores', '    covered_by: The security-monitoring store, which holds the same records\n', '', 'what covers it'),
}
# Each case is (record index, field changes, a phrase the finding must contain).
RECONCILE = {
    'an unregistered store': (4, {'store': 'gitlab-ci-cache'}, 'not in the discovery scope'),
    'a type with no CCSD row': (5, {'info_type': 19}, 'has no CCSD Section 2 row'),
    'a row outside the store': (3, {'info_type': 1, 'labels.kestrel-info-type': '1'}, 'outside the rows the store may hold'),
    'a missing required label': (0, {'labels.kestrel-owner': None}, 'missing the kestrel-owner label'),
    'a value the label set lacks': (1, {'labels.kestrel-dissemination': 'PUBLIC'}, 'does not allow'),
    'a label the classifier disputes': (1, {'labels.kestrel-info-type': '3'}, 'the classifier found row 2'),
    "another vendor's data in a zone": (0, {'labels.kestrel-vendor': 'Payload Vendor B'}, "in Payload Vendor A's zone"),
    'a release outside the released row': (0, {'labels.kestrel-dissemination': 'REL TO USA, GBR'}, 'outside a released row'),
}


def edit(record, changes):
    r = copy.deepcopy(record)
    for k, v in changes.items():
        if k.startswith('labels.'):
            key = k.split('.', 1)[1]
            if v is None:
                r['labels'].pop(key, None)
            else:
                r['labels'][key] = v
        else:
            r[k] = v
    return r


failed = []
with tempfile.TemporaryDirectory() as tmp:
    files = {k: os.path.join(tmp, f'{k}.yaml') for k in ORIG}
    for name, (which, old, new, expect) in CHECK.items():
        assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
        for k, path in files.items():
            with open(path, 'w', encoding='utf-8') as f:
                f.write(ORIG[k].replace(old, new) if k == which else ORIG[k])
        env = dict(os.environ, CATALOG_LABELS=files['labels'])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), files['stores']], capture_output=True, text=True, env=env)
        ok = r.returncode != 0 and expect in r.stdout
        failed += [] if ok else [name]
        print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
    sweep = os.path.join(tmp, 'sweep.json')
    for name, (i, changes, expect) in RECONCILE.items():
        records = copy.deepcopy(SAMPLE)
        records[i] = edit(records[i], changes)
        with open(sweep, 'w', encoding='utf-8') as f:
            json.dump(records, f)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'reconcile.py'), sweep], capture_output=True, text=True)
        ok = r.returncode != 0 and expect in r.stdout
        failed += [] if ok else [name]
        print(f"{'found' if ok else 'MISSED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
r = subprocess.run([sys.executable, os.path.join(HERE, 'reconcile.py'), os.path.join(HERE, 'fixtures', 'sweep-sample.json')], capture_output=True, text=True)
if r.returncode:
    failed.append('the clean sample sweep')
    print('the clean sample sweep raised findings:\n' + r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases passed or failed for another reason')
print(f'{len(CHECK)} broken registers rejected and {len(RECONCILE)} broken sweep results found, each for its own reason')
