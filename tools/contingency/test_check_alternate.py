"""Prove check_alternate.py rejects a alternate site register or CP page that breaks one of its rules.

Each case edits a copy of the register or the CP page and runs the check on the copies.
Run from the repository root: python tools/contingency/test_check_alternate.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'alternate-site.yaml': read(os.path.join(HERE, 'alternate-site.yaml')),
    'cp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')),
}
CASES = {
    'a site 200 miles away': ('alternate-site.yaml', '  distance_miles: 260\n', '  distance_miles: 200\n'),
    'a failure domain not assessed': ('alternate-site.yaml', '    - { domain: Cloud provider control plane, data_center: None, alternate_site: None, shared: false }\n', ''),
    'a shared domain with no answer': ('alternate-site.yaml', '    - { domain: Electric utility and substation, data_center: Utility A, alternate_site: Utility B, shared: false }',
                                       '    - { domain: Electric utility and substation, data_center: Utility A, alternate_site: Utility A, shared: true }'),
    'activation by someone off the roster': ('alternate-site.yaml', '  activated_by: [Program manager, Chief engineer]\n', '  activated_by: [Program manager, Platform Team lead]\n'),
    'work seats after two days': ('alternate-site.yaml', '  work_seats_hours: 24\n', '  work_seats_hours: 48\n'),
    'an agreement with no delivery': ('alternate-site.yaml', '  delivery: evidence/RC/RC-3/RC-3.4/RC-3.4.1/delivery-facility-agreement.md\n', '  delivery: evidence/RC/RC-3/RC-3.4/RC-3.4.1/delivery-missing.md\n'),
    'a four-hour system with no standby': ('alternate-site.yaml', '  - { system: Privileged access platform, standby: The CyberArk standby vault }\n', ''),
    'a standby for no known system': ('alternate-site.yaml', '  - { system: Data center DNS,', '  - { system: Data center name service,'),
    'one-day systems with nowhere to recover': ('alternate-site.yaml', 'one_day_recovery: Recovery spokes in US Gov Arizona,', 'one_day_recovery: Recovery spokes,'),
    'only two accessibility events': ('alternate-site.yaml', '  - { event: A travel restriction keeping staff away, answer: Remote administration from the privileged access workstations at the operating sites, and the recovery spokes }\n', ''),
    'a circuit with no agreement': ('alternate-site.yaml', '  - { id: alt-a, building_entry:', '  - { id: alt-b, building_entry:'),
    'a circuit with no priority': ('alternate-site.yaml', '  - { id: dc-b, building_entry: South entry vault, priority: TSP restoration and provisioning,', '  - { id: dc-b, building_entry: South entry vault, priority: standard,'),
    'no carrier contingency plan': ('alternate-site.yaml', '  - { id: dc-a, building_entry: North entry vault, priority: TSP restoration and provisioning, contingency_plan: on file,',
                                    '  - { id: dc-a, building_entry: North entry vault, priority: TSP restoration and provisioning, contingency_plan: requested,'),
    'one building entry for both data center circuits': ('alternate-site.yaml', 'building_entry: South entry vault', 'building_entry: North entry vault'),
    'no DISA delivery': ('alternate-site.yaml', 'disa: { delivery: evidence/RC/RC-3/RC-3.4/RC-3.4.2/delivery-disa-circuits.md,', 'disa: { delivery: none,'),
    'a yearly circuit failover': ('alternate-site.yaml', '  data_center: { cadence: Periodic (Quarterly),', '  data_center: { cadence: Periodic (Annual),'),
    'a first failover inside Phase 2': ('alternate-site.yaml', 'first: 2029-01,', 'first: 2028-12,'),
    'a CP that omits priority access': ('cp.md', "- KESTREL's priority access in an area-wide emergency, ahead", "- KESTREL's access, ahead"),
    'a CP that omits an accessibility event': ('cp.md', '| A travel restriction keeping staff away |', '| Staff unable to travel |'),
    'a CP that omits TSP': ('cp.md', "CISA's Telecommunications Service Priority program", "a priority program"),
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
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_alternate.py'), os.path.join(tmp, 'alternate-site.yaml'), os.path.join(tmp, 'cp.md')],
                           capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_alternate.py'), os.path.join(tmp, 'alternate-site.yaml'), os.path.join(tmp, 'cp.md')],
                       capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
