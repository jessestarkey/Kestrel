"""Check the certificate inventory and dashboard. DA-3.9.2, under KMP Section 4.

The rules:
  (1) Every certificate carries Owner, Purpose, and BindingLocation as required metadata,
      and Owner is the field the expiry alerts route on in monitoring.yaml. The issuing
      authority and the expiry are read from the certificate.
  (2) Owner takes the tagging framework's owner-team values, and Purpose the profiles and
      external anchors in certificate-profiles.yaml.
  (3) Each dashboard panel has a unique ID, says what it shows, and names its collection.
      The unmanaged panel comes first. Each view the SADD asks for, coverage, upcoming
      expirations, non-compliant, and unmanaged, maps to a panel.
  (4) The non-compliant panel uses the collection the third certificate watch alerts on,
      and the coverage panel breaks down by profile. The dashboard names who reviews it.
  (5) KMP Section 4 names this file.

Run from the repository root: python infra/crypto/pki/check_estate.py [repository-root]
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
VIEWS = {'coverage', 'upcoming expirations', 'non-compliant', 'unmanaged'}


def load(*parts):
    return yaml.safe_load(open(os.path.join(ROOT, *parts), encoding='utf-8'))


est = load('infra', 'crypto', 'pki', 'inventory.yaml')
mon = load('infra', 'crypto', 'pki', 'monitoring.yaml')
prof = load('infra', 'crypto', 'pki', 'certificate-profiles.yaml')
tagging = load('infra', 'inventory', 'tagging.yaml')
kmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
errors = []

# (1) and (2) Metadata.
meta = {m.get('field'): m for m in est.get('metadata') or []}
for f in ('Owner', 'Purpose', 'BindingLocation'):
    if not meta.get(f, {}).get('required') or not meta.get(f, {}).get('meaning'):
        errors.append(f'metadata: {f} must be a required field with its meaning stated')
if mon.get('owner_metadata') not in meta:
    errors.append(f'metadata: the expiry alerts route on {mon.get("owner_metadata")}, which the inventory does not carry')
if not {'Issuer', 'NotAfter'} <= set(est.get('from_certificate') or []):
    errors.append('metadata: the issuing authority and expiry are read from the certificate (Issuer and NotAfter)')
if 'owner-team' not in (tagging.get('tags') or {}) or 'tagging.yaml' not in str(meta.get('Owner', {}).get('values')):
    errors.append('metadata: Owner takes the tagging framework\'s owner-team values')
if 'certificate-profiles.yaml' not in str(meta.get('Purpose', {}).get('values')) or not prof.get('profiles'):
    errors.append('metadata: Purpose takes the profiles and external anchors in certificate-profiles.yaml')

# (3) Panels and views.
dash = est.get('dashboard') or {}
panels = dash.get('panels') or []
pids = [p.get('id') for p in panels]
for p in panels:
    if pids.count(p.get('id')) != 1:
        errors.append(f'panel {p.get("id")}: needs a unique ID')
    if not p.get('shows') or not p.get('collection'):
        errors.append(f'panel {p.get("id")}: says what it shows and names its collection')
if pids[:1] != ['unmanaged']:
    errors.append('dashboard: the unmanaged panel leads, since it measures what KESTREL runs but does not manage')
views = est.get('required_views') or {}
for v in sorted(VIEWS - set(views)):
    errors.append(f'dashboard: no panel gives the {v} view')
for v, pid in views.items():
    if pid not in pids:
        errors.append(f'dashboard: the {v} view names panel {pid}, which does not exist')

# (4) The collections it shares with monitoring, and its review.
byid = {p.get('id'): p for p in panels}
nc = byid.get(views.get('non-compliant'), {})
if nc.get('collection') != (mon.get('baseline_collection') or {}).get('name'):
    errors.append('dashboard: the non-compliant panel must use the collection the third watch alerts on')
if 'profile' not in (byid.get(views.get('coverage'), {}).get('by') or []):
    errors.append('dashboard: coverage breaks down by profile')
if not dash.get('reviewed') or not dash.get('home'):
    errors.append('dashboard: names where it lives and who reviews it')

# (5) The plan.
if 'pki/inventory.yaml' not in kmp:
    errors.append('KMP Section 4: must name the certificate inventory file')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Certificate estate: {len(meta)} required metadata fields and {len(panels)} dashboard panels, '
      f'led by the unmanaged count, giving every view the SADD asks for')
