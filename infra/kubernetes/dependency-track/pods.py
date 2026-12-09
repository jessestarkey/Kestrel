"""Turn the rendered chart's Deployments into Pods, so Gator can test them against the
admission rules, which match Pods. AP-5.12.1.

Usage: python pods.py RENDERED OUTPUT
"""
import sys
import yaml

pods = []
for d in yaml.safe_load_all(open(sys.argv[1], encoding='utf-8')):
    if d and d['kind'] == 'Deployment':
        t = d['spec']['template']
        pods.append({'apiVersion': 'v1', 'kind': 'Pod',
                     'metadata': {'name': d['metadata']['name'], 'namespace': 'dependency-track', 'labels': t['metadata'].get('labels', {})},
                     'spec': t['spec']})
if len(pods) < 2:
    sys.exit(f'expected the API server and the UI, found {len(pods)} Deployments')
yaml.safe_dump_all(pods, open(sys.argv[2], 'w', encoding='utf-8'))
print(f'{len(pods)} pods')
