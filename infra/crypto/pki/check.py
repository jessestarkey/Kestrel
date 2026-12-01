"""Check KESTREL's certificate authorities and profiles against the KMP. DA-3.7.

The rules, from KMP Section 4 and the AMP:
  (1) Every key is ECDSA on P-384 or RSA of 3072 bits or more, under CNSA.
  (2) Every profile names exactly one issuer that KESTREL runs, and each purpose has
      exactly one profile, so it is clear which authority issues for what.
  (3) The root is offline and issues only to KESTREL's own authorities.
  (4) No profile allows wildcard names, and every profile states its subject names.
  (5) No profile mixes code signing with authentication.
  (6) Online issuing authorities publish revocation within an hour, and the break-glass
      authority's revocation list is valid for no more than seven days.
  (7) A profile's validity fits inside its issuer's certificate.
  (8) Every external trust anchor is limited to named purposes.

Run from the repository root: python infra/crypto/pki/check.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
doc = yaml.safe_load(open(os.path.join(HERE, 'certificate-profiles.yaml'), encoding='utf-8'))
cas = {a['id']: a for a in doc['authorities']}
errors = []


def key_ok(where, k):
    if k.get('algorithm') == 'EC' and k.get('curve') != 'P-384':
        errors.append(f'{where}: EC keys must use P-384')
    elif k.get('algorithm') == 'RSA' and k.get('size', 0) < 3072:
        errors.append(f'{where}: RSA keys must be 3072 bits or more')
    elif k.get('algorithm') not in ('EC', 'RSA'):
        errors.append(f'{where}: keys must be EC or RSA')


roots = [a for a in cas.values() if a['kind'] == 'root']
if len(roots) != 1:
    errors.append('there must be exactly one KESTREL root')
for a in cas.values():
    key_ok(a['id'], a['key'])
    if a['kind'] == 'root':
        if a.get('online'):
            errors.append(f"{a['id']}: the root must stay offline")
        for c in a.get('issues', []):
            if c not in cas:
                errors.append(f"{a['id']}: issues to {c}, which is not one of KESTREL's authorities")
    if a['kind'] == 'issuing' and a.get('online') and a.get('revocation_publish_minutes', 10**6) > 60:
        errors.append(f"{a['id']}: must publish revocation within an hour")
    if a['id'] == 'kestrel-breakglass-ca' and a.get('crl_validity_days', 10**6) > 7:
        errors.append(f"{a['id']}: its revocation list may be valid for no more than seven days")

purposes = {}
for p in doc['profiles']:
    pid = p['id']
    key_ok(pid, p['key'])
    if p['issuer'] not in cas:
        errors.append(f"{pid}: issuer {p['issuer']} is not one of KESTREL's authorities")
    elif cas[p['issuer']]['kind'] == 'root':
        errors.append(f'{pid}: the root never issues end-entity certificates')
    elif p['validity_days'] > cas[p['issuer']]['certificate_years'] * 365:
        errors.append(f'{pid}: its validity outlasts its issuer')
    purposes.setdefault(p['purpose'], []).append(pid)
    if p.get('wildcards') is not False:
        errors.append(f'{pid}: wildcards must be disallowed')
    if not p.get('san'):
        errors.append(f'{pid}: must state its subject alternative names')
    if 'code_signing' in p['eku'] and ({'server_auth', 'client_auth', 'smartcard_logon'} & set(p['eku'])):
        errors.append(f'{pid}: code signing may not be combined with authentication')
for purpose, ids in purposes.items():
    if len(ids) > 1:
        errors.append(f'{purpose}: issued by more than one profile ({ids})')

for x in doc['external_anchors']:
    if not x.get('trusted_for'):
        errors.append(f"{x['id']}: an external anchor must be limited to named purposes")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(cas)} KESTREL authorities, {len(doc['external_anchors'])} external anchors, {len(doc['profiles'])} profiles")
