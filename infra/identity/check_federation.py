"""Check KESTREL's partner identity provider federations. ID-1.2.3, under AMP Section 2.

The rules, applied by federation_request.check():
  (1) Partners federate as SAML identity providers through the Graph call the register
      names, with IdentityProvider.ReadWrite.All and nothing broader.
  (2) Only a persistent NameID and the email address are read from an assertion. Role and
      group claims are dropped, and every program attribute comes from the sponsor record
      or the agreement.
  (3) Each trust names a partner agreement carrying F7, keeps its issuer, sign-in, and
      metadata addresses inside its own domains, files its metadata, and has a signing
      certificate more than the alert period from expiry on the demo clock.
  (4) A trust is staged until its memorandum of agreement is signed.
  (5) AMP Section 2 describes the federation and its rollover alert.

Run from the repository root: python infra/identity/check_federation.py [external-trust.yaml]
"""
import datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import federation_request as f

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'external-trust.yaml'), encoding='utf-8'))
agr = f.load('tools', 'interconnections', 'agreements.yaml')['agreements']
today = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = f.check(reg, agr, today)
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
sec2 = amp.split('## 2. Authentication Policy', 1)[1].split('\n## ', 1)[0]
alert = (reg.get('federation') or {}).get('rollover', {}).get('alert_days')
if 'identity provider' not in sec2 or f'{alert} days' not in sec2:
    errors.append(f'AMP Section 2 must describe partner identity provider federation and its {alert}-day rollover alert')
if errors:
    print('\n'.join(errors))
    sys.exit(1)
trusts = reg['federation']['trusts']
print(f"{len(trusts)} partner federations, {sum(t['status'] == 'staged' for t in trusts)} staged until their agreements are signed, "
      f"each reading only NameID and email address")
