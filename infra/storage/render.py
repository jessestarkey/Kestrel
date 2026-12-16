"""Write each data lake zone's StorageGRID bucket policy from baselines.yaml. DI-3.3.3.

One file per zone in bucket-policies/, named for its bucket. Each grant becomes one
statement that admits its principal's group to the actions its access level allows, on
the whole bucket or on one prefix. Anything not granted is denied by StorageGRID's
default. With --check, the script fails if any file differs from what it would write.

Run from the repository root: python infra/storage/render.py [--check]
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'bucket-policies')


def policies(doc):
    store = doc['on_premises_storage']
    account = store['tenant_account']
    out = {}
    for zone in store['zones']:
        bucket = zone['bucket']
        statements = []
        for g in zone['grants']:
            p = store['principals'][g['principal']]
            prefix = g.get('prefix', '')
            actions = store['access'][g['access']]
            st = {
                'Sid': f"{g['principal']}-{g['access']}",
                'Effect': 'Allow',
                'Principal': {'SGWS': f"urn:sgws:identity::{account}:group/{p['group']}"},
                'Action': actions,
                'Resource': [f'arn:aws:s3:::{bucket}/{prefix}*'] + ([f'arn:aws:s3:::{bucket}'] if 's3:ListBucket' in actions else []),
            }
            if prefix and 's3:ListBucket' in actions:
                st['Condition'] = {'StringLike': {'s3:prefix': f'{prefix}*'}}
            statements.append(st)
        out[bucket] = {'Statement': statements}
    return out


def main(argv):
    doc = yaml.safe_load(open(os.path.join(HERE, 'baselines.yaml'), encoding='utf-8'))
    want = {f'{b}.json': json.dumps(p, indent=2) + '\n' for b, p in policies(doc).items()}
    if '--check' in argv:
        have = set(os.listdir(OUT)) if os.path.isdir(OUT) else set()
        stale = sorted((have ^ set(want)) | {n for n in set(want) & have
                                             if open(os.path.join(OUT, n), encoding='utf-8').read() != want[n]})
        if stale:
            print('bucket policies out of date, run python infra/storage/render.py: ' + ', '.join(stale))
            return 1
        print(f'{len(want)} bucket policies match baselines.yaml')
        return 0
    os.makedirs(OUT, exist_ok=True)
    for n in set(os.listdir(OUT)) - set(want):
        os.remove(os.path.join(OUT, n))
    for n, body in want.items():
        with open(os.path.join(OUT, n), 'w', encoding='utf-8', newline='\n') as f:
            f.write(body)
    print(f'wrote {len(want)} bucket policies')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
