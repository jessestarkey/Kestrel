"""Reports every vaulted secret's expiry against the secrets register. ID-3.6.2.

Ansible Automation Platform runs this daily on the key import host, signed in with the
key job's Tier 0 workload identity, which holds Key Vault Reader on every vault and so
sees each secret's name and dates but never its value. For each vault the register
names, it lists the secrets and writes one JSON line per secret to the file the host's
universal forwarder sends to Splunk:

  - expired: the secret is past its expiry date
  - no-expiry: the secret has no expiry date
  - too-long: its expiry is further away than its cadence allows
  - rotation-failed: a rotator secret has fewer days left than the rotator ever allows
  - due: an owner-replaced secret is within the alert window, so its owner must act
  - unregistered: the vault holds a secret the register does not list
  - missing: the register lists a secret the vault does not hold
  - ok: none of these

Usage: secret_expiry.py OUT [REGISTER]
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import yaml

REGISTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'secrets.yaml')


def status(entry, expires, now, defaults):
    """The finding for one registered secret, given its expiry date or None."""
    if expires is None:
        return 'no-expiry'
    left = expires - now
    if left <= timedelta(0):
        return 'expired'
    if left > timedelta(days=entry['cadence_days'] + 1):
        return 'too-long'
    if entry['rotation'] == 'rotator':
        return 'rotation-failed' if left < timedelta(days=defaults['rotator_alert_days']) else 'ok'
    return 'due' if left < timedelta(days=defaults['alert_days']) else 'ok'


def findings(reg, listed, now):
    """listed maps each vault to {secret name: expiry datetime or None}."""
    out = []
    by_vault = {}
    for s in reg['secrets']:
        by_vault.setdefault(s['vault'], {})[s['name']] = s
    for vault, entries in sorted(by_vault.items()):
        have = listed.get(vault, {})
        for name, s in sorted(entries.items()):
            if name not in have:
                out.append({'vault': vault, 'secret': name, 'status': 'missing', 'owner': s['owner'], 'expires': None})
                continue
            exp = have[name]
            out.append({'vault': vault, 'secret': name, 'status': status(s, exp, now, reg['defaults']), 'owner': s['owner'],
                        'rotation': s['rotation'], 'expires': exp.strftime('%Y-%m-%dT%H:%M:%SZ') if exp else None})
        for name in sorted(set(have) - set(entries)):
            out.append({'vault': vault, 'secret': name, 'status': 'unregistered', 'owner': 'Platform Team', 'expires': None})
    return out


def list_vault(vault):
    r = subprocess.run(['az', 'keyvault', 'secret', 'list', '--vault-name', f'kv-kestrel-{vault}', '--output', 'json'],
                       capture_output=True, text=True, check=True)
    have = {}
    for s in json.loads(r.stdout):
        exp = s.get('attributes', {}).get('expires')
        have[s['name']] = datetime.fromisoformat(exp.replace('Z', '+00:00')) if exp else None
    return have


def main():
    reg = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else REGISTER, encoding='utf-8'))
    now = datetime.now(timezone.utc)
    vaults = sorted({s['vault'] for s in reg['secrets']})
    listed = {v: list_vault(v) for v in vaults}
    results = findings(reg, listed, now)
    stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    with open(sys.argv[1], 'a', encoding='utf-8') as out:
        for f in results:
            out.write(json.dumps({'time': stamp, **f}) + '\n')
    bad = [f for f in results if f['status'] != 'ok']
    print(f'{len(results)} secrets in {len(vaults)} vaults checked, {len(bad)} need action')


if __name__ == '__main__':
    main()
