"""Prove check.py rejects a broken endpoint coverage baseline.

Each case edits a copy of coverage.yaml, or of the firewall rule base, and expects the
check to fail for its own reason.
Run from the repository root: python infra/endpoint/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RB = os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml')
ORIG = {'baseline': open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8').read(),
        'rulebase': open(RB, encoding='utf-8').read()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a host in no class': ('baseline', '    groups: [infoblox_grid_master]\n', '', 'in no class or exclusion'),
    'a group the inventory lacks': ('baseline', '    groups: [kvm_hosts, image_builders]\n', '    groups: [kvm_hosts, image_builders, gpu_hosts]\n', 'does not have'),
    'a Tier 0 host in a lower class': ('baseline', '    groups: [rhel9, splunk_search_heads,', '    groups: [rhel9, hsm_clients, splunk_search_heads,', 'also sits in a lower tier'),
    'a sensor that blocks in Phase 1': ('baseline', "    sensor: { method: onboarding script at provisioning, mode: audit }\n    integrity: audited",
                                        "    sensor: { method: onboarding script at provisioning, mode: block }\n    integrity: audited", 'must be audit or passive'),
    'passive mode outside the payload vendor hosts': ('baseline', '    sensor: { method: image, then onboarding script at provisioning, mode: audit }\n    integrity: AIDE',
                                                      '    sensor: { method: image, then onboarding script at provisioning, mode: passive }\n    integrity: AIDE', 'only payload vendor hosts'),
    'EDR in block mode turned on early': ('baseline', '  edr_in_block_mode: false', '  edr_in_block_mode: true', 'stays off until DI-5.4.6'),
    'a Tier 0 class with no file integrity monitoring': ('baseline', '    integrity: AIDE\n', '', 'needs file integrity monitoring'),
    'file integrity monitoring on hosts the playbook misses': ('baseline', '    scanner: general\n    boot: { method: Secure Boot and TPM 2.0',
                                                             '    integrity: AIDE\n    scanner: general\n    boot: { method: Secure Boot and TPM 2.0', 'differently from the baseline'),
    'Tier 0 scanned by the general scanner': ('baseline', '    integrity: AIDE\n    scanner: tier0\n', '    integrity: AIDE\n    scanner: general\n', 'by the tier0 scanner'),
    'an unscanned class with no reason': ('baseline', '    scanner_reason: Microsoft builds and patches the node images, which AKS upgrades on the cluster\'s schedule, and the container images are scanned in the pipeline\n', '', 'give its reason'),
    'the Tier 0 scanner using a Tier 1 safe': ('baseline', '    safe: KESTREL-ScanTier0\n', '    safe: KESTREL-Scanning\n', 'tier0 CyberArk safe'),
    'no rule keeping the general scanner out of Tier 0': ('rulebase', '    destination: [dc-tier0, alt-tier0]\n    applications: [any]\n    action: deny\n',
                                                          '    destination: [dc-tier0]\n    applications: [any]\n    action: deny\n', 'deny the general scanner Tier 0'),
    'the Tier 0 scanner reaching beyond Tier 0': ('rulebase', '    source: [dc-tier0-scanner]\n    destination: [dc-tier0, alt-tier0]\n',
                                                  '    source: [dc-tier0-scanner]\n    destination: [dc-tier0, alt-tier0, datacenter]\n', 'Tier 0 only'),
    'a boot method left blank': ('baseline', '    boot: { method: Trusted Launch, status: planned,', '    boot: { status: planned,', 'no boot integrity method'),
    'a pilot the code does not hold': ('baseline', 'text: "trusted_launch_enabled = true"', 'text: "trusted_launch_enabled = false"', 'boot setting is not in'),
    'a planned boot setting with nothing remaining': ('baseline', '    boot: { method: Trusted Launch, status: planned, note: Needs azurerm 5.14 or later, where KESTREL pins 4.14, and the same dedicated host pilot as VDI }',
                                                      '    boot: { method: Trusted Launch, status: planned }', 'says what remains'),
    'an exclusion with nothing covering it': ('baseline', "    covered_by: The management controller baseline under DI-3.2.5, on the out-of-band networks\n", '', 'what covers it'),
}
check = os.path.join(HERE, 'check.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        base, rb = os.path.join(tmp, 'coverage.yaml'), os.path.join(tmp, 'rulebase.yaml')
        for path, key in ((base, 'baseline'), (rb, 'rulebase')):
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        r = subprocess.run([sys.executable, check, base], capture_output=True, text=True, env=dict(os.environ, ENDPOINT_RULEBASE=rb))
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
