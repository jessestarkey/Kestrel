"""Check every credential the pipeline templates use against the register. AP-2.25.1 and AP-2.25.2.

The rules:
  (1) Every credential a template or a script it runs names, by a name with TOKEN,
      SECRET, PASSWORD, PASSPHRASE, CREDENTIAL, or a private or API key in it, is in
      credentials.yaml, and every registered credential is used by a template.
  (2) A GitLab ID token is declared under id_tokens with the registered audience, and every
      id_tokens entry in a template is registered.
  (3) A vault secret is read at run time through vault_secret.py, from the registered vault
      and secret, in every template that names it. The secret is in the secrets register,
      the runners the entry names hold a read grant on it, and no other runner does.
  (4) An exchanged token is obtained in the job from the credential it names, the job
      token is GitLab's own CI_JOB_TOKEN, and the workload identity is the webhook's
      projected token file.
  (5) No template sets a variable to a literal secret, such as a GitLab token, a JWT, or a
      private key.
  (6) The CI/CD variables GitLab may hold carry no credential and are neither masked nor
      hidden, since a masked variable is how a secret would be stored there.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/pipeline/check_credentials.py [root]
"""
import fnmatch, glob, os, re, sys
import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
INFRA = os.path.join(ROOT, 'infra')
CRED = re.compile(r'(?i)token|secret|password|passphrase|credential|api_key|private_key')
LITERAL = re.compile(r'glpat-|gldt-|glrt-|-----BEGIN|eyJ[A-Za-z0-9_-]{10,}\.|^[A-Za-z0-9+/=_-]{40,}$')
VAULT_READ = re.compile(r'(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)="?\$\(python3(?:\.\d+)?\s+\S*vault_secret\.py\s+(\S+)\s+"?([^")\s]+)"?\)')
REF = re.compile(r'\$\{?([A-Za-z_][A-Za-z0-9_]*)')
ENV_READ = re.compile(r"""(?:environ|env)(?:\.get\(|\[)['"]([A-Z][A-Z0-9_]*)['"]""")


class Loader(yaml.SafeLoader):
    """Reads GitLab CI YAML, whose !reference tag the safe loader does not know."""


Loader.add_constructor('!reference', lambda loader, node: loader.construct_sequence(node))


def load(*p):
    return yaml.safe_load(open(os.path.join(INFRA, *p), encoding='utf-8'))


