"""Test the TLS baseline check against broken copies of the repository's settings.

Run from the repository root: python infra/crypto/test_check_tls.py
"""
import glob, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = ['tools/github/wiki/Key-Management-Plan.md', 'infra/splunk/platform.yaml', 'infra/landing-zone/spokes/common.tfvars',
         'infra/landing-zone/edge/kestrel.auto.tfvars']
FILES += [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, 'infra', 'kubernetes', '**', '*.yaml'), recursive=True)]
FILES += [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', '**', '*.tf'), recursive=True)
          if '.terraform' not in f]
CASES = {
    'an edge suite the KMP does not list': ('infra/landing-zone/edge/kestrel.auto.tfvars', '"TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384",',
                                            '"TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384",\n  "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256",'),
    'an edge listener at TLS 1.1': ('infra/landing-zone/edge/main.tf', 'min_protocol_version = "TLSv1_2"', 'min_protocol_version = "TLSv1_1"'),
    'Splunk offering a 128-bit suite': ('infra/splunk/platform.yaml', ':ECDHE-RSA-AES256-GCM-SHA384', ':ECDHE-RSA-AES128-GCM-SHA256'),
    'Splunk on P-256': ('infra/splunk/platform.yaml', 'ecdh_curves: secp384r1', 'ecdh_curves: prime256v1'),
    'a gateway at TLS 1.0': ('infra/kubernetes/certificates/service-desk.yaml', 'minProtocolVersion: TLSV1_2', 'minProtocolVersion: TLSV1_0'),
    'a gateway with no suites set': ('infra/kubernetes/certificates/service-desk.yaml',
                                     '        cipherSuites: [ECDHE-ECDSA-AES256-GCM-SHA384, ECDHE-RSA-AES256-GCM-SHA384]\n', ''),
    'storage at TLS 1.0': ('infra/landing-zone/evidence/main.tf', 'min_tls_version                   = "TLS1_2"', 'min_tls_version                   = "TLS1_0"'),
    'storage that accepts plain HTTP': ('infra/landing-zone/logging/main.tf', 'https_traffic_only_enabled        = true', 'https_traffic_only_enabled        = false'),
    'an Event Hub namespace at TLS 1.1': ('infra/landing-zone/logging/main.tf', 'minimum_tls_version           = "1.2"', 'minimum_tls_version           = "1.1"'),
    'PostgreSQL at TLS 1.1': ('infra/landing-zone/databases/main.tf', 'name = "ssl_min_protocol_version", value = "TLSv1.2"',
                              'name = "ssl_min_protocol_version", value = "TLSv1.1"'),
    'PostgreSQL that accepts plaintext': ('infra/landing-zone/databases/main.tf', 'name = "require_secure_transport", value = "on"',
                                          'name = "require_secure_transport", value = "off"'),
    'a baseline on another mesh revision': ('infra/kubernetes/baseline/namespace.yaml', 'istio.io/rev: asm-1-30', 'istio.io/rev: asm-1-31'),
    'a baseline that permits plaintext': ('infra/kubernetes/baseline/namespace.yaml', 'mode: STRICT', 'mode: PERMISSIVE'),
}
check = os.path.join(HERE, 'check_tls.py')
r = subprocess.run([sys.executable, check], capture_output=True, text=True)
if r.returncode:
    sys.exit(f'the repository itself fails the check:\n{r.stdout}')
failed = []
for name, (f, old, new) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        for x in FILES:
            os.makedirs(os.path.dirname(os.path.join(tmp, x)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, x), os.path.join(tmp, x))
        text = open(os.path.join(tmp, f), encoding='utf-8').read()
        assert old in text, f'{name}: the case no longer matches {f}'
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(text.replace(old, new, 1))
        r = subprocess.run([sys.executable, check, tmp], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
