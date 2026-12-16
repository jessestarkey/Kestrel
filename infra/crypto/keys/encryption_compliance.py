"""Compare every resource's at-rest key with the key register. DA-2.4.3.

Azure Policy blocks a resource with no customer-managed key, but it cannot tell whether
the key is the right one. This reads the export of encryption-at-rest.kql and reports
each resource that is on platform keys, under a key the register does not assign to its
spoke and purpose, or in a spoke whose register has no key for that purpose. A wrong
key is a finding just as missing encryption is, as DA-2.4.3 requires. Platform keys are
allowed only in the spokes ownership.yaml opens to them, which today is none (DA-2.5.2).

Usage: python infra/crypto/keys/encryption_compliance.py EXPORT_JSON [path-to-register]
Prints the findings as JSON, and exits 1 if there are any.
"""
import glob, json, os, re, sys
from urllib.parse import urlparse
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
RECOVERY_REGION = 'usgovarizona'

# Which register key each kind of resource must use, by its purpose.
DISK_KEY = {'hub': 'fw-disks', 'vdi': 'desktop-disks'}
DATA_TYPES = {'microsoft.storage/storageaccounts', 'microsoft.cognitiveservices/accounts',
              'microsoft.machinelearningservices/workspaces', 'microsoft.containerinstance/containergroups'}


def subscriptions():
    """Map each subscription to its spoke, from the spoke and hub values files."""
    out = {}
    for path in glob.glob(os.path.join(INFRA, 'landing-zone', 'spokes', '*.tfvars')):
        m = re.search(r'^subscription_id\s*=\s*"([^"]+)"', open(path, encoding='utf-8').read(), re.M)
        if m:
            out[m.group(1)] = os.path.basename(path)[:-7]
    hub = open(os.path.join(INFRA, 'landing-zone', 'hub', 'kestrel.auto.tfvars'), encoding='utf-8').read()
    out[re.search(r'^subscription_id\s*=\s*"([^"]+)"', hub, re.M).group(1)] = 'hub'
    return out


def expected_key(row, spoke):
    t = row['type'].lower()
    if t == 'microsoft.containerservice/managedclusters':
        return 'aks-disks'
    if t == 'microsoft.compute/disks':
        # Node disks live in the cluster's node resource group, named MC_ by AKS.
        return 'aks-disks' if row['resourceGroup'].upper().startswith('MC_') else DISK_KEY.get(spoke)
    if t in DATA_TYPES:
        return 'cmk-data'
    return None


def platform_spokes(path=os.path.join(HERE, 'ownership.yaml')):
    """The spokes whose synthetic data may sit on platform keys, from the one mapping."""
    own = yaml.safe_load(open(path, encoding='utf-8'))
    return set(own['tiers']['platform-managed'].get('allowed_spokes') or [])


def check(rows, register, subs, platform=None):
    platform = platform_spokes() if platform is None else platform
    have = {(k['spoke'], k['name']) for k in register['keys']}
    findings = []
    for row in rows:
        spoke = subs.get(row['subscriptionId'])
        want = expected_key(row, spoke)
        f = lambda why: findings.append({'id': row['id'], 'spoke': spoke, 'finding': why})
        if not spoke or not want:
            f('a resource holding data in a subscription or class the register does not cover')
            continue
        if not row.get('keyUrl') and spoke in platform:
            continue
        if (spoke, want) not in have:
            f(f'the register has no {want} key for {spoke}')
            continue
        if not row.get('keyUrl'):
            f('encrypted under platform keys, not a customer-managed key')
            continue
        url = urlparse(row['keyUrl'])
        vault = url.hostname.split('.')[0]
        name = url.path.strip('/').split('/')[1] if url.path.count('/') >= 2 else ''
        prefix = 'kv-kdr-' if row.get('location', '').lower() == RECOVERY_REGION else 'kv-kestrel-'
        if vault != prefix + spoke or name != want:
            f(f'encrypted under {vault}/{name}, not {prefix}{spoke}/{want}')
    return findings


if __name__ == '__main__':
    rows = json.load(open(sys.argv[1], encoding='utf-8'))
    register = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
    findings = check(rows, register, subscriptions())
    print(json.dumps(findings, indent=1))
    sys.exit(1 if findings else 0)
