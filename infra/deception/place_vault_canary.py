"""Place a canary secret in a spoke's vault without anyone ever holding its value. DE-1.5.1,
under infra/deception/deception.yaml.

A Tier 0 administrator runs this from a privileged access workstation, signed in to Azure
Government, once per canary. It generates the value in memory, writes it to the vault
through Key Vault's REST API with the administrator's own token, and discards it. The
value never reaches the screen, a log, a file, OpenTofu state, or a pipeline variable,
so the only copy is the vault's, and only an intruder's read ever retrieves it.

The secret carries an owner tag and an expiry like any other, so a listing shows nothing
unusual. The expiry job skips it by name, from the register (infra/identity/secret_expiry.py).

Run: python infra/deception/place_vault_canary.py HT-01 [--dry-run]
--dry-run prints the request with the value withheld, and sends nothing.
"""
import datetime as dt, json, os, secrets, subprocess, sys, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
API = '7.4'
# Long enough to read like a real credential, and it never needs rotating, since nothing
# legitimate uses it. The expiry is set so a listing looks like a rotated secret.
LENGTH = 40
EXPIRY_DAYS = 365


def register(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'deception.yaml'), encoding='utf-8'))


def token_entry(tid, reg):
    t = next((h for h in reg['honeytokens'] if h['id'] == tid), None)
    if not t or t['kind'] != 'vault-secret' or t['generation'] != 'vault-random':
        raise SystemExit(f'{tid} is not a canary vault secret in the register')
    return t


def body(today, value):
    """The request body. The value is passed in and never kept by the caller."""
    expires = int(dt.datetime.combine(today + dt.timedelta(days=EXPIRY_DAYS), dt.time()).replace(tzinfo=dt.timezone.utc).timestamp())
    return {'value': value, 'contentType': 'text/plain', 'attributes': {'enabled': True, 'exp': expires},
            'tags': {'owner': 'Platform Team'}}


def url(t):
    return f"https://kv-kestrel-{t['spoke']}.vault.usgovcloudapi.net/secrets/{t['reference']}?api-version={API}"


def place(t, today, send=True):
    """Write the canary. Returns the request with the value withheld, for the record."""
    b = body(today, secrets.token_urlsafe(LENGTH)[:LENGTH])
    shown = dict(b, value='(withheld)')
    if send:
        tok = subprocess.run(['az', 'account', 'get-access-token', '--resource', 'https://vault.usgovcloudapi.net', '--query', 'accessToken', '-o', 'tsv'],
                             capture_output=True, text=True, check=True).stdout.strip()
        req = urllib.request.Request(url(t), data=json.dumps(b).encode(), method='PUT',
                                     headers={'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=30).read()
    b.clear()
    return {'url': url(t), 'body': shown}


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    t = token_entry(args[0], register())
    out = place(t, dt.date.today(), send='--dry-run' not in sys.argv)
    print(json.dumps(out, indent=2))
