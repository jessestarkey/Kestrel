"""Check every Key Vault's network posture from inside KESTREL. DA-3.11.1 and DA-3.11.2.

The daily vault network job runs this on the key import host, signed in with its Tier 0
workload identity. For each vault the rule base records, it resolves the vault's name
through KESTREL's own resolvers, which must answer with the endpoint's fixed address, and
reads the vault's settings, which must keep public network access off, deny by default
with no trusted-services exemption, and hold exactly one approved private endpoint. It
appends one JSON line per vault to OUT, which the key import host's forwarder sends to
Splunk, and exits non-zero if any vault fails.

Usage: python infra/crypto/keys/vault_network.py OUT [path-to-rulebase]
"""
import json, os, socket, subprocess, sys
from datetime import datetime, timezone
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
RULEBASE = os.path.join(HERE, '..', '..', 'network', 'rulebase.yaml')
SUFFIX = '.vault.usgovcloudapi.net'


def vaults(rulebase):
    """Each vault's name and its endpoint's fixed address, from the rule base."""
    return sorted((n, a.split('/')[0]) for n, a in rulebase['addresses'].items() if n.startswith('kv-'))


def problems(expected, resolved, show):
    """What is wrong with one vault, given its expected address, what its name resolved
    to, and its settings as az keyvault show returns them."""
    out = []
    if resolved != expected:
        out.append(f'its name resolved to {resolved or "nothing"}, not its endpoint at {expected}')
    p = (show or {}).get('properties', {})
    if not show:
        out.append('its settings could not be read')
        return out
    if p.get('publicNetworkAccess') != 'Disabled':
        out.append('public network access is not disabled')
    acls = p.get('networkAcls') or {}
    if acls.get('defaultAction') != 'Deny' or acls.get('bypass') != 'None':
        out.append('its firewall does not deny by default without exemptions')
    conns = p.get('privateEndpointConnections') or []
    approved = [c for c in conns if (c.get('privateLinkServiceConnectionState') or {}).get('status') == 'Approved']
    if len(conns) != 1 or len(approved) != 1:
        out.append(f'it has {len(approved)} approved of {len(conns)} private endpoint connections, not exactly one')
    return out


def main():
    rb = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else RULEBASE, encoding='utf-8'))
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    failed = 0
    with open(sys.argv[1], 'a', encoding='utf-8') as out:
        for name, expected in vaults(rb):
            try:
                resolved = socket.gethostbyname(name + SUFFIX)
            except OSError:
                resolved = None
            r = subprocess.run(['az', 'keyvault', 'show', '--name', name, '--output', 'json'],
                               capture_output=True, text=True)
            show = json.loads(r.stdout) if r.returncode == 0 else None
            found = problems(expected, resolved, show)
            failed += bool(found)
            out.write(json.dumps({'time': now, 'vault': name, 'expected': expected, 'resolved': resolved,
                                  'status': 'failed' if found else 'passed', 'problems': found}) + '\n')
    print(f'{len(vaults(rb))} vaults checked, {failed} failed')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
