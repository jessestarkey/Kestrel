"""Prove check_flows.py rejects a broken flow baseline or NSG rule set.

Each case writes an edited copy of flows.yaml or nsg-rules.yaml and expects the check
to fail. Run from the repository root: python infra/network/test_check_flows.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FLOWS = open(os.path.join(HERE, 'flows.yaml'), encoding='utf-8').read()
NSG = open(os.path.join(HERE, 'nsg-rules.yaml'), encoding='utf-8').read()
CASES = {
    'a spoke left unmapped': ('flows', '  vdi:\n    team: Platform', '  vdi-retired:\n    team: Platform'),
    'a flow to a subnet the spoke lacks': ('flows', '{ from: [aks], to: training, ports: [ssl], serves: Model training cluster }', '{ from: [aks], to: gpu-pool, ports: [ssl], serves: Model training cluster }'),
    'a flow serving no named component': ('flows', '{ from: [pool-platform, pool-developer, pool-ml, pool-cssp, pool-vendor, image-build], to: private-endpoints, ports: [ssl], serves: VDI host pools }', '{ from: [pool-platform, pool-developer, pool-ml, pool-cssp, pool-vendor, image-build], to: private-endpoints, ports: [ssl], serves: Remote desktops }'),
    'a dev/test app reaching prod': ('flows', "        ingress: [analyst-portal]\n        egress:\n          - { to: ml-devtest-aks, ports: [ssl] }", "        ingress: [analyst-portal]\n        egress:\n          - { to: ml-prod, ports: [ssl] }"),
    'Mission Team 1 reaching Mission Team 2\'s zone': ('flows', "        egress:\n          - { to: llm-assistant, ports: [app] }\n          - { to: private-endpoints, ports: [ssl] }\n          - { to: dc-mt1-data-lake, ports: [ssl] }", "        egress:\n          - { to: llm-assistant, ports: [app] }\n          - { to: private-endpoints, ports: [ssl] }\n          - { to: dc-mt2-data-lake, ports: [ssl] }"),
    'an app reaching one that does not admit it': ('flows', '        ingress: [llm-assistant]\n        egress:\n          - { to: private-endpoints, ports: [ssl] }\n          - { to: ml-prod-ai-gateway, ports: [ssl] }', '        ingress: [analyst-portal]\n        egress:\n          - { to: private-endpoints, ports: [ssl] }\n          - { to: ml-prod-ai-gateway, ports: [ssl] }'),
    'an app reaching a subnet no flow opens': ('flows', "      - name: detection-serving\n        serves: Detection model serving\n        ingress: [gateway]\n        egress:\n          - { to: private-endpoints, ports: [ssl] }", "      - name: detection-serving\n        serves: Detection model serving\n        ingress: [gateway]\n        egress:\n          - { to: private-endpoints, ports: [postgres] }"),
    'an app reaching a segment no firewall rule allows': ('flows', "      - name: service-desk\n        serves: Service desk platform\n        ingress: [gateway, confluence]\n        egress:\n          - { to: private-endpoints, ports: [ssl] }", "      - name: service-desk\n        serves: Service desk platform\n        ingress: [gateway, confluence]\n        egress:\n          - { to: dc-tier0, ports: [ldap] }"),
    'an app admitting a stranger': ('flows', '        ingress: [analyst-portal]\n        egress:\n          - { to: report-index, ports: [app] }', '        ingress: [partner-api]\n        egress:\n          - { to: report-index, ports: [app] }'),
    'a contract joining the two teams\' zones': ('flows', '      provider: dc-mt1-data-lake\n      consumers: [dc-ml-training-zone]', '      provider: dc-mt1-data-lake\n      consumers: [dc-ml-training-zone, dc-mt2-data-lake]'),
    'a reachable segment with no contract': ('flows', '      provider: dc-mt2-data-lake\n      consumers: [dc-ml-training-zone]', '      provider: dc-mt2-data-lake\n      consumers: [dc-app-hosts]'),
    'a contract naming an unknown segment': ('flows', '      provider: dc-oob-management\n      consumers: [dc-tier0]', '      provider: dc-oob-management\n      consumers: [dc-tier0, dc-lab]'),
    'an NSG rule tracing to nothing': ('nsg', '- name: fw-f42-key-import-tcp\n  priority: 300', '- name: allow-anything-tcp\n  priority: 300'),
    'an NSG rule citing a firewall rule that does not admit the spoke': ('nsg', '- name: fw-f7-edge-to-mission-prod-tcp', '- name: fw-f9-f16-mission-to-models-tcp'),
    'a vault with no deny rule': ('nsg', '- name: vault-kv-kestrel-mt1-prod-deny-any', '- name: vault-kv-kestrel-mt1-prod-dropped'),
    'a vault denied after a wider rule could admit it': ('nsg', '- name: vault-kv-kestrel-plat-prod-deny-any\n  priority: 103', '- name: vault-kv-kestrel-plat-prod-deny-any\n  priority: 399'),
    'a vault admitting a source outside its spoke': ('nsg', '- name: vault-kv-kestrel-mt1-prod-admit-tcp\n  priority: 100\n  protocol: Tcp\n  sources:\n', '- name: vault-kv-kestrel-mt1-prod-admit-tcp\n  priority: 100\n  protocol: Tcp\n  sources:\n  - 10.20.16.0/24\n'),
}
failed = []
for name, (which, old, new) in CASES.items():
    orig = FLOWS if which == 'flows' else NSG
    assert orig.count(old) >= 1, f'{name}: the case no longer matches {which}'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(orig.replace(old, new, 1))
    args = [f.name] if which == 'flows' else [os.path.join(HERE, 'flows.yaml'), f.name]
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_flows.py')] + args, capture_output=True, text=True)
    os.unlink(f.name)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}: {r.stdout.strip().splitlines()[0] if r.stdout.strip() else ''}")
if failed:
    sys.exit(f'{len(failed)} broken baselines passed the check')
print(f'{len(CASES)} broken baselines rejected')
