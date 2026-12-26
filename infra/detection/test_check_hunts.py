"""Prove check_hunts.py rejects a threat hunting program that breaks its rules.

Each case edits a copy of the hunt register or the CMP and runs the check on the copies.
Cases match hypothesis and hunt IDs and other stable text, never a placeholder.
Run from the repository root: python infra/detection/test_check_hunts.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'hunts.yaml': read(os.path.join(HERE, 'hunts.yaml')),
    'cmp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md')),
}
H = 'hunts.yaml'
CASES = {
    # (1) The program.
    'a quarterly program': (H, '  cadence: monthly\n', '  cadence: quarterly\n'),
    'no closure reviewer': (H, '  closure_review: ISSM\n', ''),
    'an endpoint window past what advanced hunting keeps': (H, 'queries: infra/endpoint/queries, max_window_days: 30 }', 'queries: infra/endpoint/queries, max_window_days: 90 }'),
    'a query folder that does not exist': (H, 'queries: infra/detection/hunts, max_window_days', 'queries: infra/detection/hunt-queries, max_window_days'),
    'an endpoint finding kept from Endpoint Response': (H, '    endpoint: [Endpoint Response, Incident Response Plan]\n', '    endpoint: [Incident Response Plan]\n'),
    'a next hunt with no date': (H, '  next_due: 2030-07-27\n', '  next_due: DATE-PENDING-X\n'),
    # (2) Hypotheses.
    'a hypothesis nothing would refute': (H, "    refuted_by: Every station session in 30 days matches a learned Guardian link and a permitted conduit rule\n", ''),
    'a hypothesis drawn from an untracked actor': (H, '    drawn_from: [TA-02]\n', '    drawn_from: [TA-99]\n'),
    'a hypothesis on a source that does not exist': (H, '    telemetry: { sources: [cloud-data-services, object-store] }\n', '    telemetry: { sources: [cloud-data-services, data-lake] }\n'),
    'an endpoint hypothesis on a table advanced hunting lacks': (H, '    telemetry: { xdr_tables: [DeviceRegistryEvents] }\n', '    telemetry: { xdr_tables: [DeviceAutorunEvents] }\n'),
    'a ground segment hunt on an active source': (H, '    telemetry: { sources: [ground-segment, ground-segment-firewalls] }\n', '    telemetry: { sources: [ground-segment, management-controllers] }\n'),
    'an unknown area': (H, '    area: ground-segment\n', '    area: fleet\n'),
    # (3) Ranking.
    'a miss score outside its coverage band': (H, '    miss: 2\n    priority: 8\n', '    miss: 3\n    priority: 12\n'),
    'a priority that is not the product': (H, '    consequence: 3\n    miss: 4\n    priority: 12\n', '    consequence: 3\n    miss: 4\n    priority: 13\n'),
    'a backlog out of rank order': (H, 'takes AES-256 only\n    consequence: 4\n    miss: 4\n    priority: 16\n', 'takes AES-256 only\n    consequence: 2\n    miss: 4\n    priority: 8\n'),
    'a higher hypothesis skipped with no reason': (H, '    waits: The ground-segment and ground-segment-firewalls sources, which wait on the fleet' + chr(39) + 's integration\n', ''),
    # (4) Hunts.
    'a hunt of a hypothesis still open': (H, '    hypothesis: HYP-008\n', '    hypothesis: HYP-003\n'),
    'a hunt on the wrong layer': (H, '  - id: HUNT-006\n    hypothesis: HYP-007\n    layer: endpoint\n', '  - id: HUNT-006\n    hypothesis: HYP-007\n    layer: enterprise\n'),
    'an endpoint hunt past 30 days': (H, '  - id: HUNT-004\n    hypothesis: HYP-005\n    layer: endpoint\n    performed: 2029-12-14\n    by: Security Team, with the CSSP\n    window_days: 30\n',
                                      '  - id: HUNT-004\n    hypothesis: HYP-005\n    layer: endpoint\n    performed: 2029-12-14\n    by: Security Team, with the CSSP\n    window_days: 60\n'),
    'a query that does not exist': (H, 'HUNT-003-consent-and-app-credentials.spl', 'HUNT-003-consents.spl'),
    'a query reading an index the hunt did not search': (H, '    searched: { sources: [vnet-flows, clusters] }\n', '    searched: { sources: [vnet-flows] }\n    not_searched: [{ what: clusters, why: test }]\n'),
    'a query reading a table the hunt did not search': (H, '    searched: { xdr_tables: [DeviceProcessEvents, DeviceFileEvents] }\n', '    searched: { xdr_tables: [DeviceProcessEvents] }\n    not_searched: [{ what: DeviceFileEvents, why: test }]\n'),
    'telemetry skipped with no reason': (H, 'HUNT-003-consent-and-app-credentials.spl]\n    searched: { sources: [azure-control-plane, identity-risk] }\n', 'HUNT-003-consent-and-app-credentials.spl]\n    searched: { sources: [azure-control-plane] }\n'),
    'a hunt that searched a source not yet configured': (H, '    searched: { sources: [applications] }\n', '    searched: { sources: [applications, object-store] }\n'),
    'an unknown result': (H, '    result: blind-spot\n', '    result: inconclusive\n'),
    'a hunted hypothesis with no hunt': (H, '  - id: HUNT-001\n    hypothesis: HYP-001\n', '  - id: HUNT-001\n    hypothesis: HYP-004\n'),
    # (5) Conversions.
    'a signal left without a rule': (H, '    conversion:\n      kind: rule\n      rule: Kerberos service ticket issued with RC4 encryption\n', '    conversion: { kind: none }\n'),
    'a conversion to a rule that does not exist': (H, '      rule: Kerberos service ticket issued with RC4 encryption\n', '      rule: RC4 ticket seen\n'),
    'a rule the correlation register credits to another hunt': (H, '  - id: HUNT-005\n', '  - id: HUNT-015\n'),
    'a not-automatable blind spot held by no open gap': (H, '      held_by: GAP-01\n', '      held_by: GAP-07\n'),
    'a not-automatable conversion with no reason': (H, '      why: Software installs write Run values', '      note: Software installs write Run values'),
    'a finding with no incident': (H, '    result: none\n    summary: Every identifier', '    result: finding\n    summary: Every identifier'),
    'an open hunt with nothing pending': (H, '      rule: Password-protected archive created on a Windows server or workstation\n    status: closed\n', '      rule: Password-protected archive created on a Windows server or workstation\n    status: open\n'),
    # (6) CMP Section 11.
    'a CMP without the hunting program': ('cmp.md', '**Threat hunting.**', '**Hunting.**'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_hunts.py'), os.path.join(tmp, 'hunts.yaml'),
                            os.path.join(tmp, 'cmp.md')], capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_hunts.py'), os.path.join(tmp, 'hunts.yaml'),
                        os.path.join(tmp, 'cmp.md')], capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
