"""Prove check.py rejects a file transfer register that breaks one of its rules.

Each case edits a copy of paths.yaml and runs the check on the copy.
Run from the repository root: python infra/transfer/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'paths.yaml'), encoding='utf-8').read()
CASES = {
    'a path over plaintext FTP': ('    flow: F46\n    what: Generated plans and procedures published to the documentation platform\n    protocol: HTTPS',
                                  '    flow: F46\n    what: Generated plans and procedures published to the documentation platform\n    protocol: FTP'),
    'a product protocol with no reason': ("    protocol: TLS\n    why: Veeam's data mover", "    protocol: TLS\n    reason: Veeam's data mover"),
    'a flow the system description does not list': ('    flow: F49\n', '    flow: F99\n'),
    'SFTP on a flow whose rule allows only TLS': ('    flow: F42\n    what: Customer-managed keys wrapped under each vault\'s key exchange key, imported into each spoke\'s vault and recovery vault\n    protocol: HTTPS',
                                                 '    flow: F42\n    what: Customer-managed keys wrapped under each vault\'s key exchange key, imported into each spoke\'s vault and recovery vault\n    protocol: SFTP'),
    'a log source Splunk does not have': ('    logs: [applications]\n', '    logs: [confluence-audit]\n'),
    'a Phase 1 path with no log source': ('    phase: 1\n    logs: [applications]\n', '    phase: 1\n'),
    'a path that does not say where its destination comes from': ('      destination: The space and page in Confluence\'s audit record\n', ''),
    'the destination dropped from the required fields': ('required_fields: [identity, source, destination, file, size, status]', 'required_fields: [identity, source, file, size, status]'),
    'an SFTP path the host logs do not carry': ('    phase: 1\n    logs: [linux-hosts]\n', '    phase: 1\n    logs: [object-store]\n'),
    'the exception dated past the AO\'s date': ('    until: 2028-12-31\n', '    until: 2029-06-30\n'),
    'the exception active without the AO re-dating it': ('    active: false\n', '    active: true\n'),
    'an exception for another tailoring action': ('    ccsd_action: 3\n', '    ccsd_action: 5\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'paths.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches paths.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
