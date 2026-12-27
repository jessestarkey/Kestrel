"""Prove the federation check rejects a broken entry and the request refuses an unsigned
agreement. ID-1.2.3.

Each case edits a copy of external-trust.yaml in memory and runs federation_request.check
on it, against the real agreements and a fixed date far from the demo clock.
Run from the repository root: python infra/identity/test_federation.py
"""
import copy, datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import federation_request as f

REG = yaml.safe_load(open(os.path.join(HERE, 'external-trust.yaml'), encoding='utf-8'))
AGR = f.load('tools', 'interconnections', 'agreements.yaml')['agreements']
TODAY = datetime.date(2029, 1, 1)


def trust(r):
    return r['federation']['trusts'][0]


CASES = {
    'a WS-Fed federation': lambda r: r['federation'].update(protocol='wsfed'),
    'a broader Graph permission': lambda r: r['federation'].update(permission='Directory.ReadWrite.All'),
    'a role claim accepted': lambda r: r['federation']['accepted_claims'].update(role={'becomes': 'An app role'}),
    'a transient NameID': lambda r: r['federation']['accepted_claims']['nameid'].update(format='urn:oasis:names:tc:SAML:2.0:nameid-format:transient'),
    'group claims kept': lambda r: r['federation'].update(dropped=['role']),
    'the nation taken from the assertion': lambda r: r['federation']['namespace']['nation'].update({'from': 'The partner assertion'}),
    'no metadata URL': lambda r: r['federation']['rollover'].update(metadata_url='optional'),
    'an alert after the provider renews': lambda r: r['federation']['rollover'].update(alert_days=14),
    'an agreement that is not a partner': lambda r: trust(r).update(agreement='cssp'),
    'an issuer outside the trust domains': lambda r: trust(r).update(issuer_uri='https://idp.elsewhere.example/saml'),
    'a plain http sign-in address': lambda r: trust(r).update(passive_sign_in_uri='http://idp.partner-b.example/saml/sso'),
    'a signing certificate near expiry': lambda r: trust(r)['signing_certificate'].update(expires=datetime.date(2029, 2, 1)),
    'metadata that is not filed': lambda r: trust(r).update(source='evidence/ID/ID-1/ID-1.2/ID-1.2.3/nothing.md'),
    'a trust active before its agreement is signed': lambda r: trust(r).update(status='active'),
    'a partner federated twice': lambda r: r['federation']['trusts'].append(copy.deepcopy(trust(r))),
}
failed = []
if f.check(REG, AGR, TODAY):
    failed.append('the real register')
for name, edit in CASES.items():
    r = copy.deepcopy(REG)
    edit(r)
    bad = f.check(r, AGR, TODAY)
    print(f"{'rejected' if bad else 'ACCEPTED'}: {name}")
    if not bad:
        failed.append(name)

# The request refuses an unsigned agreement and builds a signed one's body.
try:
    f.request(REG, AGR, 'partner-b', 'TUlJQg==')
    failed.append('a request for an unsigned agreement')
except SystemExit:
    print('refused: a request for an unsigned agreement')
signed = copy.deepcopy(AGR)
signed['partner-b']['status'] = 'signed'
body = f.request(REG, signed, 'partner-b', '-----BEGIN CERTIFICATE-----\nTUlJQg==\n-----END CERTIFICATE-----\n')
want = {'@odata.type', 'displayName', 'issuerUri', 'metadataExchangeUri', 'passiveSignInUri', 'preferredAuthenticationProtocol', 'signingCertificate', 'domains'}
if set(body) != want or body['signingCertificate'] != 'TUlJQg==' or body['preferredAuthenticationProtocol'] != 'saml':
    failed.append('the request body for a signed agreement')
else:
    print('built: the request body for a signed agreement')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken entries rejected, an unsigned request refused, and a signed one built')
