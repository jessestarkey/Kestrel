"""Check KESTREL's directory service accounts. ID-3.2.1, ID-3.2.3, ID-3.2.4, and ID-3.2.5.

The rules, from the SADD's ID-3.2 design and AMP Section 4:
  (1) Every service account any file under infra/ names is in the non-person entity
      inventory, as a directory account or an application account, and nothing is listed
      twice. A canary account the deception register lists is left out, since no process
      uses it and the inventory would give it a request, an owner, and a rotation.
  (2) Each directory account has a Service Account Request, an owning team the directory
      has an OU for, a tier, a purpose, and only data center and alternate site sites.
      A gMSA's name starts gmsa-, and every other account's svc-.
  (3) A gMSA's password is readable only by a retrievers group built from one inventory
      host group that has hosts.
  (4) A certificate account uses the service-account profile, which authenticates clients
      and nothing else and renews on its own. The code that signs it in holds no password.
  (5) A secret account says why neither stronger kind works. Its password sits in a
      CyberArk safe of its own tier that the CPM manages, and it reaches the service by a
      known delivery. An OpenTofu variable carrying it is sensitive with no default.
  (6) Every consumer file exists and names its account, and no Ansible inventory or role
      default writes a password in as a literal value.
  (7) Every application account's token is in the secrets register.
  (8) The service_accounts role builds from this inventory, and the AMP names the request.

Run from the repository root: python infra/identity/check_service_accounts.py [workloads.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
reg_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'workloads.yaml')
sa = yaml.safe_load(open(reg_path, encoding='utf-8'))['service_accounts']
ad = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'roles', 'ad_structure', 'defaults', 'main.yml'), encoding='utf-8'))
hosts = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
pki = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'pki', 'certificate-profiles.yaml'), encoding='utf-8'))
renewal = yaml.safe_load(open(os.path.join(INFRA, 'crypto', 'pki', 'renewal.yaml'), encoding='utf-8'))
priv = yaml.safe_load(open(os.path.join(HERE, 'privileged.yaml'), encoding='utf-8'))
secrets = yaml.safe_load(open(os.path.join(HERE, 'secrets.yaml'), encoding='utf-8'))
role_defaults = open(os.path.join(INFRA, 'ansible', 'roles', 'service_accounts', 'defaults', 'main.yml'), encoding='utf-8').read()
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
canaries = {h['reference'] for h in yaml.safe_load(open(os.path.join(INFRA, 'deception', 'deception.yaml'), encoding='utf-8'))['honeytokens']
            if h['kind'] == 'directory-account'}
errors = []
NAME = re.compile(r'(?<![\w-])((?:svc|gmsa)-[a-z0-9]+(?:-[a-z0-9]+)*)')


def read(rel):
    path = os.path.join(ROOT, rel)
    return open(path, encoding='utf-8').read() if os.path.isfile(path) else None


def host_groups(node, out):
    for k, v in (node or {}).items():
        if k in ('hosts', 'vars'):
            continue
        if isinstance(v, dict):
            out[k] = len(v.get('hosts') or {}) + sum(1 for _ in (v.get('children') or {}))
            host_groups(v.get('children'), out)
    return out


accounts = sa['accounts']
apps = sa.get('application_accounts', [])
names = [a['name'] for a in accounts] + [a['name'] for a in apps]
for n in sorted({n for n in names if names.count(n) > 1}):
    errors.append(f'{n}: listed twice')

# (1) Every account any file names.
named = {}
for path in glob.glob(os.path.join(INFRA, '**', '*'), recursive=True):
    base = os.path.basename(path)
    if not os.path.isfile(path) or base.startswith('test_') or os.path.abspath(path) == os.path.abspath(reg_path) \
            or os.sep + 'tests' + os.sep in path or base.endswith(('.elf', '.json', '.png', '.pdf')):
        continue
    try:
        text = open(path, encoding='utf-8').read()
    except UnicodeDecodeError:
        continue
    for m in NAME.finditer(text):
        named.setdefault(m.group(1), os.path.relpath(path, ROOT).replace(os.sep, '/'))
for n, where in sorted(named.items()):
    if n not in names and n not in canaries:
        errors.append(f'{n}: named in {where}, but not in the non-person entity inventory')

# (2) to (6), each directory account.
teams = set(ad['ad_structure_teams'])
groups = host_groups(hosts, {})
profiles = {p['id']: p for p in pki['profiles']}
safes = {s['name']: s for s in priv['cyberark']['safes']}
for a in accounts:
    n = a['name']
    if not re.fullmatch(r'KSD-\d+', str(a.get('request', ''))):
        errors.append(f'{n}: needs its Service Account Request')
    if a.get('owner') not in teams:
        errors.append(f"{n}: owner {a.get('owner')} has no OU in the directory")
    if a.get('tier') not in ('tier0', 'tier1') or not a.get('purpose'):
        errors.append(f'{n}: needs a tier and a purpose')
    if not a.get('sites') or set(a['sites']) - set(sa['sites']):
        errors.append(f'{n}: service accounts exist only in the data center and at the alternate site')
    kind = a.get('kind')
    if not n.startswith('gmsa-' if kind == 'gmsa' else 'svc-'):
        errors.append(f'{n}: a {kind} account is named for its kind, gmsa- or svc-')
    consumer = a.get('consumer') or {}
    text = read(consumer.get('file', '')) if consumer.get('file') else None
    if text is None or n not in text:
        errors.append(f"{n}: its consumer file {consumer.get('file')} must exist and name it")
    code = read(consumer.get('code', consumer.get('file', ''))) or ''
    if kind == 'gmsa':
        r = a.get('retrievers') or {}
        if not r.get('group') or groups.get(r.get('hosts'), 0) == 0:
            errors.append(f'{n}: a gMSA needs a retrievers group built from an inventory host group with hosts')
    elif kind == 'certificate':
        c = a.get('certificate') or {}
        p = profiles.get(c.get('profile'))
        if c.get('profile') != 'service-account' or not p or p.get('eku') != ['client_auth'] \
                or 'keyfactor-renewal-handler' not in renewal['profiles'].get('service-account', {}).get('methods', []):
            errors.append(f'{n}: a certificate account uses the service-account profile, client authentication only, renewed by Keyfactor')
        if not c.get('held_in') or not c.get('signs_in_to'):
            errors.append(f'{n}: say where the certificate is held and what it signs in to')
        if re.search(r'\bpassword\b\s*[:=]', code, re.I):
            errors.append(f"{n}: the code that signs it in, {consumer.get('code', consumer.get('file'))}, still uses a password")
    elif kind == 'secret':
        s = a.get('secret') or {}
        safe = safes.get(s.get('safe'))
        if not a.get('why_not_stronger'):
            errors.append(f'{n}: a secret account must say why neither a gMSA nor a certificate works')
        if not safe or safe.get('cpm') is False or safe['tier'] != a.get('tier'):
            errors.append(f"{n}: its password must sit in a CPM-managed safe of its own tier, not {s.get('safe')}")
        if s.get('delivery') not in ('ccp', 'cpm-usage') or s.get('rotation', 'cpm') not in ('cpm', 'with-apply'):
            errors.append(f'{n}: unknown delivery or rotation')
        if consumer.get('kind') == 'opentofu':
            var = re.search(r'variable "%s" \{(.*?)\n\}' % re.escape(consumer.get('variable', '')), text or '', re.S)
            if not var or not re.search(r'sensitive\s*=\s*true', var.group(1)) or not re.search(r'default\s*=\s*null', var.group(1)):
                errors.append(f"{n}: {consumer.get('variable')} must be a sensitive variable with no default")
            if s.get('rotation') != 'with-apply':
                errors.append(f'{n}: a password a device stores rotates with the apply that pushes it')
    else:
        errors.append(f'{n}: kind must be gmsa, certificate, or secret')

# (6) No literal password in an inventory or role default.
LITERAL = re.compile(r'^\s*(?:\w+_)?(?:password|passwd)\s*:[ \t]*(?!["\']?\{\{)[^\s#]', re.M)
for path in glob.glob(os.path.join(INFRA, 'ansible', 'inventories', '**', '*.yml'), recursive=True) + \
        glob.glob(os.path.join(INFRA, 'ansible', 'roles', '*', 'defaults', '*.yml')):
    for m in LITERAL.finditer(open(path, encoding='utf-8').read()):
        errors.append(f"{os.path.relpath(path, ROOT).replace(os.sep, '/')}: a password written in as a value: {m.group(0).strip()}")

# (7) Application accounts.
held = {s['name'] for s in secrets['secrets']}
for a in apps:
    if a.get('secret') not in held:
        errors.append(f"{a['name']}: its token {a.get('secret')} is not in the secrets register")

# (8) The role and the AMP.
if 'identity/workloads.yaml' not in role_defaults:
    errors.append('the service_accounts role must build from the non-person entity inventory')
if sa['request']['request_type'] not in amp or 'Platform Team lead' not in sa['request']['approvers']:
    errors.append('the AMP must name the Service Account Request, approved by the Platform Team lead and an ISSO')

for e in errors:
    print('ERROR:', e)
if errors:
    sys.exit(1)
kinds = {k: sum(1 for a in accounts if a['kind'] == k) for k in ('gmsa', 'certificate', 'secret')}
print(f"{len(accounts)} directory service accounts ({kinds['gmsa']} gMSA, {kinds['certificate']} certificate, "
      f"{kinds['secret']} secret), {len(apps)} application account, every named account registered")
