"""Exchange the job's GitLab ID token for a scan identity's stage access token. AP-3.2.3
and AP-3.4.2.

A scan identity is an Entra app registration that exists only for the stage environment
and holds one app role. Its federated credential trusts GitLab's ID token for the owning
project, so the job proves who it is with the token GitLab signed for it, and no password
or client secret exists to store. This is Entra's client credentials grant with a client
assertion, the same exchange vault_secret.py makes with the workload identity's token.
Only the standard library is used.

Run in a job, with the ID token in STAGE_ID_TOKEN and AZURE_TENANT_ID set:
  python3.12 stage_token.py CLIENT_ID AUDIENCE
Prints the access token.
"""
import json, os, sys, urllib.parse, urllib.request

AUTHORITY = 'https://login.microsoftonline.us'


def request_body(client_id, audience, assertion):
    return urllib.parse.urlencode({
        'client_id': client_id,
        'grant_type': 'client_credentials',
        'client_assertion_type': 'urn:ietf:params:oauth:client-assertion-type:jwt-bearer',
        'client_assertion': assertion,
        'scope': f'{audience}/.default',
    }).encode()


def token(client_id, audience):
    body = request_body(client_id, audience, os.environ['STAGE_ID_TOKEN'])
    url = f"{AUTHORITY}/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token"
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30) as r:
        return json.load(r)['access_token']


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: stage_token.py CLIENT_ID AUDIENCE')
    sys.stdout.write(token(sys.argv[1], sys.argv[2]))
