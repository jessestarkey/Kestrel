"""Prove columns.py rejects a broken column register and finds each kind of sweep result.

Register cases write an edited copy of columns.yaml and expect the check to fail. Sweep
cases build an export from the register, break one column, and expect its finding.
Run from the repository root: python infra/catalog/test_columns.py
"""
import copy, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import columns  # noqa: E402

ORIG = open(os.path.join(HERE, 'columns.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a database store left out': ('  - store: confluence-database\n', '  - store: confluence-db\n'),
    'an engine without native labels that does not say why': ('    native: false\n    why: PostgreSQL has no', '    native: false\n    note: PostgreSQL has no'),
    'a column on a row the store may not hold': ('        frame_uri: { type: nvarchar(400), row: 2 }', '        frame_uri: { type: nvarchar(400), row: 9 }'),
    'an analyst note left in plaintext': ('        analyst_note: { type: nvarchar(4000), row: 3, content: free-text, encrypt: randomized }', '        analyst_note: { type: nvarchar(4000), row: 3, content: free-text }'),
    'a key column encrypted for no reason': ('        correction_id: { type: uniqueidentifier, row: 3 }', '        correction_id: { type: uniqueidentifier, row: 3, encrypt: randomized }'),
    'a deterministic text column without a BIN2 collation': ('content: location, encrypt: randomized }', 'content: location, encrypt: deterministic }'),
    'a column master key the register lacks': ('      master_key: { spoke: mt1-prod, name: ae-portal }', '      master_key: { spoke: mt1-prod, name: ae-reports }'),
    'a column master key in another team\'s spoke': ('      master_key: { spoke: mt1-prod, name: ae-portal }', '      master_key: { spoke: plat-prod, name: ae-portal }'),
    'no identity named to unwrap': ("      unwrap: The analyst portal's workload identity, with Key Vault Crypto User on that one key\n", ''),
    'an algorithm Always Encrypted does not accept': ('  algorithm: AEAD_AES_256_CBC_HMAC_SHA_256', '  algorithm: AES_256_GCM'),
}
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches columns.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'columns.py'), '--check', f.name], capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

# The sweep: a clean export first, then one broken column at a time.
reg = columns.load()
clean, tags = [], []
for db in reg['databases']:
    if not reg['engines'][db['engine']]['native']:
        continue
    for table, name, c in columns.columns(db):
        lab, info = columns.label(c['row'])
        clean.append({'store': db['store'], 'table': table, 'column': name, 'label': lab, 'information_type': info,
                      'encryption_type': 'RANDOMIZED' if c.get('encrypt') else None})
        tags.append({'store': db['store'], 'table': table, 'column': name, 'row': c['row']})
SWEEP = {
    'unlabeled': lambda e, t: e.pop(0),
    'mislabeled': lambda e, t: e[0].update(label='CUI//FEDCON'),
    'unregistered': lambda e, t: e.append({'store': 'portal-database', 'table': 'dbo.detections', 'column': 'operator_name', 'label': 'CUI//NOFORN', 'information_type': 'Row 2: General Intelligence'}),
    'catalog-disagrees': lambda e, t: t[0].update(row=7),
    'unencrypted': lambda e, t: next(x for x in e if x['column'] == 'analyst_note').update(encryption_type=None),
}
if columns.reconcile(reg, clean, tags):
    failed.append('a clean sweep')
    print('FOUND: a clean sweep raised findings')
for kind, breaker in SWEEP.items():
    e, t = copy.deepcopy(clean), copy.deepcopy(tags)
    breaker(e, t)
    found = {x['finding'] for x in columns.reconcile(reg, e, t)}
    ok = found == {kind}
    if not ok:
        failed.append(kind)
    print(f"{'found' if ok else 'MISSED'}: {kind}")
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'{len(CASES)} broken registers rejected and {len(SWEEP)} sweep findings raised, each for its own reason')
