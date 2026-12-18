"""Prove check_alert_retention.py rejects a broken alert retention setting.

Each case edits a copy of platform.yaml and runs the check on the copy. The rendered apps
stay as committed, so a case that changes what render.py would write is also caught as
out of date.
Run from the repository root: python infra/splunk/test_check_alert_retention.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'platform.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'alerts kept only as long as the logs': ('  searchable_days: 1095\n', '  searchable_days: 365\n'),
    'alerts kept two years': ('  searchable_days: 1095\n', '  searchable_days: 730\n'),
    'a review cadence the board does not know': ('  review: Periodic (Annual)\n', '  review: Annually\n'),
    'an alert index with no planned volume': ('  gb_per_day: { notable: 1, risk: 1, kestrel_alert_records: 1 }', '  gb_per_day: { notable: 1, kestrel_alert_records: 1 }'),
    'alert volume the indexers cannot hold': ('  gb_per_day: { notable: 1, risk: 1, kestrel_alert_records: 1 }', '  gb_per_day: { notable: 400, risk: 1, kestrel_alert_records: 1 }'),
    'an archive that runs weekly': ('  archive_schedule: "15 1 * * *"\n', '  archive_schedule: "15 1 * * 0"\n'),
    'a record without its disposition': ('window_start, window_end, disposition, disposition_reason', 'window_start, window_end, disposition_reason'),
    'a record field the report never sets': ('analyst, incident_record]', 'analyst, incident_record, ticket_number]'),
    'an archive written to another index': ('  records_index: kestrel_alert_records\n', '  records_index: summary\n'),
    'an object-locked copy that skips some indexes': ('  route: ingest-actions-clone\n  indexes: all\n', '  route: ingest-actions-clone\n  indexes: [azure]\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'platform.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches platform.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_alert_retention.py'), path], capture_output=True, text=True)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if r.returncode == 0:
            failed.append(name)
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
