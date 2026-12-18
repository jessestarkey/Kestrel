"""Prove check.py rejects a broken configuration monitoring register. DI-4.3.1 to DI-4.6.2.

Each case edits a copy of monitoring.yaml and expects the check to fail.
Run from the repository root: python infra/drift/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(HERE, 'monitoring.yaml')

# (old text, new text)
CASES = {
    'a platform class no monitor watches': ('monitor, service-bus, app-service]', 'monitor, app-service]'),
    'a class watched twice': ('    classes: [storage, sql, postgresql]', '    classes: [storage, sql, postgresql, key-vault]'),
    'storage watching encryption': ('    areas: [network, logging]', '    areas: [network, encryption, logging]'),
    'a mechanism-held area with no catcher': ('  postgresql.network: [plan, defender]\n', ''),
    'a catcher the register does not know': ('  monitor.network: [plan]\n', '  monitor.network: [hope]\n'),
    'a stale not-by-policy entry': ('  app-service.logging: [plan]\n', '  app-service.logging: [plan]\n  key-vault.network: [plan]\n'),
    'a reader that does not exist': ('readers: [policy-states, defender-assessments, cluster-runtime]', 'readers: [policy-states, machine-configuration, cluster-runtime]'),
    'a missing query file': ('    query: infra/drift/queries/resource-properties.kql', '    query: infra/drift/queries/resource-settings.kql'),
    'a compute baseline that does not exist': ('baseline: infra/ansible/roles/stig_windows,', 'baseline: infra/ansible/roles/stig_windows2022,'),
    'a detection that does not exist': ('    detections: [High configuration finding, Storage service drifted from its baseline]', '    detections: [High configuration finding, Storage drift]'),
    'no stale-job detection': ('  stale_detection: Configuration drift job stale', '  stale_detection: Drift job silent'),
    'a result file no source reads': ('  result_file: /var/log/kestrel/configuration-drift.json', '  result_file: /var/log/kestrel/drift.json'),
    'a severity routed to a queue that does not exist': ('  medium: { fix_within_hours: 168, queue: asset-owners,', '  medium: { fix_within_hours: 168, queue: team-owners,'),
    'a high finding the Security Team hears of late': ('  high: { fix_within_hours: 24, queue: security-team-on-call, security_team_at_once: true }', '  high: { fix_within_hours: 24, queue: security-team-on-call, security_team_at_once: false }'),
    'a deadline apart from CMP Section 6': ('  low: { fix_within_hours: 720,', '  low: { fix_within_hours: 1440,'),
    'the critical rule after another': ('  - { severity: critical, when:', '  - { severity: low, when: "nothing" }\n  - { severity: critical, when:'),
    'services held to another baseline': ('    baseline: infra/network/service-restriction.yaml', '    baseline: infra/network/nsg-rules.yaml'),
    'a high-risk class the segment plan lacks': ('high_risk_classes: [dmz, tier0]', 'high_risk_classes: [dmz, tier0, crown-jewels]'),
    'prompt logging not checked': ('capability: ContentLogging, expected: "false"', 'capability: ContentLogging, expected: "true"'),
    'a monitor on no dashboard': ('    monitors: [compute, services]', '    monitors: [compute]'),
    'dashboards hidden from the CSSP': ('  audience: [Platform Team, Security Team, PMO ISSE, CSSP]', '  audience: [Platform Team, Security Team, PMO ISSE]'),
}

r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), REG], capture_output=True, text=True)
assert r.returncode == 0, f'check.py fails on the committed register: {r.stdout}'
text = open(REG, encoding='utf-8').read()
failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, (old, new) in CASES.items():
        assert text.count(old) == 1, f'{name}: the case no longer matches the register'
        p = os.path.join(tmp, 'monitoring.yaml')
        open(p, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), p], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
