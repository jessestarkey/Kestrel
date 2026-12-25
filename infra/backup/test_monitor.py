"""Prove monitor.py finds every divergence and gap, and rejects a broken gap register. RC-1.7.1 and RC-1.7.2.

The report cases run the weekly comparisons on the notional exports in fixtures/ and
expect each finding. The register cases edit a copy of coverage-gaps.yaml and expect the
check to fail for its own reason.
Run from the repository root: python infra/backup/test_monitor.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, 'fixtures')
script = os.path.join(HERE, 'monitor.py')
failed = []

REPORTS = {
    'retention': (['retention', os.path.join(FIX, 'protection-export.json')], [
        '4h policy:',
        'psql-kestrel-confluence: keeps copies 14 days against 372',
        "under the DMP's 30-day records floor",
        'set by Lena Marsh on 2028-07-29',
        'stkestrelconfhomeva: runs the 24h policy, runs every 1440 minutes against 15',
        'dc-directory: locks copies 30 days against 365']),
    'coverage': (['coverage', os.path.join(FIX, 'assets-export.json'), os.path.join(FIX, 'protection-export.json')], [
        'vm-mt1-analysis-01: bound to azure-backup-vm but not protected',
        'psql-kestrel-orphan: no owning team, escalated to Asset Inventory and Discovery',
        'Security monitoring platform: 11 bound hosts, no job or export']),
}
for name, (args, wants) in REPORTS.items():
    r = subprocess.run([sys.executable, script] + args, capture_output=True, text=True)
    for w in wants:
        ok = r.returncode == 1 and w in r.stdout
        failed += [] if ok else [w]
        print(f"{'found' if ok else 'MISSING'}: {name}: {w}")
    for clean in ('psql-kestrel-dtrack', 'dc-aap-exports', 'vm-hub-fw-01'):
        if clean in r.stdout:
            failed.append(f'{name} flagged {clean}')
            print(f'WRONG: {name} flagged {clean}, which complies')

ORIG = open(os.path.join(HERE, 'coverage-gaps.yaml'), encoding='utf-8').read()
# The comment BCG-001 and BCG-002 carry since they moved to 2029-02-28 under GOV-2028-016.
MOVED = ("    # Moved from 2028-11-30 on 2028-11-30 under GOV-2028-016, with CCB-2027-129's\n"
         "    # condition, since the Platform Team's engineers were on the Arizona backups under\n"
         "    # GOV-2028-012. The November gap review (RC-1.7.2) confirmed the new date on 2028-12-07.\n")
# The comments BCG-003 and BCG-004 carry since they moved at the 2028-12 decision log review.
MOVED3 = ("    # Moved from 2028-12-31 on 2028-12-29 at the 2028-12 decision log review, with\n"
          "    # CCB-2027-129's condition. Confirming vaulted retention in US Gov Virginia falls to the\n"
          "    # Platform Team, whose engineers are on the Arizona backups, so it joins GOV-2028-016's\n"
          "    # contract engineers' work.\n")
# The comment every gap carries since the February gap review moved it to 2029-05-31.
MOVED5 = ("    # Moved from 2029-02-28 on 2029-03-06 at the February gap review (RC-1.7.2). The\n"
          "    # contract engineers came off conditions C2 and C3 on 2029-02-28 and start the bindings\n"
          "    # in April, after the CCB live confirmations.\n")
# The comment every gap carries since the May gap review moved it to 2029-07-31.
MOVED6 = ("    # Moved from 2029-05-31 on 2029-05-29 by the Platform Team lead, since the bindings\n"
          "    # tested in stage in April missed the 2029-05-26 patch window, whose change slots went\n"
          "    # to the month's security patches. The May gap review (RC-1.7.2) confirmed the new date\n"
          "    # on 2029-06-05.\n")
# The comment BCG-001 and BCG-002 carry since the July gap review moved them to 2030-02-28.
MOVED7 = ("    # Moved from 2029-07-31 on 2029-08-07 at the July gap review (RC-1.7.2). The July\n"
          "    # stage run found the veeam_jobs role builds only Windows agent jobs, while these\n"
          "    # hosts run RHEL, so the binding needs a Linux job path in the role first. The\n"
          "    # Platform Team's change slots through December went to the SIEM's Phase 4 build\n"
          "    # (DE-3.1), so the role change and the binding follow in February.\n")
# The comment BCG-003 and BCG-004 carry since the July gap review joined them to RG-001.
MOVED7D = ("    # Re-decided on 2029-08-07 at the July gap review (RC-1.7.2). Vaulted long-term\n"
           "    # retention is still unconfirmed in US Gov Virginia, so the nightly dump that\n"
           "    # closes RG-001 closes this gap too, since it keeps a monthly copy for a year. It\n"
           "    # shares RG-001's date.\n")
CASES = {
    'a coverage gap with no entry': ('  - id: BCG-002\n    kind: coverage\n    system: Data center application hosts\n', '  - id: BCG-002\n    kind: retention\n    system: Data center application hosts\n', 'register entries, not one'),
    'an entry for a system that is covered': ('    system: Security monitoring platform\n', '    system: Edge services\n', 'no longer a coverage gap'),
    'a gap with no owner': ('    disposition: bind\n    owner: Platform Team\n    ticket: Notional, in the service desk\'s backup queue\n' + MOVED + MOVED5 + MOVED6 + MOVED7 + '    due: 2030-02-28\n\n  - id: BCG-002',
                            '    disposition: bind\n    ticket: Notional, in the service desk\'s backup queue\n' + MOVED + MOVED5 + MOVED6 + MOVED7 + '    due: 2030-02-28\n\n  - id: BCG-002', 'needs an owner'),
    'a bind past its date': (MOVED3 + MOVED5 + MOVED6 + MOVED7D + '    due: 2030-03-31\n\n  - id: BCG-004', MOVED3 + MOVED5 + MOVED6 + MOVED7D + '    due: 2027-12-31\n\n  - id: BCG-004', 'clock has not passed'),
    'an exception with no acceptance': ('    disposition: bind\n    owner: Platform Team\n    ticket: Notional, in the service desk\'s backup queue\n' + MOVED3 + MOVED5 + MOVED6 + MOVED7D + '    due: 2030-03-31\n\n  - id: BCG-004',
                                        '    disposition: exception\n    owner: Platform Team\n    ticket: Notional, in the service desk\'s backup queue\n    approved_by: ISSM\n\n  - id: BCG-004', 'names its approval and its risk acceptance'),
    'a retirement with no change': ('    finding: Dependency-Track\'s database keeps 35 days of point-in-time restore, but the 4h policy keeps 12 monthly copies.\n    disposition: bind',
                                    '    finding: Dependency-Track\'s database keeps 35 days of point-in-time restore, but the 4h policy keeps 12 monthly copies.\n    disposition: retire', 'names its change request'),
    'a disposition that is not allowed': ('    finding: The 2 application hosts are bound to the 24h policy, but no Veeam job protects them yet.\n    disposition: bind',
                                          '    finding: The 2 application hosts are bound to the 24h policy, but no Veeam job protects them yet.\n    disposition: later', 'must be bind, exception, or retire'),
}
for name, (old, new, expect) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches coverage-gaps.yaml'
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'coverage-gaps.yaml')
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, script], capture_output=True, text=True, env=dict(os.environ, BACKUP_GAPS=path))
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} cases went wrong')
print(f'Every divergence and gap found, and {len(CASES)} broken registers rejected, each for its own reason')
