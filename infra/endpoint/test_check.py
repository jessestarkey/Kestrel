"""Prove check.py rejects a broken endpoint coverage baseline.

Each case edits a copy of coverage.yaml, the firewall rule base, or the sensor role's
defaults, and expects the check to fail for its own reason.
Run from the repository root: python infra/endpoint/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RB = os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml')
DE = os.path.join(ROOT, 'infra', 'ansible', 'roles', 'defender_endpoint', 'defaults', 'main.yml')
ORIG = {'baseline': open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8').read(),
        'rulebase': open(RB, encoding='utf-8').read(),
        'defender': open(DE, encoding='utf-8').read(),
        'roles': open(os.path.join(ROOT, 'infra', 'identity', 'roles.yaml'), encoding='utf-8').read()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a host in no class': ('baseline', '    groups: [infoblox_grid_master]\n', '', 'in no class or exclusion'),
    'a group the inventory lacks': ('baseline', '    groups: [kvm_hosts, image_builders]\n', '    groups: [kvm_hosts, image_builders, gpu_hosts]\n', 'does not have'),
    'a Tier 0 host in a lower class': ('baseline', '    groups: [rhel9, splunk_search_heads,', '    groups: [rhel9, hsm_clients, splunk_search_heads,', 'also sits in a lower tier'),
    'a sensor left in audit mode': ('baseline', "    sensor: { method: onboarding script at provisioning, mode: block }\n    integrity: audited",
                                    "    sensor: { method: onboarding script at provisioning, mode: audit }\n    integrity: audited", 'must be block, passive, or detect'),
    'passive mode outside the payload vendor hosts': ('baseline', '    sensor: { method: "image, then onboarding script at provisioning", mode: block }\n    integrity: AIDE',
                                                      '    sensor: { method: "image, then onboarding script at provisioning", mode: passive }\n    integrity: AIDE', 'only payload vendor hosts'),
    'a host sensor that only detects': ('baseline', '    sensor: { method: "image, then onboarding script at provisioning", mode: block }\n    integrity: AIDE',
                                        '    sensor: { method: "image, then onboarding script at provisioning", mode: detect }\n    integrity: AIDE', 'only the container sensor runs in detect mode'),
    'a container sensor the code does not deploy': ('baseline', 'text: microsoft_defender,', 'text: microsoft_defender_disabled,', 'only the container sensor runs in detect mode'),
    'EDR in block mode left off': ('baseline', '  edr_in_block_mode: true', '  edr_in_block_mode: false', 'EDR in block mode must be on'),
    'an attack surface reduction rule only auditing': ('defender', '    9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2: { action: 1,', '    9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2: { action: 2,', 'attack surface reduction rules'),
    'discovery in basic mode': ('baseline', '    mode: standard\n', '    mode: basic\n', 'standard mode'),
    'a segment discovery forgets': ('baseline', '    monitored: [dc-infrastructure, dc-tier0,', '    monitored: [dc-infrastructure,', 'dc-tier0: device discovery neither monitors nor excludes it'),
    'a segment placed twice': ('baseline', '    monitored: [dc-infrastructure, dc-tier0,', '    monitored: [dc-infrastructure, dc-oob-management, dc-tier0,', 'places it twice'),
    'an excluded network with no reason': ('baseline', '      - { segments: [it-ot-dmz], reason: The IT/OT boundary, where the ground segment', '      - { segments: [it-ot-dmz], note: The IT/OT boundary, where the ground segment', 'gives its reason'),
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
    'a Trusted Launch setting the code does not hold': ('baseline', 'text: "trusted_launch_enabled = true"', 'text: "trusted_launch_enabled = false"', 'boot setting is not in'),
    'a boot check the verification does not run': ('baseline', 'text: "mokutil --sb-state" } }\n\n  - name: RHEL servers', 'text: "mokutil --sb-state --verbose" } }\n\n  - name: RHEL servers', 'boot setting is not in'),
    'boot integrity not required': ('defender', 'defender_endpoint_require_boot_integrity: true', 'defender_endpoint_require_boot_integrity: false', 'require Secure Boot and a TPM 2.0'),
    'a planned boot setting with nothing remaining': ('baseline', '    boot: { method: Trusted Launch, status: planned, note: Needs azurerm 5.14 or later, where KESTREL pins 4.14. The VDI pilot already confirmed Trusted Launch on dedicated hosts }',
                                                      '    boot: { method: Trusted Launch, status: planned }', 'says what remains'),
    'an engine that only scans on demand': ('baseline', '    antimalware: { engine: real_time, tamper: audit }\n    sensor: { method: "image, then onboarding script at provisioning", mode: block }\n    integrity: AIDE',
                                            '    antimalware: { engine: on_demand, tamper: audit }\n    sensor: { method: "image, then onboarding script at provisioning", mode: block }\n    integrity: AIDE', 'must run in real time'),
    'a class with no engine and no reason': ('baseline', '    antimalware: { engine: none, note: Defender for Endpoint does not run on AKS nodes. The Defender for Containers sensor\'s runtime antimalware detects malware in running containers instead (DI-5.2.5), and Microsoft maintains the node images }',
                                             '    antimalware: { engine: none }', 'says why'),
    'a passive engine outside the payload vendor hosts': ('baseline', 'note: A host with kestrel_payload_vendor runs passive, with no behavior monitoring', 'note: These hosts run passive, with no behavior monitoring', 'payload vendor hosts it applies to'),
    'behavior monitoring off on RHEL': ('defender', '    behaviorMonitoring: enabled', '    behaviorMonitoring: disabled', 'behavior monitoring and scheduled scans'),
    'unwanted applications only audited': ('defender', '      - { key: potentially_unwanted_application, value: block }', '      - { key: potentially_unwanted_application, value: audit }', 'block potentially unwanted'),
    'signatures not updated automatically': ('defender', '    automaticDefinitionUpdateEnabled: true', '    automaticDefinitionUpdateEnabled: false', 'update its signatures'),
    'every sample sent to Microsoft': ('defender', '    automaticSampleSubmissionConsent: safe', '    automaticSampleSubmissionConsent: all', 'only safe samples'),
    'Windows tamper protection only auditing': ('baseline', '    os: windows\n    antimalware: { engine: real_time, tamper: block }\n    sensor: { method: onboarding script at provisioning',
                                                '    os: windows\n    antimalware: { engine: real_time, tamper: audit }\n    sensor: { method: onboarding script at provisioning', 'must be block'),
    'tamper protection off in the tenant': ('baseline', '    windows: on\n', '    windows: off\n', 'must be on in the tenant'),
    'Windows verification skipping tamper protection': ('defender', '  - IsTamperProtected\n', '', 'verification must check tamper protection'),
    'a tamper protection owner outside Tier 0': ('baseline', '    owner: KESTREL Tier 0 Identity Administrators', '    owner: KESTREL Platform Cloud Administrators', 'must be a Tier 0 group'),
    'a change without the Security Team': ('baseline', '    change_approval: Security Team', '    change_approval: Platform Team', "Security Team's approval"),
    'another group able to change it unrecorded': ('roles', 'roles: [defender/KESTREL Endpoint Responder] }', 'roles: [entra/Security Operator] }', 'interim holder with a reason'),
    'a verification that misses hosts': ('baseline', 'verification: infra/ansible/verify-endpoint-protection.yml', 'verification: infra/ansible/watch-file-integrity.yml', 'differently from onboarding'),
    'an exclusion with nothing covering it': ('baseline', "    covered_by: The management controller baseline under DI-3.2.5, on the out-of-band networks\n", '', 'what covers it'),
}
check = os.path.join(HERE, 'check.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory() as tmp:
        base, rb, de, ro = (os.path.join(tmp, f) for f in ('coverage.yaml', 'rulebase.yaml', 'defender.yml', 'roles.yaml'))
        for path, key in ((base, 'baseline'), (rb, 'rulebase'), (de, 'defender'), (ro, 'roles')):
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, ENDPOINT_RULEBASE=rb, ENDPOINT_DEFENDER=de, ENDPOINT_ROLES=ro)
        r = subprocess.run([sys.executable, check, base], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
