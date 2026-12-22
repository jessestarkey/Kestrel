"""Prove check_views.py rejects reports, dashboards, and detections that break its rules.

Each case copies the three folders, edits one file, and runs the check on the copies.
Run from the repository root: python infra/splunk/test_check_views.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_views.py')
DIRS = ('reports', 'dashboards', 'detections')
CASES = {
    'a report with no schedule': ('reports/network.yaml', '    schedule: "*/10 * * * *"\n', ''),
    'a panel with an unknown chart kind': ('dashboards/network-flows.yaml', '      viz: chart\n      chart: pie\n', '      viz: gauge\n      chart: pie\n'),
    'two dashboards with one id': ('dashboards/network-flows.yaml', 'id: kestrel_network_flows\n', 'id: kestrel_network_posture\n'),
    'a lookup nothing defines': ('dashboards/network-posture.yaml', '| inputlookup kestrel_firewall_rules where', '| inputlookup kestrel_firewall_rule_list where'),
    'a baseline nothing writes': ('reports/data-access.yaml', '| outputlookup kestrel_data_access_baseline.csv', '| outputlookup kestrel_data_baseline.csv'),
    'an index sources.yaml lacks': ('dashboards/network-flows.yaml', '      search: |\n        index=network source="kestrel:network-session"\n        | stats sum(bytes) AS bytes dc(dest)',
                                    '      search: |\n        index=netflow source="kestrel:network-session"\n        | stats sum(bytes) AS bytes dc(dest)'),
    'stitching without the sensors': ('reports/network.yaml', ' OR (index=corelight sourcetype="corelight_conn")', ''),
    'stitching that ignores translation': ('reports/network.yaml', 'if(isnotnull(src_translated_ip) OR isnotnull(dest_translated_ip), coalesce(src_translated_ip, src)', 'if(false(), src'),
    'stitched records collected nowhere': ('reports/network.yaml', 'collect index=network ', 'collect index=sessions '),
    'a sinkhole detection watching the wrong address': ('detections/dns-threats.yaml', 'dest_ip="10.10.30.250"', 'dest_ip="10.10.30.251"'),
    'a posture view without DoS floods': ('dashboards/network-posture.yaml', 'log_subtype="flood"', 'log_subtype="spyware"'),
    'a flow view without egress': ('dashboards/network-flows.yaml', '        | where isnull(dest_segment)\n', ''),
    'a backup view every role can open': ('dashboards/backup-posture.yaml', 'readers: [admin, user]', 'readers: ["*"]'),
    'an operations view without ingestion health': ('dashboards/security-operations.yaml', '        | inputlookup kestrel_sources where status="configured"\n        | join type=left index sourcetype [| tstats latest(_time) AS last_seen WHERE index=* earliest=-24h',
                                                    '        | inputlookup kestrel_feeds where status="configured"\n        | join type=left index sourcetype [| tstats latest(_time) AS last_seen WHERE index=* earliest=-24h'),
    'an operations view without improvement items': ('dashboards/security-operations.yaml', '        | inputlookup kestrel_improvements\n', '        | inputlookup kestrel_sources\n'),
    'a backup view without health checks': ('dashboards/backup-posture.yaml', 'rule_name="Backup health check failed"', 'rule_name="Backup job failed"'),
    'an identity view without access review completion': ('dashboards/identity-posture.yaml', '| inputlookup kestrel_access_campaigns\n', '| makeresults\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    def run():
        return subprocess.run([sys.executable, CHECK] + [os.path.join(tmp, d) for d in DIRS], capture_output=True, text=True)

    def reset():
        for d in DIRS:
            shutil.rmtree(os.path.join(tmp, d), ignore_errors=True)
            shutil.copytree(os.path.join(HERE, d), os.path.join(tmp, d))
    reset()
    if run().returncode:
        sys.exit('the unbroken files fail the check')
    for name, (rel, old, new) in CASES.items():
        reset()
        path = os.path.join(tmp, *rel.split('/'))
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
