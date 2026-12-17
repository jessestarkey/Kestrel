"""Prove the paved road's defaults hold in a scaffolded service. AP-2.2.2.

A local RSA key stands in for Entra ID's, so the tests need no network.
Run in the template folder: python -m pytest -q tests
"""
import datetime
import json
import logging

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from app import main
from app.platform import auth, crypto

KEY = rsa.generate_private_key(public_exponent=65537, key_size=3072)
OTHER = rsa.generate_private_key(public_exponent=65537, key_size=3072)


@pytest.fixture(autouse=True)
def local_keys(monkeypatch):
    monkeypatch.setattr(auth, 'signing_key', lambda token: KEY.public_key())


def token(key=KEY, **over):
    now = datetime.datetime.now(datetime.timezone.utc)
    claims = {'sub': 'svc-test', 'aud': auth.AUDIENCE, 'iss': auth.ISSUER, 'iat': now, 'exp': now + datetime.timedelta(minutes=5)}
    claims.update(over)
    return jwt.encode({k: v for k, v in claims.items() if v is not None}, key, algorithm='RS256')


client = TestClient(main.app, raise_server_exceptions=False)
GOOD = {'name': 'sortie 12', 'count': 3}


def call(body=GOOD, tok=None, **headers):
    if tok is not None:
        headers['Authorization'] = f'Bearer {tok}'
    return client.post('/example', json=body, headers=headers)


def test_a_valid_token_and_body_pass():
    r = call(tok=token())
    assert r.status_code == 200 and r.json()['caller'] == 'svc-test'


@pytest.mark.parametrize('tok', [None, token(key=OTHER), token(aud='api://another'), token(iss='https://login.microsoftonline.com/x/v2.0'),
                                 token(exp=None), token(exp=datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc))])
def test_every_bad_token_is_refused(tok):
    r = call(tok=tok)
    assert r.status_code == 401 and r.json()['error'] == 'Sign-in is required.'


def test_an_unknown_field_is_refused_without_detail():
    r = call(body=dict(GOOD, admin=True), tok=token())
    assert r.status_code == 400 and set(r.json()) == {'error', 'correlation_id'}


def test_an_out_of_range_value_is_refused():
    assert call(body=dict(GOOD, count=5000), tok=token()).status_code == 400


def test_an_oversized_body_is_refused():
    big = {'name': 'x', 'count': 1, 'pad': 'a' * (main.MAX_BODY_BYTES + 1)}
    assert call(body=big, tok=token()).status_code == 413


def test_an_error_shows_only_a_correlation_id(caplog):
    @main.app.get('/boom')
    def boom():
        raise RuntimeError('secret internal detail at db-01.kestrel.mil')
    with caplog.at_level(logging.ERROR):
        r = client.get('/boom', headers={'Authorization': f'Bearer {token()}', 'X-Correlation-ID': 'abcd-1234-efgh'})
    assert r.status_code == 500 and 'kestrel.mil' not in r.text and r.json()['correlation_id'] == 'abcd-1234-efgh'
    assert any('kestrel.mil' in (r.exc_text or '') or r.exc_info for r in caplog.records)


def test_logs_are_json_lines():
    rec = logging.LogRecord('kestrel.service', logging.INFO, __file__, 1, 'hello', None, None)
    rec.fields = {'correlation_id': 'abc'}
    assert json.loads(main.logs.JsonLines().format(rec))['correlation_id'] == 'abc'


def test_outbound_tls_is_verified_and_modern():
    ctx = crypto.client_tls()
    assert ctx.check_hostname and ctx.minimum_version == crypto.ssl.TLSVersion.TLSv1_3


def test_health_needs_no_token():
    assert client.get('/healthz').status_code == 200
