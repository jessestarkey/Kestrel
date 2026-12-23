"""Prove check.py rejects runbooks or a threat protection binding that break its rules.

Each case edits a copy of one file and runs the check on the copies. The runbooks page is
rendered from the edited copies, so a case fails on its own rule rather than on the page.
A last case edits the page alone.
Run from the repository root: python infra/response/test_check.py
"""
import os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import wiki  # noqa: E402


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'runbooks.yaml': read(os.path.join(HERE, 'runbooks.yaml')),
    'threat-protection.yaml': read(os.path.join(HERE, 'threat-protection.yaml')),
    'irp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')),
    'irp-reviews.yaml': read(os.path.join(HERE, 'irp-reviews.yaml')),
}
CASES = {
    'a source Splunk does not collect': ('threat-protection.yaml', '  source: platform-alerts\n', '  source: defender-portal\n'),
    'an enabled Defender plan left unbound': ('threat-protection.yaml', 'SqlServers, OpenSourceRelationalDatabases, CloudPosture, Containers, Arm, AI]', 'SqlServers, CloudPosture, Containers, Arm, AI]'),
    'a record without the alert ID': ('threat-protection.yaml', '    defender_alert_id:', '    alert_reference:'),
    'no rule for a finding the provider closes first': ('threat-protection.yaml', '    provider_closed_first:', '    provider_closed:'),
    'a pattern selecting a missing runbook': ('threat-protection.yaml', '"K8S*", runbook: CR-04', '"K8S*", runbook: CR-09'),
    'a SOAR action under no IRP row': ('threat-protection.yaml', '    irp_row: Move a cloud workload into a Panorama quarantine policy\n',
                                       '    irp_row: Quarantine any workload\n'),
    'a manual action by an unknown group': ('threat-protection.yaml', '    group: KESTREL Tier 0 Key Custodians\n', '    group: KESTREL Key Officers\n'),
    'an action with no command': ('threat-protection.yaml', '    how: az vm deallocate --ids <vm>\n', ''),
    'an unknown run mode': ('threat-protection.yaml', '    runs: pipeline\n  model-rollback:', '    runs: scheduled\n  model-rollback:'),
    'a runbook executed by no KESTREL team': ('runbooks.yaml', '    title: Model theft\n    class: ai\n    incident_type: Model theft\n    raised_by: A registry download or a serving endpoint extraction pattern outside the model\'s approved consumers\n    team: ML Team\n',
                                              '    title: Model theft\n    class: ai\n    incident_type: Model theft\n    raised_by: A registry download or a serving endpoint extraction pattern outside the model\'s approved consumers\n    team: The CSSP\n'),
    'an IRP version the IRP never issued': ('runbooks.yaml', '    irp_version: "1.11"\n    phases:\n      triage:\n        - action: incident-enrich\n        - action: dfc-alert-state\n',
                                            '    irp_version: "9.9"\n    phases:\n      triage:\n        - action: incident-enrich\n        - action: dfc-alert-state\n'),
    'a runbook with no eradicate phase': ('runbooks.yaml', '      eradicate:\n        - action: vm-deallocate\n', '      cleanup:\n        - action: vm-deallocate\n'),
    'a step invoking an unknown action': ('runbooks.yaml', '        - action: vault-secret-disable\n', '        - action: vault-purge\n'),
    'a step by an unknown group': ('runbooks.yaml', '        - by: KESTREL EDR Responders\n', '        - by: KESTREL Responders\n'),
    'a cloud runbook no finding selects': ('threat-protection.yaml', '    - { match: "KV_*", runbook: CR-05 }\n', ''),
    'an AI incident type with no runbook': ('runbooks.yaml', '    incident_type: Jailbreak abuse\n', '    incident_type: Prompt injection\n'),
    'an AI runbook for a type the IRP does not name': ('irp.md', '| Lost aircraft |', '| Aircraft lost |'),
    'an AI runbook that skips the deployment lookup': ('runbooks.yaml', '        - action: registry-lookup\n        - by: KESTREL Fleet Operations Maintainers\n          do: Treat',
                                                       '        - by: KESTREL Fleet Operations Maintainers\n          do: Treat'),
    'an IRP with no yearly review': ('irp-reviews.yaml', 'cadence: annual\n', 'cadence: when needed\n'),
    'a review trigger the IRP does not list': ('irp-reviews.yaml', '  - A change to the systems this plan covers', '  - A change to the CSSP\'s staffing'),
    'a review of a version the IRP never issued': ('irp-reviews.yaml', '    irp_version: "1.4"\n', '    irp_version: "9.8"\n'),
    'a finding with no correction': ('irp-reviews.yaml', '        correction: Points to the written runbooks and states what each set covers\n', ''),
    'a runbook older than the latest review': ('runbooks.yaml', '    irp_version: "1.11"\n    phases:\n      triage:\n        - action: incident-enrich\n        - action: dfc-alert-state\n',
                                               '    irp_version: "1.3"\n    phases:\n      triage:\n        - action: incident-enrich\n        - action: dfc-alert-state\n'),
}


def run(tmp, files, render=True):
    for name, text in files.items():
        with open(os.path.join(tmp, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    page = os.path.join(tmp, 'page.md')
    if render:
        with open(page, 'w', encoding='utf-8', newline='\n') as f:
            f.write(wiki.render(yaml.safe_load(files['runbooks.yaml']), yaml.safe_load(files['threat-protection.yaml'])))
    return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(tmp, 'runbooks.yaml'),
                           os.path.join(tmp, 'threat-protection.yaml'), os.path.join(tmp, 'irp.md'), page,
                           os.path.join(tmp, 'irp-reviews.yaml')],
                          capture_output=True, text=True)


failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        try:
            r = run(tmp, files)
        except Exception:  # a copy the renderer cannot read is a rejection too
            r = subprocess.CompletedProcess([], 1)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

with tempfile.TemporaryDirectory() as tmp:
    r = run(tmp, FILES)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
    with open(os.path.join(tmp, 'page.md'), 'a', encoding='utf-8') as f:
        f.write('\nA step added by hand.\n')
    r = run(tmp, FILES, render=False)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: a page edited by hand")
    if r.returncode == 0:
        failed.append('a page edited by hand')
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES) + 1} broken copies rejected, and the sound copies accepted')
