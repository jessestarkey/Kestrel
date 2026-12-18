"""Authentication default: every route needs a valid Entra ID access token. Paved road, AP-2.2.2.

The service accepts only an RS256 token Entra ID in Azure Government signed for this
service's audience, checked against the tenant's published keys, and never a token
without an expiry. A route opts out only by being added to PUBLIC_PATHS in review.
"""
import os

import jwt
from fastapi import HTTPException, Request

TENANT = os.environ.get('KESTREL_TENANT_ID', '00000000-0000-0000-0000-000000000000')
AUDIENCE = os.environ.get('KESTREL_AUDIENCE', 'api://kestrel-service')
ISSUER = f'https://login.microsoftonline.us/{TENANT}/v2.0'
JWKS_URL = f'https://login.microsoftonline.us/{TENANT}/discovery/v2.0/keys'
ALGORITHMS = ['RS256']
PUBLIC_PATHS = {'/healthz'}

_jwks = jwt.PyJWKClient(JWKS_URL, cache_keys=True)


def signing_key(token):
    return _jwks.get_signing_key_from_jwt(token).key


def require_token(request: Request):
    if request.url.path in PUBLIC_PATHS:
        return None
    header = request.headers.get('authorization', '')
    if not header.startswith('Bearer '):
        raise HTTPException(status_code=401)
    token = header[len('Bearer '):]
    try:
        return jwt.decode(token, signing_key(token), algorithms=ALGORITHMS, audience=AUDIENCE, issuer=ISSUER,
                          options={'require': ['exp', 'iat', 'aud', 'iss', 'sub']})
    except jwt.PyJWTError as e:
        request.state.auth_error = type(e).__name__
        raise HTTPException(status_code=401)
