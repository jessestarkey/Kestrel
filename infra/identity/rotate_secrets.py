"""Rotates the database credentials infra/identity/secrets.yaml assigns the rotator. ID-3.6.2.

The secret rotator CronJob in Platform Prod's cluster runs this daily, with the plan
build_rotation.py renders from the register. For each application's pair of database
roles it reads the username secret to learn which role is in use and when the
credential expires. Once fewer than lead_days remain, it:

  1. sets a new random password on the role not in use, signed in to the server as its
     own Entra principal
  2. writes that password, then that role's name, as new versions of the two secrets,
     each expiring cadence_days from now
  3. waits for the CSI driver's next poll, then restarts the application, so new pods
     start with the new role while the old one keeps working until they are up

Each pair prints one JSON line, which the cluster's container logs carry to Splunk. A
pair that fails stops there, so its secrets keep their old, still-valid values, and the
daily expiry job raises a finding if the credential gets close to expiring.

Only the standard library is used, apart from psycopg for PostgreSQL.
"""

import json
import os
import secrets
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

LOGIN = 'https://login.microsoftonline.us'
VAULT_SCOPE = 'https://vault.usgovcloudapi.net/.default'
DB_SCOPE = 'https://ossrdbms-aad.database.usgovcloudapi.net/.default'
API = '7.5'
KUBE = 'https://kubernetes.default.svc'
SA = '/var/run/secrets/kubernetes.io/serviceaccount'


def due(expires, now, lead_days):
    """A credential is due when it has no expiry or fewer than lead_days remain."""
    return expires is None or expires - now < timedelta(days=lead_days)


def other(roles, current):
    """The pair's role that is not in use. An unknown current role starts the pair over."""
    return roles[1] if current == roles[0] else roles[0]


def token(scope):
    """Exchanges the pod's federated token for an Entra access token."""
    body = urllib.parse.urlencode({
        'client_id': os.environ['AZURE_CLIENT_ID'],
        'scope': scope,
        'grant_type': 'client_credentials',
        'client_assertion_type': 'urn:ietf:params:oauth:client-assertion-type:jwt-bearer',
        'client_assertion': open(os.environ['AZURE_FEDERATED_TOKEN_FILE'], encoding='utf-8').read().strip(),
    }).encode()
    url = f"{LOGIN}/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token"
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30) as r:
        return json.load(r)['access_token']


def vault(method, vault_uri, name, auth, body=None):
    url = f"{vault_uri.rstrip('/')}/secrets/{name}?api-version={API}"
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={'Authorization': f'Bearer {auth}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def set_password(server, role, password):
    import psycopg
    from psycopg import sql
    with psycopg.connect(host=f'{server}.postgres.database.usgovcloudapi.net', dbname='postgres',
                         user='secret-rotator', password=token(DB_SCOPE), sslmode='verify-full',
                         sslrootcert='/etc/ssl/certs/ca-certificates.crt', connect_timeout=30, autocommit=True) as c:
        c.execute(sql.SQL('ALTER ROLE {} WITH PASSWORD {}').format(sql.Identifier(role), sql.Literal(password)))


def restart(target, now):
    """Patches the workload's pod template, which rolls its pods as kubectl rollout restart does."""
    plural = {'deployment': 'deployments', 'statefulset': 'statefulsets'}[target['kind']]
    url = f"{KUBE}/apis/apps/v1/namespaces/{target['namespace']}/{plural}/{target['name']}"
    patch = {'spec': {'template': {'metadata': {'annotations': {'kestrel.mil/credentials-rotated-at': now}}}}}
    req = urllib.request.Request(url, method='PATCH', data=json.dumps(patch).encode(), headers={
        'Authorization': 'Bearer ' + open(f'{SA}/token', encoding='utf-8').read().strip(),
        'Content-Type': 'application/strategic-merge-patch+json'})
    ctx = __import__('ssl').create_default_context(cafile=f'{SA}/ca.crt')
    with urllib.request.urlopen(req, timeout=30, context=ctx):
        pass


def rotate(pair, plan, now, auth):
    current = vault('GET', plan['vault_uri'], pair['username_secret'], auth)
    exp = current.get('attributes', {}).get('exp')
    expires = datetime.fromtimestamp(exp, timezone.utc) if exp else None
    if not due(expires, now, plan['lead_days']):
        return {'status': 'not-due', 'expires': expires.strftime('%Y-%m-%dT%H:%M:%SZ')}
    role = other(pair['roles'], current.get('value'))
    password = secrets.token_urlsafe(32)
    set_password(pair['server'], role, password)
    attrs = {'exp': int((now + timedelta(days=pair['cadence_days'])).timestamp())}
    vault('PUT', plan['vault_uri'], pair['password_secret'], auth, {'value': password, 'attributes': attrs})
    vault('PUT', plan['vault_uri'], pair['username_secret'], auth, {'value': role, 'attributes': attrs})
    time.sleep(plan['settle_seconds'])
    restart(pair['restart'], now.strftime('%Y-%m-%dT%H:%M:%SZ'))
    return {'status': 'rotated', 'role': role}


def main():
    plan = json.load(open(sys.argv[1], encoding='utf-8'))
    now = datetime.now(timezone.utc)
    auth = token(VAULT_SCOPE)
    failed = 0
    for name, pair in plan['pairs'].items():
        try:
            result = rotate(pair, plan, now, auth)
        except Exception as e:  # one pair's failure must not stop the others
            failed += 1
            result = {'status': 'failed', 'error': f'{type(e).__name__}: {e}'}
        print(json.dumps({'time': now.strftime('%Y-%m-%dT%H:%M:%SZ'), 'job': 'secret-rotator', 'pair': name, **result}))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
