"""Check how KESTREL watches and revokes its certificates. DA-3.9.1 and DA-3.9.3, under
KMP Section 4.

monitoring.yaml, the watches:
  (1) Every profile has an expiration alert, or a reason it needs none. A profile renewed
      by automation alerts after its renewal window opens and at least 14 days before
      expiry, so the alert means renewal failed. A manual or maintenance-window profile
      alerts before its window opens.
  (2) Every authority alerts a year ahead, or 90 days for an intermediate, and external
      anchors alert at least 90 days ahead.
  (3) Everything renewal.yaml leaves to DA-3.9 is watched.
  (4) The baseline collection holds the KMP's thresholds: RSA-3072, P-384, SHA-384 or
      SHA-512, and no wildcards.
  (5) Keyfactor writes to the hosts Splunk forwards, and the detections read the messages
      it writes and exclude only the approved requesters.

revocation.yaml, the procedures:
  (6) Revocation publishes within an hour, as every online issuing authority states, and
      the publication settings match the adcs_authority role. The Online Responder
      reloads well inside the hour, and the delta list lasts a day at most.
  (7) Compromise, authority compromise, decommissioning, role change, and a lost aircraft
      each have a case with an RFC 5280 reason. The urgent ones revoke within an hour, and
      a lost aircraft also supersedes its datalink keys.
  (8) Every profile falls under a case or says why revocation does not reach it, and
      every case and exemption names a real profile or authority.
  (9) A Tier 0 administrator other than the requester authorizes, and the detection for
      late publication uses the same hour.

Run from the repository root: python infra/crypto/pki/check_lifecycle.py
"""
import glob, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))


def load(*parts):
    return yaml.safe_load(open(os.path.join(INFRA, *parts), encoding='utf-8'))


mon = load('crypto', 'pki', 'monitoring.yaml')
rev = load('crypto', 'pki', 'revocation.yaml')
pki = load('crypto', 'pki', 'certificate-profiles.yaml')
renewal = load('crypto', 'pki', 'renewal.yaml')
adcs = load('ansible', 'roles', 'adcs_authority', 'defaults', 'main.yml')
sources = {s['id']: s for s in load('splunk', 'sources.yaml')['sources']}
detections = {}
for path in glob.glob(os.path.join(INFRA, 'splunk', 'detections', '*.yaml')):
    for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
        detections[d['name']] = d
profiles = {p['id']: p for p in pki['profiles']}
authorities = {a['id']: a for a in pki['authorities']}
errors = []

# (1) Expiration alerts.
alerts = {a['profile']: a for a in mon['expiration_alerts']}
for pid, p in profiles.items():
    if pid not in alerts and pid not in mon.get('not_alerted', {}):
        errors.append(f'{pid}: no expiration alert and no reason for none')
for pid, a in alerts.items():
    if pid not in profiles:
        errors.append(f'{pid}: an expiration alert for a profile that does not exist')
        continue
    methods = renewal['profiles'][pid]['methods']
    by_hand = any(m in ('manual', 'maintenance-window') for m in methods)
    window = profiles[pid]['renewal_days']
    if by_hand and a['lead_days'] < window:
        errors.append(f'{pid}: renewed by hand, so it must alert before its {window}-day window opens')
    if not by_hand and not 14 <= a['lead_days'] < window:
        errors.append(f'{pid}: renewed by automation, so it alerts inside its {window}-day window and at least 14 days out')

# (2) Authorities and anchors.
auth_alerts = {a['authority']: a['lead_days'] for a in mon['authority_alerts']}
for aid, a in authorities.items():
    need = 90 if a['kind'] == 'intermediate' else 365
    if auth_alerts.get(aid, 0) < need:
        errors.append(f'{aid}: its own certificate must alert at least {need} days ahead')
if mon.get('external_anchor_lead_days', 0) < 90:
    errors.append('external anchors must alert at least 90 days ahead')

# (3) What renewal.yaml leaves to DA-3.9.
for pid, p in renewal['profiles'].items():
    if p.get('monitored_by') == 'DA-3.9' and pid not in alerts:
        errors.append(f'{pid}: renewal.yaml leaves it to DA-3.9, which does not watch it')
for e in renewal.get('pending', []):
    if e.get('monitored_by') == 'DA-3.9' and e['id'] not in (mon.get('pending') or {}):
        errors.append(f"{e['id']}: pending in renewal.yaml, and DA-3.9 does not watch it")

# (4) The baseline collection.
b = mon['baseline_collection']
if b['rsa_min_bits'] < 3072 or b['ec_curves'] != ['P-384'] or b['wildcards'] or not set(b['signature_hashes']) <= {'SHA384', 'SHA512'}:
    errors.append('the baseline collection must hold the KMP baseline: RSA-3072, P-384, SHA-384 or SHA-512, no wildcards')
for pid, p in profiles.items():
    k = p['key']
    if (k['algorithm'] == 'RSA' and k['size'] < b['rsa_min_bits']) or (k['algorithm'] == 'EC' and k['curve'] not in b['ec_curves']):
        errors.append(f'{pid}: its own profile falls outside the baseline collection')

