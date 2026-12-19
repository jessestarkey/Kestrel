"""Prove check.py rejects a platform, source register, routing, or detection that breaks
one of its rules.

Each case edits a copy of one file and runs the check with the copy in its place.
Run from the repository root: python infra/splunk/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['platform.yaml', 'sources.yaml', 'routing.yaml', 'detections/platform-health.yaml', 'detections/audit-integrity.yaml',
         'detections/backup-health.yaml', 'detections/log-storage.yaml', 'detections/cssp-feed.yaml',
         'detections/network-telemetry.yaml', 'detections/training-data.yaml', 'network.yaml']
CASES = {
    'a TLS listener allowing P-256': ('platform.yaml', 'ecdh_curves: secp384r1', 'ecdh_curves: prime256v1'),
    'a syslog listener open to every network': ('sources.yaml', 'accept_from: [10.10.4.0/22, 10.30.4.0/22, 10.20.74.0/28]', 'accept_from: ["0.0.0.0/0"]'),
    'two syslog listeners on one port': ('sources.yaml', 'port: 6515,', 'port: 6514,'),
    'a logging outcome with no source': ('sources.yaml', '    outcome: DE-2.6\n', '    outcome: DE-2.7\n'),
    'a source in an undefined index': ('sources.yaml', '    index: corelight\n', '    index: zeek\n'),
    'a source with no data models': ('sources.yaml', '    data_models: [Network_Resolution]\n', '    data_models: []\n'),
    'a data model outside the CIM': ('sources.yaml', '    data_models: [Web, Intrusion_Detection]\n', '    data_models: [Web, WAF]\n'),
    'an own sourcetype with no parsing': ('sources.yaml', 'sourcetype: "kestrel:app"', 'sourcetype: "kestrel:api"'),
    'an HSM index that differs from the role': ('sources.yaml', '    index: hsm\n', '    index: pam\n'),
    'volume past the license headroom': ('sources.yaml', '    gb_per_day: 45\n', '    gb_per_day: 200\n'),
    'a sensor host whose logs no host source collects': ('sources.yaml', 'certificate_authorities, privileged_access_workstations, configmgr_site_servers', 'certificate_authorities, configmgr_site_servers'),
    'Linux inputs sent to the Windows issuing authorities': ('sources.yaml', '      except: [certificate_authorities]\n      os: linux\n      # Splunk servers', '      os: linux\n      # Splunk servers'),
    'two apps giving one host a different Security input': ('sources.yaml', '        "WinEventLog://Security": { renderXml: "true" }\n        "WinEventLog://System": { renderXml: "true" }\n        "WinEventLog://Application"', '        "WinEventLog://Security": { renderXml: "false" }\n        "WinEventLog://System": { renderXml: "true" }\n        "WinEventLog://Application"'),
    'hosts left pending without a reason': ('sources.yaml', '      reason: Their own Splunk instance would index', '      why: Their own Splunk instance would index'),
    'no PowerShell operational log': ('sources.yaml', '        "WinEventLog://Microsoft-Windows-PowerShell/Operational": { renderXml: "true" }\n', ''),
    'a host source that does not name its system': ('sources.yaml', '      os: windows\n', ''),
    'no RHEL sensor health report': ('sources.yaml', '        "monitor:///var/log/kestrel/mdatp-health.json": { sourcetype: "kestrel:mdatp:health" }\n', '        "monitor:///var/log/kestrel/mdatp.json": { sourcetype: "kestrel:mdatp:health" }\n'),
    'a replication factor past the peers': ('platform.yaml', '  replication_factor: 3\n', '  replication_factor: 4\n'),
    'an alternate site queue too small': ('platform.yaml', '    disk_queue_gb: 600\n', '    disk_queue_gb: 200\n'),
    'forwarders without acknowledgment': ('platform.yaml', 'use_ack: true', 'use_ack: false'),
    'forwarders that skip certificate checks': ('platform.yaml', '  verify_server_cert: true', '  verify_server_cert: false'),
    'a severity with no routing': ('detections/platform-health.yaml', '    severity: medium\n    security_domain: audit\n    schedule: "*/15 * * * *"\n    earliest: -15m\n', '    severity: urgent\n    security_domain: audit\n    schedule: "*/15 * * * *"\n    earliest: -15m\n'),
    'a detection with no drilldown records': ('detections/platform-health.yaml', '      search: index=_internal sourcetype=splunkd host="$peer$" earliest=-1h\n', '      search: ""\n'),
    'a detection with no suppression fields': ('detections/platform-health.yaml', '    suppress_fields: [host]\n', '    suppress_fields: []\n'),
    'a configured source with no path': ('sources.yaml', '    covered_by: [directory, hypervisors, privileged-access, management-controllers, firewalls]\n', ''),
    'a forwarder for an inventory group that does not exist': ('sources.yaml', '      groups: [kvm_hosts]', '      groups: [hypervisor_hosts]'),
    'an identity table missing from the export': ('sources.yaml', 'cloud: [AzureActivity, SigninLogs,', 'cloud: [AzureActivity, RiskyUsers, SigninLogs,'),
    'a role that does not exist': ('sources.yaml', '    role: hsm_audit\n', '    role: hsm_logging\n'),
    'coverage by a source with no path': ('sources.yaml', 'covered_by: [directory, hypervisors,', 'covered_by: [directory, cloud-data-services, hypervisors,'),
    'indexes that do not hash their records': ('platform.yaml', '  data_integrity_control: true', '  data_integrity_control: false'),
    'an object lock in governance mode': ('platform.yaml', 'mode: compliance, retention_days: 913', 'mode: governance, retention_days: 913'),
    'an object lock shorter than retention': ('platform.yaml', 'mode: compliance, retention_days: 913', 'mode: compliance, retention_days: 365'),
    'a capacity warning that disagrees with the detection': ('platform.yaml', '  warn_percent_used: 75', '  warn_percent_used: 85'),
    'no break-glass detection': ('detections/audit-integrity.yaml', '  - name: Logging platform break-glass sign-in', '  - name: Splunk admin sign-in'),
    'a source with neither data models nor a reason': ('sources.yaml', '    no_cim: Backup job results fit no CIM data model\n    # Veeam', '    # Veeam'),
    'a detection routed to a queue that does not exist': ('detections/backup-health.yaml', '    queue: platform-team-lead\n', '    queue: nobody\n'),
    'an owner-routed detection that never sets the owner queue': ('detections/backup-health.yaml', '      | eval kestrel_queue=owner_queue\n      | table job system objective severity failures', '      | table job system objective severity failures'),
    'an escalation slower than routing.yaml sets': ('detections/backup-health.yaml', 'severity="high", 30', 'severity="high", 60'),
    'an escalation to a queue that does not exist': ('routing.yaml', '    to: platform-team-lead\n', '    to: nobody\n'),
    'a severity routed to no queue': ('routing.yaml', '  low: { suppress: 24h, queue: security-team-triage }', '  low: { suppress: 24h, queue: nobody }'),
    'the platform audit kept inside KESTREL': ('platform.yaml', '  receiver: kestrel-intake.cssp.mil:9997\n  sourcetypes:', '  receiver: dc-splunk-hf-01.kestrel.mil:9997\n  sourcetypes:'),
    'configuration changes left out of the CSSP copy': ('platform.yaml', '  indexes: [_audit, _configtracker]', '  indexes: [_audit]'),
    'a CSSP copy without acknowledgment': ('platform.yaml', '_configtracker]\n  verify_receiver: true\n  wait_for_ack: true', '_configtracker]\n  verify_receiver: true\n  wait_for_ack: false'),
    'a CSSP feed without acknowledgment': ('platform.yaml', '  wait_for_ack: true\n  stall_minutes', '  wait_for_ack: false\n  stall_minutes'),
    'an object-locked copy still a pilot': ('platform.yaml', '  status: configured\n  store: NetApp StorageGRID', '  status: pilot\n  store: NetApp StorageGRID'),
    'an archive written as raw events': ('platform.yaml', '  format: ndjson', '  format: raw'),
    'logs searchable for six months': ('platform.yaml', '  searchable_days: 365', '  searchable_days: 180'),
    'a hot tier longer than the year': ('platform.yaml', '  hot_days: 90', '  hot_days: 400'),
    'headroom that shrinks the plan': ('platform.yaml', '  headroom: 1.25', '  headroom: 0.8'),
    'cold volumes too small for the year': ('platform.yaml', 'volume_tb: { hot: 24, cold: 72 }', 'volume_tb: { hot: 24, cold: 40 }'),
    'an index grown past its rendered limits': ('sources.yaml', '    gb_per_day: 35\n', '    gb_per_day: 45\n'),
    'the CSSP feed kept inside KESTREL': ('platform.yaml', '  receiver: kestrel-intake.cssp.mil:9997\n  from: indexers', '  receiver: dc-splunk-hf-01.kestrel.mil:9997\n  from: indexers'),
    'the CSSP feed limited to some indexes': ('platform.yaml', '  from: indexers\n  indexes: all', '  from: indexers\n  indexes: [azure, os]'),
    'the CSSP copy counted toward AU-11': ('platform.yaml', '  counts_toward_au11: false', '  counts_toward_au11: true'),
    'a stall detection missing an indexer': ('detections/cssp-feed.yaml', 'dc-splunk-idx-01,dc-splunk-idx-02,dc-splunk-idx-03', 'dc-splunk-idx-01,dc-splunk-idx-02'),
    'a segment no telemetry watches': ('network.yaml', '  alternate_site:\n    sources: [firewalls, network-sensors]', '  alternate_site:\n    sources: []'),
    'spokes watched by a source that carries no traffic': ('network.yaml', '  cloud_spoke:\n    sources: [vnet-flows, firewalls]', '  cloud_spoke:\n    sources: [vnet-flows, dns]'),
    'a waiting segment with no reason': ('network.yaml', '    reason: Each site\'s ground segment firewall takes', '    why: Each site\'s ground segment firewall takes'),
    'traffic expected from telemetry that waits': ('network.yaml', 'integrates in Phase 3\n    expect_traffic: false', 'integrates in Phase 3\n    expect_traffic: true'),
    'an exception for a segment that does not exist': ('network.yaml', '  dc-oob-management:\n', '  dc-oob:\n'),
    'cloud flow analytics mapped to nothing': ('sources.yaml', '  - id: vnet-flows\n', '  - id: vnet-flow-analytics\n'),
    'a silent segment detection slower than the register': ('detections/network-telemetry.yaml', 'last < relative_time(now(), "-60m")', 'last < relative_time(now(), "-120m")'),
    'a detection over a GitLab job the forwarders drop': ('detections/training-data.yaml', 'build_name="poison-screen" build_status=failed', 'build_name="poison-scan" build_status=failed'),
    'no log store change detection': ('detections/log-storage.yaml', "  - name: Change to a log store's retention, deletion, or export", "  - name: Log store change"),
}

failed = []
for name, (rel, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, 'detections'))
        for f in FILES:
            shutil.copy(os.path.join(HERE, f), os.path.join(tmp, f))
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(tmp, 'platform.yaml'),
                            os.path.join(tmp, 'sources.yaml'), os.path.join(tmp, 'routing.yaml'), os.path.join(tmp, 'detections'), os.path.join(tmp, 'network.yaml')],
                           capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
