"""Write the policy's copy of the storage estate. DA-1.2.3 and DA-1.2.6.

The bucket conformance test and the flow policy in infra/policy/abac read
infra/policy/abac/estate/data.json as data.estate. It joins four registers: each zone's
bucket grants from infra/storage/baselines.yaml, each principal's subject attributes and
each zone's representative records from enforcement.yaml, each store's CCSD rows from
infra/catalog/stores.yaml, and the flows and aggregation rules from separation.yaml.
Every record takes its row's CUI category and dissemination control from labels.yaml,
so the test asks the policy about the same labels ingest writes.

Run from the repository root: python infra/access/render_estate.py [--check]
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'infra', 'policy', 'abac', 'estate', 'data.json')
# A row whose default control is REL TO names its nations on each record. The test's
# records name one partner nation. NOTIONAL.
REL_TO = 'REL TO USA, GBR'


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def record(z, row, labels):
    r = labels['rows'][row]
    control = REL_TO if r['dissemination'] == 'REL TO' else r['dissemination']
    return {'kestrel-info-type': str(row), 'kestrel-cui-category': r['categories'][0], 'kestrel-dissemination': control,
            'kestrel-owner': z['owner'], 'kestrel-vendor': z['vendor'], 'kestrel-provenance': 'verified'}


def build(enf=None, sep=None, base=None, stores=None, labels=None):
    enf = enf or load('infra', 'access', 'enforcement.yaml')
    sep = sep or load('infra', 'access', 'separation.yaml')
    base = base or load('infra', 'storage', 'baselines.yaml')
    stores = stores or load('infra', 'catalog', 'stores.yaml')
    labels = labels or load('infra', 'catalog', 'labels.yaml')
    principals = {}
    for pid, subj in enf['principals'].items():
        actions = {**enf['access_actions'], **(subj.get('actions') or {})}
        principals[pid] = {'subject': {k: v for k, v in subj.items() if k != 'actions'}, 'actions': actions}
    rows = {s['id']: [str(r) for r in s['rows']] for s in stores['stores']}
    zones = {}
    for z in base['on_premises_storage']['zones']:
        bucket = z['bucket']
        recs = [{'prefix': p['prefix'], 'labels': record(p, row, labels)}
                for p in enf['zones'].get(bucket, []) for row in p['rows']]
        zones[bucket] = {
            'segment': z['segment'],
            'vendor': z.get('vendor', 'none'),
            'rows': rows.get(bucket, []),
            'grants': [{'principal': g['principal'], 'access': g['access'], 'prefix': g.get('prefix', '')} for g in z['grants']],
            'records': recs,
            # The prefix each owning team publishes under, for report publication.
            'team_prefixes': {p['owner']: p['prefix'] for p in enf['zones'].get(bucket, []) if p['prefix']},
        }
    flows = [{**f, 'rows': [str(r) for r in f['rows']]} for f in sep['flows']]
    return {'principals': principals, 'zones': zones, 'flows': flows, 'aggregation': sep['aggregation']}


if __name__ == '__main__':
    text = json.dumps(build(), indent=2, sort_keys=True) + '\n'
    if '--check' in sys.argv:
        if not os.path.exists(OUT) or open(OUT, encoding='utf-8').read() != text:
            sys.exit('infra/policy/abac/estate/data.json is out of date; run python infra/access/render_estate.py')
        print('the policy estate matches the storage baselines, the enforcement register, and separation.yaml')
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        print(f'wrote {os.path.relpath(OUT, ROOT)}')
