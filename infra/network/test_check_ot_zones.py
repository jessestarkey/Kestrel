"""Prove check_ot_zones.py rejects a zone model that breaks a rule.

Each case edits a copy of ot-zones.yaml, written beside the real file, and runs the check
on it. The real file is never changed.
Run from the repository root: python infra/network/test_check_ot_zones.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ot-zones.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'a zone below its consequence': ("    consequence: aircraft\n    sl_t: 3\n    octet: 3", "    consequence: aircraft\n    sl_t: 2\n    octet: 3"),
    'a level IEC 62443 does not define': ("  site-operations: { sl_t: 2,", "  site-operations: { sl_t: 5,"),
    'a site outside the operating range': ("    range: 10.40.16.0/20", "    range: 10.50.16.0/20"),
    'two sites overlapping': ("    range: 10.40.16.0/20", "    range: 10.40.0.0/20"),
    'a zone moved off its segment': ("    octet: 4", "    octet: 6"),
    'a DMZ component outside the DMZ': ("      range: 10.10.200.48/28", "      range: 10.10.201.48/28"),
    'a hub rule the rule base lacks': ("hub_rules: [f3-staging-to-data-lake,", "hub_rules: [f3-staging-to-the-lake,"),
    'a DMZ rule outside a tunnel conduit': ("    name: Site conduit to the IT/OT DMZ\n    sl_t: 3\n    tunnel: true", "    name: Site conduit to the IT/OT DMZ\n    sl_t: 3"),
    'a DMZ rule naming no component': ("to: it-ot-dmz, dmz_component: it-ot-dmz-relays, applications: [ssl]", "to: it-ot-dmz, applications: [ssl]"),
    'a command application sent to the DMZ': ("dmz_component: it-ot-dmz-staging, applications: [ssh], flows: [F3, F6]", "dmz_component: it-ot-dmz-staging, applications: [ssh, kestrel-uas-command], flows: [F3, F6]"),
    'an unclassified application': ("applications: [dns, ntp, radius]", "applications: [dns, ntp, radius, snmp]"),
    'a flow the system description lacks': ("applications: [kestrel-uas-command], flows: [F1]", "applications: [kestrel-uas-command], flows: [F99]"),
    'an intra-site conduit that says nothing': ("    carries: Launch and recovery sequencing between a station and the launcher, inside the site\n", ""),
    'a conduit below a zone it joins': ("    name: Station to datalink\n    sl_t: 3", "    name: Station to datalink\n    sl_t: 2"),
    'the reserved zone reached by an active conduit': ("    name: Station to payload processing workstation, reserved\n    sl_t: 3\n    active: false\n", "    name: Station to payload processing workstation, reserved\n    sl_t: 3\n"),
    'a tunnel routing beyond the DMZ': ("  routes: [10.10.200.0/24]", "  routes: [10.10.0.0/16]"),
    'a tunnel without ESP': ("  protocols: [ike, ipsec-esp]", "  protocols: [ike]"),
    'recordings carried as cleartext': ("dmz_component: it-ot-dmz-staging, applications: [ssh], flows: [F3, F6]", "dmz_component: it-ot-dmz-staging, applications: [ssh, web-browsing], flows: [F3, F6]"),
    'a rule the detection does not name': ("{ name: c2-launch-control,", "{ name: c2-launcher-control,"),
    'a Guardian alert no detection reads': ("guardian_alerts: [VI:NEW-LINK,", "guardian_alerts: [VI:NEW-ARP, VI:NEW-LINK,"),
    'two conduit rules sharing a name': ("{ name: c1-telemetry-downlink,", "{ name: c1-command-uplink,"),
}

failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case does not match ot-zones.yaml exactly once'
    fd, path = tempfile.mkstemp(suffix='.yaml', dir=HERE)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_zones.py'), path], capture_output=True, text=True)
    finally:
        os.remove(path)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_zones.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real model')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken models rejected, and the real one accepted')
