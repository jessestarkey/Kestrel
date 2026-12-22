"""Prove check_decryption.py rejects a rule base whose TLS inspection breaks a rule.

Each case edits a copy of rulebase.yaml in a temporary directory and expects the check
to fail on it. Run from the repository root: python infra/network/test_check_decryption.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8').read()
CASES = {
    'an outbound rule neither decrypted nor exempt': ('    - f29-paging\n', ''),
    'a rule both decrypted and exempt': ('    - f29-paging\n', '    - f29-paging\n    - f29-m365-dod\n'),
    'a listed rule that does not exist': ('    - f29-paging\n', '    - f29-paging\n    - f29-no-such-rule\n'),
    'an exemption with no reason class': ('    - rule: f29-m365-dod\n      class: owner-guidance\n', '    - rule: f29-m365-dod\n      class: convenience\n'),
    'an exemption with no reason': ('      reason: The gateway and the enterprise cross domain solution authenticate each other by certificate, and the solution\'s guard inspects every transfer.\n', '      reason: ""\n'),
    'no workload exemption': ('    name: no-decrypt-workload-mtls\n', ''),
    'expired certificates passed on': ('      block_expired_certificate: true\n', '      block_expired_certificate: false\n'),
    'client certificate sessions passed through': ('      block_client_cert: true\n', '      block_client_cert: false\n'),
    'TLS 1.0 allowed': ('      min_version: tls1-2\n', '      min_version: tls1-0\n'),
    'SHA-1 allowed': ('      auth_algo_sha1: false\n', '      auth_algo_sha1: true\n'),
    'a CBC suite allowed': ('      enc_algo_aes_256_cbc: false\n', '      enc_algo_aes_256_cbc: true\n'),
    'the hubs sharing one authority': ('    datacenter-hub: kestrel-decrypt-dc-ca\n', '    datacenter-hub: kestrel-decrypt-cloud-ca\n'),
    'an authority KESTREL does not run': ('    cloud-hub: kestrel-decrypt-cloud-ca\n', '    cloud-hub: some-public-ca\n'),
    'an issuing authority used for inspection': ('    datacenter-hub: kestrel-decrypt-dc-ca\n', '    datacenter-hub: kestrel-issuing-ca-1\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'rulebase.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches rulebase.yaml'
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_decryption.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken rule bases passed the check')
print(f'{len(CASES)} broken rule bases rejected')
