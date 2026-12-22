"""Prove the Assets export reaches security operations correctly. DI-1.4.2.

Two parts. First, assets_export.py flattens a notional Assets export, drops a retired
record, and writes Enterprise Security's lookup with each asset's team and priority.
Second, check_operations.py rejects broken copies of the operations register.
Run from the repository root: python infra/inventory/test_assets_export.py
"""
import csv, io, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import assets_export as ax  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


def obj(label, **attrs):
    return {'label': label, 'attributes': [{'objectTypeAttribute': {'name': k}, 'objectAttributeValues': [{'value': v}]} for k, v in attrs.items()]}


tags = {'owner-team': 'Identity', 'segment': 'dc-tier0', 'environment': 'prod', 'classification': 'CUI',
        'mission-criticality': 'mission-critical', 'recovery-objective': '4h', 'exposure': 'internal', 'end-of-support': '2032-05-31'}
export = {'objectEntries': [
    obj('dc-adds-01.kestrel.mil', **{'Name': 'dc-adds-01.kestrel.mil', 'IP Address': '10.10.8.11', 'Asset Type': 'domain-controller', **tags}),
    obj('kv-kestrel-mt1-devtest', **{'Name': 'kv-kestrel-mt1-devtest', 'Resource ID': '/subscriptions/x/resourcegroups/rg/providers/microsoft.keyvault/vaults/kv-kestrel-mt1-devtest',
                                     'Subscription': 'mt1-devtest', **dict(tags, **{'owner-team': 'Mission Team 1', 'environment': 'devtest', 'mission-criticality': 'administrative'})}),
    obj('dc-old-01.kestrel.mil', **{'Name': 'dc-old-01.kestrel.mil', 'Status': 'retired', **tags}),
]}
rows = ax.flatten(export)
expect('a retired record is kept with its status, as reconcile.py reads it', len(rows) == 3 and rows[2]['status'] == 'retired' and rows[0]['status'] == 'in service')
expect('each row carries the required tags under their own names', rows[0]['owner-team'] == 'Identity' and rows[0]['mission-criticality'] == 'mission-critical')
expect('the identifying attributes are kept', rows[0]['ip'] == '10.10.8.11' and rows[0]['asset_type'] == 'domain-controller' and rows[1]['subscription'] == 'mt1-devtest')
es = list(csv.DictReader(io.StringIO(ax.es_lookup(rows))))
expect('the lookup leaves out the retired record', len(es) == 2)
expect('the lookup has the fields Enterprise Security reads', list(es[0].keys()) == ax.ES_FIELDS)
expect('a mission-critical host is critical priority under its owning team', es[0]['priority'] == 'critical' and es[0]['bunit'] == 'Identity' and es[0]['dns'] == 'dc-adds-01.kestrel.mil')
expect('an administrative cloud resource is low priority, with no DNS name', es[1]['priority'] == 'low' and es[1]['dns'] == '' and es[1]['nt_host'] == 'kv-kestrel-mt1-devtest')
expect('the category carries segment, environment, exposure, and criticality', es[0]['category'] == 'dc-tier0|prod|exposure-internal|mission-critical|domain-controller')
# RS-2.4.2. An asset with no rating is scored as mission-essential, never lowest.
unrated = list(csv.DictReader(io.StringIO(ax.es_lookup(ax.flatten({'objectEntries': [
    obj('dc-new-01.kestrel.mil', **{'Name': 'dc-new-01.kestrel.mil', **dict(tags, **{'mission-criticality': ''})})]})))))
expect('an unrated asset takes high priority and is marked unrated', unrated[0]['priority'] == 'high' and 'unrated' in unrated[0]['category'].split('|'))

# check_operations.py against broken registers.
REG = os.path.join(HERE, 'operations.yaml')
CASES = {
    'no incident response workflow': ('  - id: incident-response\n', '  - id: incident-handling\n'),
    'a workflow reading a tag the schema lacks': ('    reads: [exposure, mission-criticality]\n', '    reads: [exposure, data-owner]\n'),
    'a workflow naming a file that does not exist': ('    built_in: infra/vpmp/tiers.yaml\n', '    built_in: infra/vpmp/tiering.yaml\n'),
    'a workflow claiming a tag its file never uses': ('    reads: [owner-team, segment, environment, exposure]\n', '    reads: [owner-team, segment, environment, exposure, end-of-support]\n'),
    'SOC alerts without the owning team': ('    reads: [owner-team, segment, environment, exposure, mission-criticality]\n', '    reads: [segment, environment, exposure, mission-criticality]\n'),
}
check = lambda p: subprocess.run([sys.executable, os.path.join(HERE, 'check_operations.py'), p], capture_output=True, text=True)
expect('the committed register passes', check(REG).returncode == 0)
text = open(REG, encoding='utf-8').read()
with tempfile.TemporaryDirectory() as tmp:
    for name, (old, new) in CASES.items():
        assert text.count(old) == 1, f'{name}: the case no longer matches the register'
        p = os.path.join(tmp, 'operations.yaml')
        open(p, 'w', encoding='utf-8').write(text.replace(old, new))
        expect(f'rejected: {name}', check(p).returncode != 0)

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'the export held and {len(CASES)} broken registers were rejected')
