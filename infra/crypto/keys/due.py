"""Decide what the daily key job must do for each customer-managed key. DA-3.5.1.

The job reads each key's expiry and public modulus from both of its vaults, writes them
as JSON, and runs this script, which prints one action per key that needs one:

  new       The key is in neither vault. Generate it in the HSMs and import it to both.
  copy      The key is in one vault only. Wrap the same HSM key for the other vault.
  rotate    The key expires within its notice period. Generate a new version for both.
  mismatch  The two vaults hold different key material. Stop and alert, never overwrite.

Usage: python infra/crypto/keys/due.py OBSERVED_JSON TODAY [path-to-register]
OBSERVED_JSON maps "vault/key" to {"expires": "YYYY-MM-DD", "n": "<modulus>"}.
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def vaults(spoke):
    """The spoke's own vault and its recovery vault in US Gov Arizona."""
    return f'kv-kestrel-{spoke}', f'kv-kdr-{spoke}'


def compute(register, observed, today):
    notice = dt.timedelta(days=register['defaults']['notify_days'])
    actions = []
    for k in register['keys']:
        primary, recovery = (observed.get(f'{v}/{k["name"]}') for v in vaults(k['spoke']))
        base = {'spoke': k['spoke'], 'name': k['name'], 'vaults': list(vaults(k['spoke']))}
        if not primary and not recovery:
            actions.append({**base, 'action': 'new'})
        elif not primary or not recovery:
            missing = vaults(k['spoke'])[0 if not primary else 1]
            actions.append({**base, 'action': 'copy', 'to': missing})
        elif primary['n'] != recovery['n']:
            actions.append({**base, 'action': 'mismatch'})
        elif min(dt.date.fromisoformat(primary['expires']), dt.date.fromisoformat(recovery['expires'])) - today <= notice:
            actions.append({**base, 'action': 'rotate'})
    return actions


if __name__ == '__main__':
    observed = json.load(open(sys.argv[1], encoding='utf-8'))
    today = dt.date.fromisoformat(sys.argv[2])
    register = yaml.safe_load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
    print(json.dumps(compute(register, observed, today), indent=1))
