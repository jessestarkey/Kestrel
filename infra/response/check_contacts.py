"""Check KESTREL's security contacts with external providers. RS-1.4.1 and RS-1.4.2.

The rules:
  (1) Every contact names only role addresses, and each role address says who receives
      it, who monitors it, and who owns it. No contact names a person's mailbox.
  (2) The Defender for Cloud contact the OpenTofu roots set matches the register: each
      root's values name the record's addresses and the register's phone, and each root
      mails the contact rather than the subscription's owners.
  (3) Every record says where it is held and how it is set, as code, in a portal, or by
      agreement.
  (4) The review runs at least quarterly and on a change to the rotation, sends a test
      message to every address, and every review held records an answer from each
      address on each record. The next review falls after the demo clock and within one
      interval of the last.

Run from the repository root: python infra/response/check_contacts.py [contacts] [landing-zone-dir]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
C = yaml.safe_load(open(args[0] or os.path.join(HERE, 'contacts.yaml'), encoding='utf-8'))
LZ = args[1] or os.path.join(ROOT, 'infra', 'landing-zone')
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
# Where each root's values live. A spoke's shared values sit in spokes/common.tfvars.
VALUES = {'landing-zone/hub': os.path.join(LZ, 'hub', 'kestrel.auto.tfvars'),
          'landing-zone/spoke': os.path.join(LZ, 'spokes', 'common.tfvars')}
errors = []

# (1) Role addresses.
roles = C.get('role_addresses') or {}
for addr, r in roles.items():
    for f in ('members', 'monitored_by', 'owner'):
        if not (r or {}).get(f):
            errors.append(f'{addr}: says nothing of its {f}')
records = C.get('records') or []
for rec in records:
    for a in rec.get('addresses') or []:
        if a not in roles:
            errors.append(f"{rec['id']}: names {a}, which is not a monitored role address")
    if not rec.get('addresses'):
        errors.append(f"{rec['id']}: names no address")

# (3) Where each record is held.
for rec in records:
    if rec.get('set_by') not in ('opentofu', 'portal', 'agreement'):
        errors.append(f"{rec['id']}: set_by must be opentofu, portal, or agreement")
    if not rec.get('provider') or not rec.get('where'):
        errors.append(f"{rec['id']}: must name its provider and where it is held")

# (2) The contacts set in code.
for rec in [r for r in records if r.get('set_by') == 'opentofu']:
    for root in rec.get('roots') or []:
        if root not in VALUES:
            errors.append(f"{rec['id']}: names the root {root}, whose values the check does not know")
            continue
        text = open(VALUES[root], encoding='utf-8').read()
        m = re.search(r'^security_contact\s*=\s*\{(.*?)^\}', text, re.S | re.M)
        if not m:
            errors.append(f'{root}: sets no security contact')
            continue
        emails = re.findall(r'"([^"@\s]+@[^"\s]+)"', re.search(r'emails\s*=\s*\[(.*?)\]', m.group(1), re.S).group(1))
        phone = re.search(r'phone\s*=\s*"([^"]*)"', m.group(1))
        if emails != rec['addresses']:
            errors.append(f"{root}: its security contact names {emails}, not the register's {rec['addresses']}")
        if not phone or phone.group(1) != C.get('phone'):
            errors.append(f'{root}: its security contact phone differs from the register')
        tf = open(os.path.join(LZ, root.split('/')[-1], 'defender.tf'), encoding='utf-8').read()
        block = re.search(r'resource "azurerm_security_center_contact" "[^"]+" \{(.*?)^\}', tf, re.S | re.M)
        if not block or not re.search(r'alerts_to_admins\s*=\s*false', block.group(1)) or not re.search(r'alert_notifications\s*=\s*true', block.group(1)):
            errors.append(f'{root}: must mail the contact and not the subscription owners')
if not any(r.get('set_by') == 'opentofu' for r in records):
    errors.append('no contact is set in code, so the subscriptions have none')

# (4) The review.
rv = C.get('review') or {}
interval = rv.get('interval_days') or 0
if not 0 < interval <= 92:
    errors.append(f'the review runs every {interval} days, and KESTREL reviews at least quarterly')
if not any('rotation' in t for t in rv.get('triggers') or []):
    errors.append('a change to the Security Team rotation must trigger a review')
if rv.get('test_message') != 'required':
    errors.append('each review must send a test message to every address')
last = None
for i, r in enumerate(C.get('reviews') or []):
    d = r.get('date')
    if not isinstance(d, datetime.date):
        errors.append(f'review {i + 1}: needs its date')
        continue
    last = max(last or d, d)
    answered = r.get('answered') or {}
    for rec in records:
        for a in rec.get('addresses') or []:
            if not answered.get(rec['id'], {}).get(a):
                errors.append(f"review {d}: no one answered the test message to {a} for {rec['id']}")
nd = C.get('next_due')
if not isinstance(nd, datetime.date) or nd <= CLOCK:
    errors.append(f'the next review must fall after the demo clock, {CLOCK}')
elif last and (nd - last).days > interval:
    errors.append(f'the next review, {nd}, is more than {interval} days after the last, {last}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(records)} contact records over {len(roles)} role addresses, the code matches, next review {nd}')