def walk(node, path=()):
    """Every (path, value) leaf, so id_tokens and variables can be found at any depth."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, path + (str(k),))
    elif isinstance(node, list):
        for v in node:
            yield from walk(v, path)
    else:
        yield path, node


reg = load('pipeline', 'credentials.yaml')
creds = {c['name']: c for c in reg['credentials']}
secrets = load('identity', 'secrets.yaml')['secrets']
work = load('identity', 'workloads.yaml')['identities']
errors = []
used = {}

for path in sorted(glob.glob(os.path.join(INFRA, 'pipeline', 'templates', '*.gitlab-ci.yml'))):
    name = os.path.basename(path)
    text = open(path, encoding='utf-8').read()
    body = '\n'.join(line for line in text.splitlines() if not line.lstrip().startswith('#'))
    doc = yaml.load(body, Loader=Loader) or {}
    named = {m for m in REF.findall(body) if CRED.search(m)}
    id_tokens = {}
    for job in doc.values():
        if isinstance(job, dict):
            for k, v in (job.get('id_tokens') or {}).items():
                id_tokens[k] = (v or {}).get('aud')
    named |= set(id_tokens)
    # A script the job runs names the credentials it reads from the environment, so the
    # job must supply them.
    for script in set(re.findall(r'scripts/([a-z_]+\.py)', body)):
        sp = os.path.join(INFRA, 'pipeline', 'scripts', script)
        if os.path.exists(sp):
            named |= {m for m in ENV_READ.findall(open(sp, encoding='utf-8').read()) if CRED.search(m)}
    reads = {m[0]: (m[1], m[2]) for m in VAULT_READ.findall(body)}
    named |= {n for n in reads if CRED.search(n)}
    # (5) Literal secrets.
    for p, v in walk(doc):
        if 'variables' in p and isinstance(v, str) and LITERAL.search(v):
            errors.append(f'{name}: {p[-1]} is set to what looks like a literal secret')
    # (1) to (4).
    for n in sorted(named):
        c = creds.get(n)
        if not c:
            errors.append(f'{name}: names {n}, a credential the register does not list')
            continue
        used.setdefault(n, []).append(name)
        m = c['mechanism']
        if m == 'gitlab-id-token':
            if n not in id_tokens:
                errors.append(f'{name}: uses {n} without declaring it under id_tokens')
            elif id_tokens[n] != c.get('audience'):
                errors.append(f"{name}: {n}'s audience is {id_tokens[n]}, not the registered {c.get('audience')}")
        elif m == 'vault-secret':
            if n not in reads:
                errors.append(f'{name}: uses {n} without reading it from Key Vault through vault_secret.py in the job')
            else:
                vault, secret = reads[n]
                secret = re.sub(r'\$\{[^}]*\}|\$[A-Za-z_]+', '*', secret)
                if vault != c['vault'] or secret != c['secret']:
                    errors.append(f"{name}: reads {n} from {vault} {secret}, not the registered {c['vault']} {c['secret']}")
        elif m == 'exchanged':
            # Every place the job obtains it, each within its own script step.
            steps = [body[m.end():].split('\n    - ', 1)[0] for m in re.finditer(rf'{n}=\$\(', body)]
            if not steps or not all(re.search(rf'\${{?{c.get("from")}\b', s) for s in steps):
                errors.append(f"{name}: {n} must be obtained in the job from {c.get('from')}")
        elif m == 'job-token' and n != 'CI_JOB_TOKEN':
            errors.append(f'{n}: only GitLab\'s CI_JOB_TOKEN is a job token')
        elif m == 'workload-identity' and n != 'AZURE_FEDERATED_TOKEN_FILE':
            errors.append(f'{n}: the workload identity is the projected token file, AZURE_FEDERATED_TOKEN_FILE')
        elif m not in ('job-token', 'workload-identity'):
            errors.append(f'{n}: {m} is not a way a KESTREL job may hold a credential')
    for k, aud in id_tokens.items():
        if k in creds and creds[k]['mechanism'] != 'gitlab-id-token':
            errors.append(f'{name}: declares {k} as an ID token, but the register says {creds[k]["mechanism"]}')

for n in sorted(set(creds) - set(used)):
    errors.append(f'{n}: registered, but no template uses it')

# (3) The secrets register and the grants.
for c in creds.values():
    if c['mechanism'] != 'vault-secret':
        continue
    spoke = c['vault'].replace('kv-kestrel-', '', 1)
    matched = [s['name'] for s in secrets if s['vault'] == spoke and fnmatch.fnmatch(s['name'], c['secret'])]
    if not matched:
        errors.append(f"{c['name']}: {c['secret']} is not in {spoke}'s vault in the secrets register")
    want = {'runner-' + r for r in c.get('runners', [])}
    for w in work:
        if not w['name'].startswith('runner-'):
            continue
        held = {g['name'] for g in w.get('vault_grants', []) if g['kind'] == 'secret' and g['spoke'] == spoke}
        for s in matched:
            if w['name'] in want and s not in held:
                errors.append(f"{w['name']}: runs jobs that read {s}, but holds no grant on it")
            if w['name'] not in want and s in held:
                errors.append(f"{w['name']}: holds a grant on {s}, which the register gives only to {sorted(want)}")

# (6) The CI/CD variables.
for v in reg.get('ci_variables', []):
    if CRED.search(v['key']) or v['key'] in creds:
        errors.append(f"ci_variables: {v['key']} is a credential, which belongs in Key Vault or a federated token")
    if v.get('masked') or v.get('hidden'):
        errors.append(f"ci_variables: {v['key']} is masked or hidden, which only a secret needs")
    if v.get('level') not in ('instance', 'group', 'project') or v.get('type') not in ('env_var', 'file') or not v.get('holds'):
        errors.append(f"ci_variables: {v['key']} needs its level, type, and what it holds")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
by = {}
for c in creds.values():
    by[c['mechanism']] = by.get(c['mechanism'], 0) + 1
print(f"{len(creds)} pipeline credentials, " + ', '.join(f'{v} {k}' for k, v in sorted(by.items())) +
      f", each used where registered, with {len(reg.get('ci_variables', []))} CI/CD variable and no credential in any")
