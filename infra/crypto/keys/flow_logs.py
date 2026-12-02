"""List every VNet flow log, with its subscription and region, for the key job. DE-2.7.1.

Microsoft's VNet flow logs stop when the storage account's customer-managed key rotates,
until each is disabled and enabled again. The key job reads this list after rotating the
flow log key. Each spoke's flow log is fl-<spoke>, and the hub's is fl-hub, in its
region's NetworkWatcherRG, as the spoke module and the hub root name them.

Usage: python infra/crypto/keys/flow_logs.py
"""
import glob, json, os, re

INFRA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LZ = os.path.join(INFRA, 'landing-zone')
value = lambda t, k, d=None: (re.search(rf'^{k}\s*=\s*"([^"]+)"', t, re.M) or [None, d])[1]
logs = []
for path in sorted(glob.glob(os.path.join(LZ, 'spokes', '*.tfvars'))):
    t = open(path, encoding='utf-8').read()
    if os.path.basename(path) != 'common.tfvars':
        logs.append({'subscription': value(t, 'subscription_id'), 'name': f"fl-{value(t, 'name')}", 'location': value(t, 'location', 'usgovvirginia')})
hub = open(os.path.join(LZ, 'hub', 'kestrel.auto.tfvars'), encoding='utf-8').read()
logs.append({'subscription': value(hub, 'subscription_id'), 'name': 'fl-hub', 'location': value(hub, 'location', 'usgovvirginia')})
print(json.dumps(logs, indent=1))
