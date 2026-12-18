"""Prove the decommissioning check and the residue check work. DI-2.3.1 and DI-2.3.2.

First, decommission.py finds a vault the rule base still names, passes a name nothing
holds, and flags an inventory record not yet marked retired. Second,
check_decommissioning.py rejects broken copies of both registers.
Run from the repository root: python infra/inventory/test_check_decommissioning.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import decommission as dm  # noqa: E402
import yaml  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


DEC = os.path.join(HERE, 'decommissioning.yaml')
ORP = os.path.join(HERE, 'orphans.yaml')
reg = yaml.safe_load(open(DEC, encoding='utf-8'))
left = dm.residue(['kv-kestrel-mt1-prod'], reg, ROOT)
expect('a vault still in the rule base is residue', any(f == 'infra/network/rulebase.yaml' for f, _, _ in left))
expect('a name nothing holds leaves no residue', dm.residue(['vm-notional-retired-07'], reg, ROOT) == [])
expect('a longer name that contains the asset name is not residue', dm.residue(['kv-kestrel-mt1'], reg, ROOT) == [])
rows = [{'id': '/x/vm-a', 'name': 'vm-a', 'status': 'in service'}, {'id': '/x/vm-b', 'name': 'vm-b', 'status': 'retired'}]
expect('an inventory record still in service is flagged', [r['name'] for r in dm.in_inventory(['vm-a'], rows)] == ['vm-a'])
expect('a retired inventory record is not', dm.in_inventory(['vm-b'], rows) == [])
with tempfile.TemporaryDirectory() as tmp:
    inv = os.path.join(tmp, 'inventory.json')
    json.dump(rows, open(inv, 'w', encoding='utf-8'))
    expect('the command fails while anything is left', dm.main(['vm-a', '--inventory', inv]) == 1)
    expect('the command passes once nothing is left', dm.main(['vm-b', '--inventory', inv]) == 0)

# (file, old, new)
CASES = {
    'a media type no component retires': (DEC, '    media: [key-loader]\n', '    media: []\n'),
    'a media type the procedure does not know': (DEC, '    media: [hsm]\n', '    media: [hsm, tape]\n'),
    'a component with no proof': (DEC, "    proof: The module's reported zeroized state, and the certificate of destruction\n", "    proof: ''\n"),
    'a key retention apart from the vault module': (DEC, '    key_retention_days: 90', '    key_retention_days: 7'),
    'a register that does not exist': (DEC, '    registers: [infra/backup/jobs.yaml]', '    registers: [infra/backup/backup-jobs.yaml]'),
    'a record with no residue check': (DEC, ', sanitization certificate, residue check, approver]', ', sanitization certificate, approver]'),
    'a claim window as long as the idle window': (ORP, 'claim_days: 14', 'claim_days: 60'),
    'a claim that never lapses': (ORP, 'claim_max_days: 180', 'claim_max_days: 3650'),
    'storage exempt from idleness': (ORP, '  - microsoft.network/routetables\n', '  - microsoft.network/routetables\n  - microsoft.storage/storageaccounts\n'),
    'a result file no source reads': (ORP, '  result_file: /var/log/kestrel/orphaned-resources.json', '  result_file: /var/log/kestrel/orphans.json'),
    'an idle window apart from the CMP': (ORP, 'idle_days: 60', 'idle_days: 45'),
}
check = os.path.join(HERE, 'check_decommissioning.py')
r = subprocess.run([sys.executable, check], capture_output=True, text=True)
expect('the committed registers pass', r.returncode == 0)
texts = {p: open(p, encoding='utf-8').read() for p in (DEC, ORP)}
with tempfile.TemporaryDirectory() as tmp:
    for name, (path, old, new) in CASES.items():
        assert texts[path].count(old) == 1, f'{name}: the case no longer matches the register'
        copies = {}
        for p, t in texts.items():
            copies[p] = os.path.join(tmp, os.path.basename(p))
            open(copies[p], 'w', encoding='utf-8').write(t.replace(old, new) if p == path else t)
        r = subprocess.run([sys.executable, check, copies[DEC], copies[ORP]], capture_output=True, text=True)
        expect(f'rejected: {name}', r.returncode != 0)

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'the residue check held and {len(CASES)} broken registers were rejected')
