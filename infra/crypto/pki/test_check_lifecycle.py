"""Prove check_lifecycle.py rejects a certificate watch or revocation procedure that breaks
one of its rules. DA-3.9.1 and DA-3.9.3.

Each case edits one line of a copy of one file the check reads and expects the check to
fail. Run from the repository root: python infra/crypto/pki/test_check_lifecycle.py
"""
import glob, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
FILES = ['crypto/pki/check_lifecycle.py', 'crypto/pki/monitoring.yaml', 'crypto/pki/revocation.yaml',
         'crypto/pki/certificate-profiles.yaml', 'crypto/pki/renewal.yaml',
         'ansible/roles/adcs_authority/defaults/main.yml', 'splunk/sources.yaml'] + [
    os.path.relpath(p, INFRA).replace(os.sep, '/') for p in glob.glob(os.path.join(INFRA, 'splunk', 'detections', '*.yaml'))]
MON, REV, DET = 'crypto/pki/monitoring.yaml', 'crypto/pki/revocation.yaml', 'splunk/detections/certificate-lifecycle.yaml'
CASES = {
    'a profile with no expiry alert': (MON, '  - { profile: device-8021x, lead_days: 21 }\n', ''),
    'an automated profile alerting before renewal is due': (MON, '{ profile: workload-tls, lead_days: 21 }', '{ profile: workload-tls, lead_days: 40 }'),
    'a manual profile alerting inside its window': (MON, '{ profile: code-signing, lead_days: 45 }', '{ profile: code-signing, lead_days: 10 }'),
    'the root alerting too late': (MON, '{ authority: kestrel-root-ca, lead_days: 730 }', '{ authority: kestrel-root-ca, lead_days: 60 }'),
    'external anchors alerting too late': (MON, 'external_anchor_lead_days: 180', 'external_anchor_lead_days: 30'),
    'a pending endpoint nobody watches': (MON, '  access-proxy: discovery\n', '  {}\n'),
    'a baseline that admits RSA-2048': (MON, '  rsa_min_bits: 3072', '  rsa_min_bits: 2048'),
    'a baseline that admits SHA-256': (MON, '  signature_hashes: [SHA384, SHA512]', '  signature_hashes: [SHA384, SHA512, SHA256]'),
    'Keyfactor writing where nothing forwards': (MON, '  log_target: certificate_authorities', '  log_target: domain_controllers'),
    'an expiry message the detection cannot read': (MON, "    expiry: 'kestrel_alert=expiry ", "    expiry: 'alert=expiry "),
    'an expiry alert to the wrong queue': (DET, '    queue: certificate-owners\n', ''),
    'an issuance detection that trusts every requester': (DET, '      NOT Requester="KESTREL\\\\svc-keyfactor" NOT Requester="*$"\n', ''),
    'publication slower than an hour': (REV, 'publish_within_minutes: 60', 'publish_within_minutes: 240'),
    'a delta list the role does not set': (REV, '  delta_crl_hours: 24', '  delta_crl_hours: 12'),
    'a responder slower than the window': ('ansible/roles/adcs_authority/defaults/main.yml', 'adcs_authority_ocsp_refresh_minutes: 15', 'adcs_authority_ocsp_refresh_minutes: 90'),
    'no case for a lost aircraft': (REV, '  - id: lost-aircraft\n', '  - id: lost-uav\n'),
    'a lost aircraft that keeps its datalink keys': (REV, '    also: Fleet Operations supersedes every datalink key the aircraft shared, fleet-wide,', '    also: Fleet Operations replaces the aircraft' + chr(39) + 's certificates,'),
    'a reason outside RFC 5280': (REV, '    reason: cessationOfOperation', '    reason: retired'),
    'compromise revoked within a day': (REV, '  - id: key-compromise\n    reason: keyCompromise\n    revoke_within_hours: 1', '  - id: key-compromise\n    reason: keyCompromise\n    revoke_within_hours: 24'),
    'a case for a profile that does not exist': (REV, '    applies_to: [code-signing, breakglass, aircraft-station]', '    applies_to: [code-signing, breakglass, pilot-badge]'),
    'an exemption for a profile that does not exist': (REV, "  mesh-workload: Mesh identities", "  mesh-other: Mesh identities"),
    'a requester who authorizes': (REV, 'authorizer: a Tier 0 administrator other than the requester', 'authorizer: the requester'),
    'a late-publication detection with a two-hour window': (DET, 'waiting_minutes > 60', 'waiting_minutes > 120'),
    'an issuing authority stating a slower publication': ('crypto/pki/certificate-profiles.yaml', '    adcs_name: KESTREL-ISSUING-CA-2\n    key: { algorithm: RSA, size: 3072 }\n    held_in: nShield HSMs, under the issuing-ca operator card set\n    certificate_years: 5\n    revocation_publish_minutes: 60', '    adcs_name: KESTREL-ISSUING-CA-2\n    key: { algorithm: RSA, size: 3072 }\n    held_in: nShield HSMs, under the issuing-ca operator card set\n    certificate_years: 5\n    revocation_publish_minutes: 240'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(tmp, f)), exist_ok=True)
        shutil.copy(os.path.join(INFRA, f), os.path.join(tmp, f))
    check = os.path.join(tmp, 'crypto', 'pki', 'check_lifecycle.py')
    r = subprocess.run([sys.executable, check], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'the unedited files fail the check:\n{r.stdout}')
    for name, (rel, old, new) in CASES.items():
        orig = open(os.path.join(INFRA, rel), encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert orig.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(os.path.join(tmp, rel), 'w', encoding='utf-8').write(orig.replace(old, new))
        r = subprocess.run([sys.executable, check], capture_output=True, text=True)
        shutil.copy(os.path.join(INFRA, rel), os.path.join(tmp, rel))
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken watches or procedures passed the check')
print(f'{len(CASES)} broken watches and procedures rejected')
