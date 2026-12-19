"""Prove check_upload_scanning.py rejects a broken upload scanning register.

Each case edits a copy of upload-scanning.yaml and expects the check to fail for its own
reason.
Run from the repository root: python infra/endpoint/test_check_upload_scanning.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'upload-scanning.yaml'), encoding='utf-8').read()
CASES = {
    'a fielded application left out': ('  pomerium:\n    uploads: none\n    reason: An identity-aware proxy that stores no user content\n', '', 'does not list'),
    'an entry outside the inventory with no reason': ('    record: none\n', '', 'says why'),
    'an engine the register lacks': ('    engine: clamav\n    mechanism: Akeles Attachment Checker for Jira', '    engine: sophos\n    mechanism: Akeles Attachment Checker for Jira', 'names no engine'),
    'nothing said about an infected file': ('    on_infected: The app deletes the attachment and emails the Jira administrators, who tell the uploader\'s supervisor\n', '', 'states its on_infected'),
    'a scanner the code does not deploy': ('    text: "name: clamd"\n', '    text: "name: clamav-sidecar"\n', 'its scanner is not in'),
    'a notional scanner with no reason': ('    note: Jira\'s deployment values are not held in this repository', '    detail: Jira\'s deployment values are not held in this repository', 'says why its code'),
    'no uploads, no reason': ('    reason: Playbooks come from Git, and users upload no files\n', '', 'gives its reason'),
    'an engine with no code': ('    text: OnUploadMalwareScanning\n  xray:', '    text: OnUploadScanning\n  xray:', 'names its signatures and the code'),
}
check = os.path.join(HERE, 'check_upload_scanning.py')
failed = []
for name, (old, new, expect) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches upload-scanning.yaml'
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'upload-scanning.yaml')
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, check, path], capture_output=True, text=True)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
