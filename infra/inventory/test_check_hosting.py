"""Prove check_hosting.py rejects a broken set of application hosting baselines.

Each case edits a copy of hosting-baselines.yaml and runs the check on the copy.
Run from the repository root: python infra/inventory/test_check_hosting.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'hosting-baselines.yaml'), encoding='utf-8').read()
CASES = {
    'a first-party application with no baseline': ('  coding-agent: { hosting: Platform Prod\'s cluster, under the runtime baseline and the namespace baseline }\n', ''),
    'a baseline with no application record': ('  pomerium:\n', '  pomerium-proxy:\n'),
    'a product with no DISA STIG or SRG': ('    guidance: [Pomerium\'s production deployment guidance, DISA Application Server SRG]', '    guidance: [Pomerium\'s production deployment guidance]'),
    'a product with no vendor guidance': ('    guidance: [DISA Splunk Enterprise 8.x for Linux STIG, Splunk\'s securing Splunk Enterprise guide]', '    guidance: [DISA Splunk Enterprise 8.x for Linux STIG]'),
    'a product that says nothing of its built-in accounts': ('    accounts: The default admin account\'s password is changed at first start and vaulted, and users sign in through OIDC\n', ''),
    'a missing runtime baseline': ('runtime_baseline: infra/kubernetes/runtime-baseline/baseline.yaml', 'runtime_baseline: infra/kubernetes/runtime-baseline/missing.yaml'),
    'a pending product with no reason': ('    reason: No application record exists yet.', '    note: No application record exists yet.'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'hosting-baselines.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches hosting-baselines.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_hosting.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
