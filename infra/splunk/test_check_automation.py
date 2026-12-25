"""Prove check_automation.py rejects automation that breaks its rules. DE-3.1.4.

Each case copies the automation file, the routing file, the detections, the rendered
searches, and the IRP into a temporary folder outside the repository, edits one, and runs
the check on the copies.
Run from the repository root: python infra/splunk/test_check_automation.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_automation.py')
SOURCES = {
    'automation.yaml': os.path.join(HERE, 'automation.yaml'),
    'routing.yaml': os.path.join(HERE, 'routing.yaml'),
    'savedsearches.conf': os.path.join(HERE, 'apps', 'kestrel_detections', 'default', 'savedsearches.conf'),
    'irp.md': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'),
}
CASES = {
    'isolation allowed before an analyst': ('automation.yaml', '  notify:\n', '  isolate:\n    does: Isolate the host\n    irp_row: Enrich an alert, open a ticket, or send a notification\n  notify:\n'),
    'an action under a row the IRP lacks': ('automation.yaml', '  tag:\n    does: Tag the finding with its ATT&CK techniques, its playbook label, and any matching CSSP advisory, so analysts can filter the queue\n    irp_row: Enrich an alert, open a ticket, or send a notification\n',
                                            '  tag:\n    does: Tag the finding with its ATT&CK techniques, its playbook label, and any matching CSSP advisory, so analysts can filter the queue\n    irp_row: Tag a finding\n'),
    'an action under a disruptive row': ('automation.yaml', '  ticket:\n    does: Open a triage request in Jira Service Management\'s Security Triage queue, linked to the finding, or add the finding to an open request for the same entity\n    irp_row: Enrich an alert, open a ticket, or send a notification\n',
                                         '  ticket:\n    does: Open a triage request in Jira Service Management\'s Security Triage queue, linked to the finding, or add the finding to an open request for the same entity\n    irp_row: Suspend a workload or AI agent identity\n'),
    'a playbook taking a held action': ('automation.yaml', '    actions: [enrich, tag, suppress, declare, ticket, summarize]\n', '    actions: [enrich, tag, suppress, declare, ticket, summarize, disable-account]\n'),
    'a record declared before it is enriched': ('automation.yaml', '    actions: [enrich, tag, suppress, declare, ticket, summarize]\n', '    actions: [declare, enrich, tag, suppress, ticket, summarize]\n'),
    'critical findings never declared': ('automation.yaml', '    actions: [enrich, tag, suppress, declare, ticket, notify, summarize]\n', '    actions: [enrich, tag, suppress, ticket, notify, summarize]\n'),
    'a record without its discovered time': ('automation.yaml', '  record_fields: [discovered, opened,', '  record_fields: [opened,'),
    'an enrichment field with no source': ('automation.yaml', '    segment: { source: The kestrel_network_segments lookup, by the entity\'s address,', '    segment: {'),
    'an empty owner left blank': ('automation.yaml', '    owner: { source: Assets, the asset\'s owner attribute, on_missing: Opens an inventory defect in the Platform Team\'s Assets queue, and names', '    owner: { source: Assets, the asset\'s owner attribute, on_missing: Left blank, and names'),
    'no containment disposition on the record': ('automation.yaml', '    containment_disposition: {', '    containment_dispositions: {'),
    'a platform that closes on its own': ('automation.yaml', 'direction: two-way, closes_with_record: true }\n      soar:', 'direction: two-way, closes_with_record: false }\n      soar:'),
    'the provider as sync master': ('automation.yaml', '    master: Jira Service Management\n', '    master: Splunk SOAR\n'),
    'a severity with no playbook': ('automation.yaml', '    severities: [low, informational]\n', '    severities: [low]\n'),
    'a severity with two playbooks': ('automation.yaml', '    severities: [medium]\n', '    severities: [medium, high]\n'),
    'a fleet index left to automation': ('automation.yaml', '  indexes: [ot]\n', '  indexes: []\n'),
    'a fleet detection sent to SOAR': ('automation.yaml', '  files: [ot-authentication.yaml, ', '  files: ['),
    'a summary before the triage request opens': ('automation.yaml', '    actions: [enrich, tag, suppress, declare, ticket, summarize]\n', '    actions: [enrich, tag, suppress, declare, summarize, ticket]\n'),
    'low findings summarized': ('automation.yaml', '    actions: [enrich, tag, suppress]\n', '    actions: [enrich, tag, suppress, ticket, summarize]\n'),
    'a summary under a use case with no scope': ('automation.yaml', '  use_case: AIUC-006\n', '  use_case: AIUC-007\n'),
    'a summary under a prompt the inventory lacks': ('automation.yaml', '  prompt: PRM-001\n', '  prompt: PRM-099\n'),
    'a summary scope that may act': ('automation.yaml', '    recommend: One search', '    contain: Isolate the host\n    recommend: One search'),
    'a summary service that does not exist': ('automation.yaml', '  service: infra/splunk/triage.py\n', '  service: infra/splunk/nowhere.py\n'),
    'a rendered detection with no SOAR action': ('savedsearches.conf', 'action.sendtophantom = 1\n', 'action.sendtophantom = 0\n'),
    'an IRP whose enrichment row needs approval': ('irp.md', '| Enrich an alert, open a ticket, or send a notification | None | Unattended |', '| Enrich an alert, open a ticket, or send a notification | None | Security Team approval in the playbook |'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        shutil.rmtree(os.path.join(tmp, 'detections'), ignore_errors=True)
        shutil.copytree(os.path.join(HERE, 'detections'), os.path.join(tmp, 'detections'))
        for name, src in SOURCES.items():
            shutil.copyfile(src, os.path.join(tmp, name))

    def run():
        paths = [os.path.join(tmp, n) for n in ('automation.yaml', 'routing.yaml', 'detections', 'savedsearches.conf', 'irp.md')]
        return subprocess.run([sys.executable, CHECK] + paths, capture_output=True, text=True)

    reset()
    if run().returncode:
        sys.exit('the unbroken files fail the check')
    for name, (rel, old, new) in CASES.items():
        reset()
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        if rel == 'savedsearches.conf':
            assert old in text, f'{name}: the case no longer matches {rel}'
            text = text.replace(old, new, 1)
        else:
            assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
            text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
