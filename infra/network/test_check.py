"""Prove check.py rejects a circuit or routing design that breaks a rule.

Run from the repository root: python infra/network/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'hybrid-connectivity.yaml'), encoding='utf-8').read()
CASES = {
    'both data center circuits from one carrier': ('carrier: Carrier B', 'carrier: Carrier A'),
    'both data center circuits at one meet-me point': ('    carrier: Carrier A\n    meet_me: Meet-me point 1', '    carrier: Carrier A\n    meet_me: Meet-me point 2'),
    'a circuit with no tunnel': ('    cloud_end: cloud hub VM-Series active/passive pair\n    encrypted_tunnel: true\n\n  - id: dc-b', '    cloud_end: cloud hub VM-Series active/passive pair\n    encrypted_tunnel: false\n\n  - id: dc-b'),
    'a P-256 key exchange': ('dh_group: 20', 'dh_group: 19'),
    'an unauthenticated session': ('auth: { method: md5, secret: bgp-dc-b }', 'auth: { method: none }'),
    'a session accepting another range': ('      accept: [cloud]\n      advertise: [alternate_site]', '      accept: [cloud, internet]\n      advertise: [alternate_site]'),
    'no maximum-prefix limit': ('      advertise: [data_center]\n      max_prefix: 64\n    - id: dc-b', '      advertise: [data_center]\n    - id: dc-b'),
    'no reason for skipping ROAs': ("    reason: KESTREL's own ranges are private, and DISA publishes ROAs for the DoD-registered addresses behind the access point.\n", ''),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    shutil.copy(os.path.join(HERE, 'check.py'), tmp)
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches hybrid-connectivity.yaml'
        open(os.path.join(tmp, 'hybrid-connectivity.yaml'), 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(tmp, 'check.py')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken designs passed the check')
print(f'{len(CASES)} broken designs rejected')
