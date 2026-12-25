"""Prove check_rings.py rejects broken patch rings.

Each case edits a copy of rings.yaml and runs the check on the copy against the VPMP.
Run from the repository root: python infra/vpmp/test_check_rings.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'rings.yaml'), encoding='utf-8').read()
CASES = {
    'a host with no patch path': ('      hosts: [dc-adds-02, dc-adfs-02, dc-ca-02, kpaw-dc-02]', '      hosts: [dc-adds-02, dc-adfs-02, dc-ca-02]'),
    'a host patched twice': ('dc-splunk-ds-01, dc-splunk-hf-01', 'dc-splunk-ds-01, dc-cm-01, dc-splunk-hf-01'),
    'a host the inventory lacks': ('dc-splunk-hf-02, dc-aapdb-01]', 'dc-splunk-hf-02, dc-aapdb-01, dc-old-01]'),
    'a soak shorter than the VPMP sets': ('covers: "Stage, and the alternate site\'s standbys for Tier 0 and on-premises patches", soak_days: 3',
                                          'covers: "Stage, and the alternate site\'s standbys for Tier 0 and on-premises patches", soak_days: 1'),
    'a phase that defers less than its soak': ('      success_percent: 100\n      defer_days: 3\n', '      success_percent: 100\n      defer_days: 1\n'),
    'a production phase that tolerates failures': ('      collection: KESTREL Patch Ring 2 First Nodes\n      success_percent: 100',
                                                    '      collection: KESTREL Patch Ring 2 First Nodes\n      success_percent: 90'),
    'a standby patched with production': ('    1: [alt-dns-01, alt-kvm-01, alt-kvm-02, alt-vhr-01, alt-rfs-01, alt-splunk-hf-01, alt-splunk-hf-02, dc-imagebuild-01, dc-emu-01]\n    2: [dc-dns-01,',
                                          '    1: [alt-kvm-01, alt-kvm-02, alt-vhr-01, alt-rfs-01, alt-splunk-hf-01, alt-splunk-hf-02, dc-imagebuild-01, dc-emu-01]\n    2: [alt-dns-01, dc-dns-01,'),
    'both nodes of a pair in one phase': ('      hosts: [dc-adds-01, dc-adfs-01,', '      hosts: [dc-adds-01, dc-adds-02, dc-adfs-01,'),
    'ring 2 run in parallel': ('  ring_2_serial: 1\n', '  ring_2_serial: 5\n'),
    'a rollback with one known-good point': ('keep: 2 images }\n  - { asset: Vendor appliances', 'keep: 1 image }\n  - { asset: Vendor appliances'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'rings.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches rings.yaml'
        text = ORIG.replace(old, new)
        if name == 'both nodes of a pair in one phase':
            text = text.replace('      hosts: [dc-adds-02, dc-adfs-02,', '      hosts: [dc-adfs-02,')
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_rings.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken ring sets passed the check')
print(f'{len(CASES)} broken ring sets rejected')
