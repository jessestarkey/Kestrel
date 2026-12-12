"""Print one Key Vault secret, signed in with the job's workload identity. DI-2.1.1.

The landing zone pipeline reads each root's state passphrase this way, so no job holds a
client secret or a stored token. It exchanges the projected service account token the
workload identity webhook mounts for an Entra token for Key Vault, then reads the secret's
current version. Only the standard library is used.

Run in a job: python3.12 vault_secret.py VAULT_NAME SECRET_NAME
"""
import json, os, sys, urllib.parse, urllib.request

AUTHORITY = 'https://login.microsoftonline.us'
VAULT_SUFFIX = 'vault.usgovcloudapi.net'


def token():
    assertion = open(os.environ['AZURE_FEDERATED_TOKEN_FILE'], encoding='utf-8').read().strip()
    body = urllib.parse.urlencode({
        'client_id': os.environ['AZURE_CLIENT_ID'],
        'grant_type': 'client_credentials',
        'client_assertion_type': 'urn:ietf:params:oauth:client-assertion-type:jwt-bearer',
        'client_assertion': assertion,
        'scope': f'https://{VAULT_SUFFIX}/.default',
    }).encode()
    url = f"{AUTHORITY}/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token"
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30) as r:
        return json.load(r)['access_token']


def secret(vault, name):
    req = urllib.request.Request(f'https://{vault}.{VAULT_SUFFIX}/secrets/{urllib.parse.quote(name)}?api-version=7.4',
                                 headers={'Authorization': f'Bearer {token()}'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)['value']


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: vault_secret.py VAULT_NAME SECRET_NAME')
    sys.stdout.write(secret(sys.argv[1], sys.argv[2]))
