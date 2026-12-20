"""Prove infra/access/check.py rejects a broken enforcement register, attribute feed
register, separation register, or decision point manifest. DA-1.2.2 to DA-1.2.6.

Each case edits a copy of one file and runs the check against the copies.
Run from the repository root: python infra/access/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'enforcement.yaml': os.path.join(HERE, 'enforcement.yaml'),
       'attribute-feeds.yaml': os.path.join(HERE, 'attribute-feeds.yaml'),
       'separation.yaml': os.path.join(HERE, 'separation.yaml'),
       'pdp.yaml': os.path.join(ROOT, 'infra', 'kubernetes', 'pdp', 'pdp.yaml')}
CASES = {
    'an in-scope store with no path': ('enforcement.yaml', '    stores: [aci-agent-tools]\n', '    stores: []\n'),
    'a path to a store the register lacks': ('enforcement.yaml', 'stores: [report-index, foundation-model]', 'stores: [report-index, foundation-model, partner-share]'),
    'a path with no phase': ('enforcement.yaml', '    status: phase 3\n\n# In-scope', '    status: later\n\n# In-scope'),
    'a provenance point on no path': ('enforcement.yaml', '    consumers: [report-index]\n', ''),
    'a bucket group with no subject': ('enforcement.yaml', '  catalog-scan: { team: Data Team, role: auditor,', '  catalog-scanner: { team: Data Team, role: auditor,'),
    'a subject value the schema does not admit': ('enforcement.yaml', 'mt1-workloads: { team: Mission Team 1, role: engineer', 'mt1-workloads: { team: Mission Team 1, role: workload'),
    'a decision point that fails open': ('enforcement.yaml', '  fail_mode: closed\n', '  fail_mode: open\n'),
    'a timeout the client does not use': ('enforcement.yaml', '  timeout_ms: 250\n', '  timeout_ms: 2000\n'),
    'a cluster that is not a spoke': ('enforcement.yaml', 'clusters: [mt1-prod, mt2-prod, ml-prod, plat-prod]', 'clusters: [mt1-prod, mt2-prod, ml-prod, mt3-prod]'),
    'a zone with no representative records': ('enforcement.yaml', '  kestrel-mt2-data-lake:\n', '  kestrel-mt2-data-lake-old:\n'),
    'a manifest that skips bundle verification': ('pdp.yaml', '            - --verification-key-id=kestrel-policy-bundle\n', ''),
    'a manifest on another OPA release': ('pdp.yaml', '/opa:1.4.2-static@', '/opa:1.3.0-static@'),
    'a manifest that admits every namespace': ('pdp.yaml', '              kestrel.mil/data-access-pep: "true"\n', '              kestrel.mil/team: data-team\n'),
    'a subject attribute with no feed': ('attribute-feeds.yaml', '  eligibility:\n    record:', '  clearance:\n    record:'),
    'a feed that withdraws slowly': ('attribute-feeds.yaml', 'KESTREL-DAT-Vendor-B, synchronized to Entra ID\n    events: An agreement\'s end, and the PSO\'s debriefing events, since a debriefing ends every agreement\n    withdraw_within_hours: 4', 'KESTREL-DAT-Vendor-B, synchronized to Entra ID\n    events: An agreement\'s end, and the PSO\'s debriefing events, since a debriefing ends every agreement\n    withdraw_within_hours: 24'),
    'an attribute in a mark the enrollment register uses': ('attribute-feeds.yaml', '    carried_in: extensionAttribute9\n', '    carried_in: extensionAttribute7\n'),
    'a citizenship mark that differs from enrollment': ('attribute-feeds.yaml', 'carried_in: extensionAttribute3, the citizenship mark', 'carried_in: extensionAttribute8, the citizenship mark'),
    'a flow into a row the zone may not hold': ('separation.yaml', '    lands_under: raw/\n    rows: [7]\n', '    lands_under: raw/\n    rows: [1, 7]\n'),
    'a flow to a zone that does not exist': ('separation.yaml', '    to: kestrel-ml-training\n', '    to: kestrel-ml-scratch\n'),
    'an aggregation rule on an unknown label value': ('separation.yaml', "[{ vendor: Payload Vendor A }, { vendor: Payload Vendor B }]", "[{ vendor: Payload Vendor A }, { vendor: Payload Vendor C }]"),
}

failed = []
for name, (rel, old, new) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        for k, src in SRC.items():
            shutil.copy(src, os.path.join(tmp, k))
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py')] + [os.path.join(tmp, k) for k in SRC],
                           capture_output=True, text=True, cwd=ROOT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py')], capture_output=True, text=True, cwd=ROOT)
if r.returncode:
    failed.append(f'the real registers fail: {r.stdout}')
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check: {failed}')
print(f'{len(CASES)} broken cases rejected, and the real registers accepted')
