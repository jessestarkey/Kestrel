"""Turn the trust anchors' certificate files into the Entra root's trust_anchor_certificates
variable, refusing any file whose SHA-256 differs from external-trust.yaml. ID-1.2.1.

The pipeline extracts DISA's PKI bundles and each ECA provider's certificates into one
directory, named <anchor id>.cer in DER, and runs this before the Entra root's plan. A
NOTIONAL hash fails, so the demo's placeholders can never reach a tenant.

Run from the repository root:
  python infra/identity/trust_anchor_vars.py <certificate dir> <output .tfvars.json>
"""
import base64, hashlib, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
reg = yaml.safe_load(open(os.path.join(HERE, 'external-trust.yaml'), encoding='utf-8'))
src, out = sys.argv[1], sys.argv[2]
certs, errors = {}, []
for k, a in reg['anchors'].items():
    if a.get('phase') != 1:
        continue
    path = os.path.join(src, f'{k}.cer')
    if not os.path.isfile(path):
        errors.append(f'{k}: no certificate at {path}')
        continue
    der = open(path, 'rb').read()
    digest = hashlib.sha256(der).hexdigest()
    if digest != str(a['sha256']).lower():
        errors.append(f"{k}: SHA-256 {digest} does not match the register's {a['sha256']}")
        continue
    certs[k] = base64.b64encode(der).decode()
if errors:
    print('\n'.join(errors))
    sys.exit(1)
json.dump({'trust_anchor_certificates': certs}, open(out, 'w', encoding='utf-8'), indent=1)
print(f'{len(certs)} trust anchors verified and written to {out}')
