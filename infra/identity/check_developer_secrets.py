"""Check the developer workflow that keeps secrets out of code. ID-3.6.3.

The rules, from the SADD's ID-3.6 design and AMP Section 9:
  (1) The ignore baseline every repository carries keeps environment files, private
      keys, keystores, local variable files, and cloud and cluster sign-in caches from
      being staged, and keeps the example environment file.
  (2) Every container in KESTREL's Kubernetes manifests takes a secret only from a file
      the vault's secret store mounts, or from a Kubernetes secret the store syncs. No
      environment variable named like a credential holds a literal value, apart from the
      path of a mounted file.
  (3) The pre-commit hook is the Gitleaks hook AP-2.4.3 sets, and the AMP points to both
      files and says people hold no secret-reading vault role, as the Key Vault role
      separation policy requires.

Run from the repository root: python infra/identity/check_developer_secrets.py [manifests-dir] [gitignore-baseline]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 2
manifests = args[0] or os.path.join(INFRA, 'kubernetes')
baseline = args[1] or os.path.join(INFRA, 'gitlab', 'secret-detection', 'gitignore-baseline')
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
hook = open(os.path.join(INFRA, 'gitlab', 'secret-detection', 'pre-commit-config.yaml'), encoding='utf-8').read()
policy = json.load(open(os.path.join(INFRA, 'policy', 'azure', 'definitions', 'kestrel-keyvault-role-separation.json'), encoding='utf-8'))
errors = []

# (1) The ignore baseline.
REQUIRED = ['.env', '.env.*', '!.env.example', '*.pem', '*.key', '*.pfx', '*.p12', '*.tfvars.local', 'kubeconfig', '.azure/', '.netrc', 'id_rsa*', 'id_ed25519*']
lines = {l.strip() for l in open(baseline, encoding='utf-8') if l.strip() and not l.startswith('#')}
for p in REQUIRED:
    if p not in lines:
        errors.append(f'the ignore baseline must carry {p}')

# (2) Manifests.
CRED = re.compile(r'(PASSWORD|PASSWD|TOKEN|SECRET|API_?KEY|PRIVATE_KEY|CONNECTION_STRING|CLIENT_SECRET)', re.I)


def containers(doc):
    spec = (doc or {}).get('spec') or {}
    for path in (['template', 'spec'], ['jobTemplate', 'spec', 'template', 'spec'], []):
        s = spec
        for k in path:
            s = (s or {}).get(k) or {}
        for c in (s.get('containers') or []) + (s.get('initContainers') or []):
            yield c


count = 0
for path in sorted(glob.glob(os.path.join(manifests, '**', '*.yaml'), recursive=True)):
    try:
        docs = list(yaml.safe_load_all(open(path, encoding='utf-8')))
    except yaml.YAMLError:
        continue
    for doc in docs:
        if not isinstance(doc, dict):
            continue
        for c in containers(doc):
            for e in c.get('env') or []:
                count += 1
                if not CRED.search(e.get('name', '')) or 'valueFrom' in e:
                    continue
                v = str(e.get('value', ''))
                if not v.startswith('/mnt/secrets/'):
                    errors.append(f"{os.path.relpath(path, ROOT)}: {c.get('name')} sets {e['name']} to a literal value")

# (3) The hook and the AMP.
if 'gitleaks git --pre-commit' not in hook or '--staged' not in hook:
    errors.append('the pre-commit hook must run Gitleaks on the staged change')
if 'ServicePrincipal' not in json.dumps(policy['properties']['policyRule']):
    errors.append('the Key Vault role separation policy no longer keeps secret reading to workloads')
sec = amp.split('## 9. Developer Secrets Workflow', 1)[-1].split('\n## ', 1)[0]
for need in ('gitignore-baseline', 'pre-commit-config.yaml', 'no role that reads a vault secret'):
    if need not in sec:
        errors.append(f'AMP Section 9 must name {need!r}')

if errors:
    sys.exit('\n'.join(errors))
print(f'{len(REQUIRED)} ignore rules held, {count} container variables free of literal credentials, and the hook and AMP agree')
