"""Prove runtime_secrets.py raises each finding class, using the repository's own
SecretProviderClasses and secrets register as the clean case.

Run from the repository root: python infra/identity/test_runtime_secrets.py
"""
import copy, datetime as dt, glob, json, os, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import runtime_secrets as rs  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'secrets.yaml'), encoding='utf-8'))
SPCS = [d for f in glob.glob(os.path.join(INFRA, 'kubernetes', '**', '*.yaml'), recursive=True)
        for d in yaml.safe_load_all(open(f, encoding='utf-8')) if d and d.get('kind') == 'SecretProviderClass'
        and d['spec']['parameters'].get('keyvaultName') == 'kv-kestrel-plat-prod']
TODAY = dt.date(2028, 10, 1)
ROTATED = dt.datetime(2028, 8, 1, tzinfo=dt.timezone.utc)
VAULT = [{'name': s['name'], 'attributes': {'updated': int(ROTATED.timestamp())}} for s in REG['secrets'] if s['vault'] == 'plat-prod']
READS = [{'object': v['name'], 'last_read': '2028-09-20T10:00:00Z'} for v in VAULT]
POD = {'metadata': {'namespace': 'dependency-track', 'name': 'api-0'},
       'spec': {'containers': [{'name': 'api', 'env': [{'name': 'DB_USER', 'valueFrom': {'secretKeyRef': {'name': 'dtrack-db', 'key': 'username'}}},
                                                       {'name': 'LOG_LEVEL', 'value': 'INFO'}]}],
                'volumes': []}}
GATEWAY = {'metadata': {'namespace': 'aks-istio-ingress', 'name': 'gw-0'},
           'spec': {'containers': [{'name': 'istio-proxy'}], 'volumes': [{'name': 'tls', 'secret': {'secretName': 'dtrack-tls'}}]}}


def exp(pods=(POD, GATEWAY), spcs=SPCS, vault=VAULT, reads=READS):
    return {'pods': {'spoke': 'plat-prod', 'items': list(pods)}, 'spcs': {'items': spcs}, 'vault': {'items': vault}, 'reads': {'items': reads}}


def classes(e, trivy=()):
    return {f['class'] for f in rs.audit(e, REG, rs.issued_certificates(), list(trivy), TODAY, 30)}


failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


expect('the repository as built raises nothing', classes(exp()) == set())
literal = copy.deepcopy(POD)
literal['spec']['containers'][0]['env'].append({'name': 'JIRA_API_TOKEN', 'value': 'written-in-' + 'x' * 8})
expect('a secret written into a pod definition is literal-env', classes(exp([literal])) == {'literal-env'})
stray = copy.deepcopy(POD)
stray['spec']['volumes'].append({'name': 'creds', 'secret': {'secretName': 'hand-made-creds'}})
expect('a Kubernetes Secret nothing syncs is unvaulted-secret', classes(exp([stray])) == {'unvaulted-secret'})
expect('a vault secret the register omits is unissued', classes(exp(vault=VAULT + [{'name': 'mystery', 'attributes': {'updated': int(ROTATED.timestamp())}}],
                                                                  reads=READS + [{'object': 'mystery', 'last_read': '2028-09-30T00:00:00Z'}])) == {'unissued'})
expect('a mounted object the vault lacks is unmounted-object', 'unmounted-object' in classes(exp(vault=[v for v in VAULT if v['name'] != 'dtrack-kek'])))
expect('a secret unread since its rotation is idle', classes(exp(reads=[r for r in READS if r['object'] != 'dtrack-jira-token'])) == {'idle'})
recent = [dict(v, attributes={'updated': int(dt.datetime(2028, 9, 25, tzinfo=dt.timezone.utc).timestamp())}) for v in VAULT]
expect('a secret rotated inside the grace period is not yet idle', classes(exp(vault=recent, reads=[])) == set())
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, 'img.json')
    json.dump({'ArtifactName': 'artifactory.kestrel.mil/platform/x@sha256:' + 'a' * 64,
               'Results': [{'Target': '/app/config.ini', 'Secrets': [{'RuleID': 'generic-secret'}]}]}, open(p, 'w'))
    expect('a secret in an image layer is image-layer', classes(exp(), [p]) == {'image-layer'})

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every runtime secret audit case passed')