# (5) Keyfactor's path into Splunk and the detections that read it.
# The source's own forwarder groups, or those of the sources that carry its logs.
src = sources.get('certificate-authorities', {})
fwd = src.get('forward', {}).get('groups', []) + [g for c in src.get('covered_by', []) for g in sources.get(c, {}).get('forward', {}).get('groups', [])]
if mon['keyfactor']['log_target'] not in fwd:
    errors.append('Keyfactor writes to hosts the certificate-authorities source does not forward')
for name, marker in (('Certificate nearing expiry', 'kestrel_alert=expiry'), ('Certificate outside the baseline found', 'kestrel_alert=outside-baseline')):
    d = detections.get(name)
    key = marker.split('=')[1]
    if not d or marker not in d['search'] or not mon['keyfactor']['messages'].get(key, '').startswith(marker):
        errors.append(f'{name}: missing, or not reading the message Keyfactor writes')
if detections.get('Certificate nearing expiry', {}).get('queue') != 'certificate-owners':
    errors.append('Certificate nearing expiry: must go to the certificate owners')
issued = detections.get('Certificate issued outside an approved request', {}).get('search', '')
for r in mon['approved_requesters']:
    acct = r['account']
    marker = 'NOT Requester="*$"' if acct == 'computer accounts' else 'NOT Requester="' + acct.replace(chr(92), chr(92) * 2) + '"'
    if marker not in issued:
        errors.append(f'Certificate issued outside an approved request: does not exclude {acct}')
if 'EventCode=4887' not in issued:
    errors.append('Certificate issued outside an approved request: must read issuance events')

# (6) Publication.
window = rev['publish_within_minutes']
if window > 60:
    errors.append('revocation must publish within an hour')
for aid, a in authorities.items():
    if a['kind'] == 'issuing' and a.get('online') and a.get('revocation_publish_minutes') != window:
        errors.append(f'{aid}: states a publication time other than the revocation register')
pub, crl = rev['publication'], adcs['adcs_authority_crl']
pairs = [('base_crl_days', crl['CRLPeriodUnits'], crl['CRLPeriod'], 'Days'),
         ('base_overlap_days', crl['CRLOverlapUnits'], crl['CRLOverlapPeriod'], 'Days'),
         ('delta_crl_hours', crl['CRLDeltaPeriodUnits'], crl['CRLDeltaPeriod'], 'Hours'),
         ('delta_overlap_hours', crl['CRLDeltaOverlapUnits'], crl['CRLDeltaOverlapPeriod'], 'Hours')]
for key, units, period, want in pairs:
    if pub[key] != units or period != want:
        errors.append(f'publication {key}: the adcs_authority role sets {units} {period}')
if pub['ocsp_refresh_minutes'] != adcs['adcs_authority_ocsp_refresh_minutes'] or pub['ocsp_refresh_minutes'] >= window:
    errors.append('the Online Responder must reload inside the publication window, as the adcs_authority role sets')
if pub['delta_crl_hours'] > 24 or pub['base_crl_days'] > 7 or not pub.get('publish_on_revoke'):
    errors.append('the delta list lasts a day at most, the base list a week, and every revocation publishes at once')

# (7) The cases.
REASONS = {'unspecified', 'keyCompromise', 'cACompromise', 'affiliationChanged', 'superseded',
           'cessationOfOperation', 'certificateHold', 'removeFromCRL', 'privilegeWithdrawn', 'aACompromise'}
cases = {c['id']: c for c in rev['cases']}
for need in ('key-compromise', 'ca-compromise', 'decommissioning', 'role-change', 'lost-aircraft'):
    if need not in cases:
        errors.append(f'{need}: no revocation case')
for cid, c in cases.items():
    if c['reason'] not in REASONS:
        errors.append(f"{cid}: {c['reason']} is not an RFC 5280 reason code")
for cid in ('key-compromise', 'ca-compromise', 'lost-aircraft'):
    if cid in cases and cases[cid]['revoke_within_hours'] > 1:
        errors.append(f'{cid}: must be revoked within an hour')
if 'datalink' not in cases.get('lost-aircraft', {}).get('also', '') or 'fleet-wide' not in cases.get('lost-aircraft', {}).get('also', ''):
    errors.append('lost-aircraft: must supersede the datalink keys fleet-wide')

# (8) Coverage.
covered = set()
for cid, c in cases.items():
    if c['applies_to'] == 'all':
        covered |= set(profiles)
        continue
    for x in c['applies_to']:
        if x not in profiles and x not in authorities:
            errors.append(f'{cid}: applies to {x}, which is neither a profile nor an authority')
        covered.add(x)
for pid in sorted(set(profiles) - covered - set(rev.get('not_revoked', {}))):
    errors.append(f'{pid}: no revocation case reaches it')
for pid in rev.get('not_revoked', {}):
    if pid not in profiles:
        errors.append(f'{pid}: exempt from revocation, but no such profile exists')

# (9) Authorization and the late-publication detection.
if any('Tier 0' in r for r in rev['requesters']) or 'Tier 0' not in rev['authorizer'] or 'other than the requester' not in rev['authorizer']:
    errors.append('a Tier 0 administrator other than the requester authorizes each revocation')
late = detections.get('Revocation not published within the hour', {}).get('search', '')
if f'waiting_minutes > {window}' not in late or '4870' not in late or '4872' not in late:
    errors.append('Revocation not published within the hour: must compare revocation and publication events against the window')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(alerts)} profiles and {len(auth_alerts)} authorities alerted, {len(cases)} revocation cases, published within {window} minutes')
