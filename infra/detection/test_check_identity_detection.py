"""Prove check_identity_detection.py rejects an identity threat detection register or
detection set that breaks its rules. DE-1.8.1 to DE-1.8.6.

Each case edits a copy of identity-events.yaml or a detection file under a temporary
directory outside the repository, and runs the check on the copies.
Run from the repository root: python infra/detection/test_check_identity_detection.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_identity_detection.py')
DET = os.path.join(ROOT, 'infra', 'splunk', 'detections')


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


REG = read(os.path.join(HERE, 'identity-events.yaml'))
CASES = {
    'a class with a source that does not exist': ('identity-events.yaml', '    sources: [privileged-access]', '    sources: [cyberark]'),
    'a class reading a table its source does not collect': ('identity-events.yaml', '    sources: [identity-risk]\n', '    sources: [azure-control-plane]\n'),
    'no consent class': ('identity-events.yaml', '  - id: consent\n', '  - id: grants\n'),
    'a class whose search differs from its silence detection': ('identity-events.yaml', '    present: index=pam\n', '    present: index=pam sourcetype=cyberark\n'),
    'a class in a window with no detection': ('identity-events.yaml', '    present: index=pam\n    silent_after: 1d', '    present: index=pam\n    silent_after: 3d'),
    'a review report that does not exist': ('identity-events.yaml', '  report: Identity record review', '  report: Identity review'),
    'a path seen by no class': ('identity-events.yaml', 'state: allowed, seen_by: authentication-privileged }', 'state: allowed, seen_by: authentication-pam }'),
    'a blocked path with no detection': ('identity-events.yaml', 'state: blocked, seen_by: authentication-cloud, detection: Device code sign-in attempted }', 'state: blocked, seen_by: authentication-cloud }'),
    'a risk type no detection searches': ('identity-events.yaml', 'risk_event_type: unfamiliarFeatures }', 'risk_event_type: newCountry }'),
    'a pattern nothing raises with no reason': ('identity-events.yaml', '    reason: KESTREL signs in with certificates only', '    note: KESTREL signs in with certificates only'),
    'a trusted location that is no party': ('identity-events.yaml', '  trusted_locations: [performer, parent-org]', '  trusted_locations: [performer, home-office]'),
    'a token signal the correlation does not read': ('identity-events.yaml', 'risk_event_types: [anomalousToken, tokenIssuerAnomaly] }', 'risk_event_types: [anomalousToken, tokenReplay] }'),
    'a response under the wrong IRP row': ('identity-events.yaml', '  irp_row: Disable an account in Active Directory and revoke its Entra ID sessions', '  irp_row: Suspend a workload or AI agent identity'),
    'an integration source that does not exist': ('identity-events.yaml', '  - { source: platform-alerts, keeps:', '  - { source: graph-alerts, keeps:'),
    'a cloud watch with no detection': ('identity-events.yaml', 'by: Access keys listed on a resource }', 'by: Keys listed }'),
    'a cloud rule exempting another identity': ('identity-cloud.yaml', 'Caller!="00000000-0000-0000-0000-000000000221"\n      | stats count values(_ResourceId) AS identities', 'Caller!="00000000-0000-0000-0000-000000000211"\n      | stats count values(_ResourceId) AS identities'),
    # DE-1.8.7.
    'a posture score missing a measure': ('identity-events.yaml', '    - id: legacy-authentication\n', '    - id: basic-authentication\n'),
    'a component owned outside Identity': ('identity-events.yaml', '      owner: ID-4.3\n', '      owner: DE-1.8\n'),
    'weights that do not sum to 100': ('identity-events.yaml', '      weight: 30\n', '      weight: 35\n'),
    'a component whose target is its worst': ('identity-events.yaml', '      target: 12\n      worst: 30\n', '      target: 30\n      worst: 30\n'),
    'a quarterly score': ('identity-events.yaml', '  cadence: Periodic (Monthly)\n', '  cadence: Periodic (Quarterly)\n'),
    'a score report that does not exist': ('identity-events.yaml', '  report: Identity posture score\n', '  report: Identity score\n'),
    'a history nothing writes': ('identity-events.yaml', '  history: kestrel_identity_posture_score.csv\n', '  history: kestrel_identity_score.csv\n'),
    'the compromise detection ignoring exposure': ('identity-signins.yaml', '      OR (index=app sourcetype="kestrel:app" event=credential_exposure)\n', '\n'),
}


def run(tmp, reg, det_dir):
    open(os.path.join(tmp, 'identity-events.yaml'), 'w', encoding='utf-8').write(reg)
    return subprocess.run([sys.executable, CHECK, os.path.join(tmp, 'identity-events.yaml'), det_dir], capture_output=True, text=True, cwd=ROOT)


failures = []
tmp = tempfile.mkdtemp()
try:
    det_dir = os.path.join(tmp, 'detections')
    shutil.copytree(DET, det_dir)
    if run(tmp, REG, det_dir).returncode != 0:
        sys.exit('the unbroken register fails the check')
    for name, (f, old, new) in CASES.items():
        if f == 'identity-events.yaml':
            assert REG.count(old) == 1, f'{name}: the case no longer matches {f}'
            bad = run(tmp, REG.replace(old, new), det_dir).returncode != 0
        else:
            path = os.path.join(det_dir, f)
            orig = read(path)
            assert orig.count(old) == 1, f'{name}: the case no longer matches {f}'
            open(path, 'w', encoding='utf-8').write(orig.replace(old, new))
            bad = run(tmp, REG, det_dir).returncode != 0
            open(path, 'w', encoding='utf-8').write(orig)
        if not bad:
            failures.append(name)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failures:
    sys.exit('check_identity_detection.py accepted: ' + '; '.join(failures))
print(f'check_identity_detection.py rejected all {len(CASES)} broken copies')
