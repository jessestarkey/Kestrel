"""Prove the compliance report sorts each finding correctly, on a fixed date.

The sample exports in fixtures/ hold one finding in each state. The test checks the
counts, the past-due list, and that a scan finding with no ticket fails the run.
Run from the repository root: python infra/vpmp/test_compliance.py
"""
import datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compliance as C  # noqa: E402

ON = dt.date(2028, 4, 5)
tickets = json.load(open(os.path.join(HERE, 'fixtures', 'vuln-tickets.json'), encoding='utf-8'))
scan = json.load(open(os.path.join(HERE, 'fixtures', 'acas-findings.json'), encoding='utf-8'))
exceptions = [{'id': 'VEX-2028-001', 'ticket': 'VULN-405'}]
text, counts, past_due, untracked = C.report(tickets, scan, exceptions, [], ON)

checks = {
    'two RHEL findings closed on time': counts['RHEL server']['on time'] == 2,
    'the Windows finding closed late': counts['Windows server']['late'] == 1,
    'a finding due after the date stays open': counts['RHEL server']['open'] == 1,
    'two findings past due': [t['key'] for t, _ in past_due] == ['VULN-405', 'VULN-409'],
    'the covered one names its exception': dict((t['key'], x) for t, x in past_due) == {'VULN-405': 'VEX-2028-001', 'VULN-409': None},
    'the uncovered one is flagged': 'VULN-409: CVE-2028-1422 on dc-kvm-02-bmc, due 2028-03-10, not covered by an exception' in text,
    'a scan finding with no ticket is untracked': [f['host'] for f in untracked] == ['dc-dns-02'],
    'an untracked finding fails the run': C.main([os.path.join(HERE, 'fixtures', 'vuln-tickets.json'),
                                                  os.path.join(HERE, 'fixtures', 'acas-findings.json'), '--as-of', '2028-04-05',
                                                  '--out', os.devnull]) == 1,
}
failed = [k for k, ok in checks.items() if not ok]
for k, ok in checks.items():
    print(f"{'ok' if ok else 'FAILED'}: {k}")
if failed:
    sys.exit(f'{len(failed)} checks failed')
print(f'{len(checks)} report checks passed')
