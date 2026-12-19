"""Prove check_time.py rejects a time hierarchy that breaks one of its rules.

Each case edits a copy of the register and runs the check against the copy.
Run from the repository root: python infra/network/test_check_time.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'time.yaml')
CASES = {
    'both servers at one site': ('    site: alternate_site\n', '    site: data_center\n'),
    'a server outside its segment': ('    address: 10.30.5.4\n', '    address: 10.30.40.4\n'),
    'a server with no GNSS reference': ('    reference: GNSS\n    holdover: The appliance\'s oscillator, which carries time through a loss of GNSS\n    compares_against: [dc-time-01', '    reference: NTP\n    holdover: The appliance\'s oscillator, which carries time through a loss of GNSS\n    compares_against: [dc-time-01'),
    'no server checked against DoD': ('    compares_against: [dod-time-1, dod-time-2]\n', '    compares_against: [alt-time-01.kestrel.mil]\n'),
    'the DoD comparison on a rule that does not carry it': ('  rule: f29-time\n', '  rule: f29-dns-forwarding\n'),
    'a server comparing against an outside source': ('    compares_against: [dc-time-01.kestrel.mil]\n', '    compares_against: [pool.ntp.org]\n'),
    'no NTP between the sites': ('between_sites_rule: f19-time-between-sites\n', 'between_sites_rule: f19-datacenter-to-alternate-site\n'),
    'a polling interval past a day': ('    maxpoll: 16\n', '    maxpoll: 17\n'),
    'a client that serves time': ('    port: 0\n', '    port: 123\n'),
    'remote chrony commands left open': ('    cmdport: 0\n', '    cmdport: 323\n'),
    'a competing daemon left in place': ('    removed: [ntp, ntpsec, systemd-timesyncd]\n', '    removed: [ntp, ntpsec]\n'),
    'a PDC emulator that is not a domain controller': ('    pdc_emulator: dc-adds-01.kestrel.mil\n', '    pdc_emulator: dc-cm-01.kestrel.mil\n'),
    'members taking time by NTP': ('    member_type: NT5DS\n', '    member_type: NTP\n'),
    'a hypervisor time provider in use': ('    hypervisor_provider: disabled\n', '    hypervisor_provider: enabled\n'),
    'a group missing from the inventory': ('certificate_authorities, configmgr_site_servers', 'certificate_authorities, sccm_servers'),
    'an open class with no owner': ('    owner: Platform Team\n    due: Phase 2\n', '    due: Phase 2\n'),
    'a drift tolerance wider than half a second': ('  tolerance_ms: 500\n', '  tolerance_ms: 2000\n'),
    'a silence interval shorter than chrony polls': ('  silent_hours: 48\n', '  silent_hours: 12\n'),
    'a tracking log Splunk does not read': ('    path: /var/log/chrony/tracking.log\n', '    path: /var/log/chrony/measurements.log\n'),
    'a cloud tolerance the detection does not use': ('    tolerance_ms: 1000\n', '    tolerance_ms: 1500\n'),
}

failed = []
text = open(SRC, encoding='utf-8').read()
for name, (old, new) in CASES.items():
    assert text.count(old) == 1, f'{name}: the case no longer matches time.yaml'
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'time.yaml')
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_time.py'), path], capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken hierarchies passed the check')
print(f'{len(CASES)} broken hierarchies rejected')
