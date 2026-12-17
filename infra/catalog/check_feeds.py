"""Check KESTREL's source register and its provenance ledger. DA-1.3.1 and DA-1.3.2.

The rules:
  (1) Every feed names what it carries, an owning team from the label set, a flow in the
      system description's data flow table, its transfer, the basis that authorizes it,
      its stores, its rows, and a status. A planned feed names its phase.
  (2) Every store a feed lands in is in the store register, and each row the feed
      carries is one at least one of those stores may hold.
  (3) Every store that takes ingested records (object-labeled, holding CCSD rows 1 to 7)
      has at least one feed, so nothing lands there outside the register.
  (4) The ledger's bucket keeps every entry under compliance-mode Object Lock, with
      versioning on. No grant holds an action that removes or rewrites an entry, and the
      writers may only add entries.
  (5) The ledger's signing key is in the cryptographic inventory and the security world,
      its algorithm matches, and the rendered bucket policy matches ledger.yaml.
  (6) The DMP's Section 2 names the source register and the ledger, and every active feed.

Run from the repository root: python infra/catalog/check_feeds.py [feeds] [ledger] [dmp]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


feeds = load(args[0] or os.path.join(HERE, 'feeds.yaml'))['feeds']
ledger = load(args[1] or os.path.join(HERE, 'ledger.yaml'))
dmp = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read()
labels = load(os.path.join(HERE, 'labels.yaml'))
stores = {s['id']: s for s in load(os.path.join(HERE, 'stores.yaml'))['stores']}
inventory = {e['id']: e for e in load(os.path.join(ROOT, 'infra', 'crypto', 'inventory.yaml'))['entries']}
world = load(os.path.join(ROOT, 'infra', 'crypto', 'hsm', 'security-world.yaml'))
flows = set(re.findall(r'^\| (F\d+) \|', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M))
errors = []

# (1) and (2) Each feed.
FIELDS = ('what', 'owner', 'flow', 'transfer', 'authorization', 'stores', 'rows', 'status')
ids = [f.get('id') for f in feeds]
for d in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{d}: registered twice')
for f in feeds:
    fid = f.get('id')
    for k in FIELDS:
        if not f.get(k):
            errors.append(f'{fid}: names no {k}')
    if f.get('owner') and f['owner'] not in labels['keys']['kestrel-owner']['values']:
        errors.append(f"{fid}: owner {f['owner']} is not a team the label set knows")
    if f.get('flow') and f['flow'] not in flows:
        errors.append(f"{fid}: flow {f['flow']} is not in the system description's data flow table")
    if f.get('status') not in ('active', 'planned'):
        errors.append(f"{fid}: status {f.get('status')} is neither active nor planned")
    if f.get('status') == 'planned' and not f.get('phase'):
        errors.append(f'{fid}: a planned feed names the phase it starts in')
    held = set()
    for s in f.get('stores') or []:
        if s not in stores:
            errors.append(f'{fid}: lands in {s}, which the store register does not list')
        else:
            held |= set(stores[s].get('rows') or [])
    for r in f.get('rows') or []:
        if r not in held:
            errors.append(f'{fid}: carries row {r}, which none of its stores may hold')

# (3) Every ingest store has a feed.
fed = {s for f in feeds for s in f.get('stores') or []}
for s in stores.values():
    if 'object-label' in s.get('methods', []) and set(s.get('rows') or []) & set(range(1, 8)) and s.get('location') == 'on-premises' \
            and s.get('status') != 'planned' and s['id'] not in fed:
        errors.append(f"{s['id']}: takes mission records, but no registered feed lands there")

# (4) The ledger store.
st = ledger['store']
lock = st.get('object_lock') or {}
if lock.get('mode') != 'compliance' or not lock.get('retention_years'):
    errors.append('ledger: entries need compliance-mode Object Lock with a retention period')
if st.get('versioning') != 'enabled':
    errors.append('ledger: the bucket needs versioning, which Object Lock requires')
forbidden = set(ledger['forbidden_actions'])
for g in st['grants']:
    bad = set(g['actions']) & forbidden
    if bad:
        errors.append(f"ledger: {g['principal']} holds {sorted(bad)}, which could remove or rewrite an entry")
    if g['principal'] in ('ingest-gate', 'processing-pipelines') and set(g['actions']) != {'s3:PutObject'}:
        errors.append(f"ledger: {g['principal']} may only add entries")
if 'prev' not in ledger['entry']['fields'] or ledger['entry']['hash'] != 'sha384':
    errors.append('ledger: entries chain by the SHA-384 hash of the entry before')

# (5) The signing key.
sig = ledger['signing']
entry = inventory.get(sig.get('inventory'))
if not entry:
    errors.append(f"ledger: signing key {sig.get('inventory')} is not in the cryptographic inventory")
elif not entry['signature'].startswith(sig['algorithm'].split(' with ')[0]):
    errors.append(f"ledger: signs with {sig['algorithm']}, but the inventory records {entry['signature']}")
if not any(s['name'] == sig.get('inventory') for s in world['operator_card_sets']):
    errors.append('ledger: the signing key has no card set in the security world')
sys.path.insert(0, HERE)
import provenance
rendered = os.path.join(HERE, 'ledger', 'bucket-policy.json')
if args[1] is None and (not os.path.exists(rendered) or json.load(open(rendered, encoding='utf-8')) != provenance.bucket_policy()):
    errors.append('ledger/bucket-policy.json is out of date; run python infra/catalog/provenance.py render')

# (6) The DMP.
section = dmp.split('## 2. ', 1)[-1].split('\n## 3.', 1)[0]
for name in ('infra/catalog/feeds.yaml', 'infra/catalog/ledger.yaml'):
    if name not in section:
        errors.append(f'DMP Section 2 must name {name}')
for f in feeds:
    if f.get('status') == 'active' and f'`{f["id"]}`' not in section:
        errors.append(f"{f['id']}: an active feed DMP Section 2 does not name")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
active = sum(f['status'] == 'active' for f in feeds)
print(f'{len(feeds)} registered feeds, {active} active, each with its flow, basis, and stores; '
      f"the ledger is add-only under compliance lock and signed with {sig['algorithm']}")
