"""Prove check_nac.py rejects a register that breaks one of its rules.

Each case edits a copy of nac.yaml in a temporary folder and runs the check on the copy.
Run from the repository root: python infra/network/test_check_nac.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_nac.py')
ORIG = open(os.path.join(HERE, 'nac.yaml'), encoding='utf-8').read()
CASES = {
    'a site with no policy service node': ('  - { id: alt-ise-01, site: alternate_site, segment: alt-infrastructure, roles: [secondary-admin, monitoring, policy-service], phase: 2 }\n',
                                           '  - { id: alt-ise-01, site: alternate_site, segment: alt-infrastructure, roles: [secondary-admin, monitoring], phase: 2 }\n'),
    'a site node built after its enforcement': ('  - { id: gs-bench-ise-01, site: bench, zone: site-services, roles: [policy-service], phase: 2 }\n',
                                                '  - { id: gs-bench-ise-01, site: bench, zone: site-services, roles: [policy-service], phase: 3 }\n'),
    'an unregistered bench node': ('  - { id: gs-bench-ise-01, site: bench,', '  - { id: gs-bench-ise-09, site: bench,'),
    'a ground segment node outside site services': ('  - { id: os1-ise-01, site: os1, zone: site-services,', '  - { id: os1-ise-01, site: os1, zone: stations,'),
    'PEAP accepted': ('  refused: [pap, chap, ms-chap-v1, ms-chap-v2, eap-md5, leap, peap, eap-fast, eap-ttls, teap]\n',
                      '  refused: [pap, chap, ms-chap-v1, ms-chap-v2, eap-md5, leap, eap-fast, eap-ttls, teap]\n'),
    'EAP-TLS not accepted': ('eap_tls: true', 'eap_tls: false'),
    'a certificate profile the PKI lacks': ('  certificate_profiles: [device-8021x, aircraft-station]\n', '  certificate_profiles: [device-8021x, aircraft-station, device-legacy]\n'),
    'a profile without client authentication': ('  certificate_profiles: [device-8021x, aircraft-station]\n', '  certificate_profiles: [device-8021x, aircraft-station, code-signing]\n'),
    'a data center segment left out': ('dc-app-hosts, dc-backup, it-ot-dmz]\n', 'dc-app-hosts, it-ot-dmz]\n'),
    'a zone left out at a site': ('    points: As os1, on that site' + chr(39) + 's core switch\n    zones: [aircraft-datalinks, stations, launch-recovery, site-services]\n',
                                  '    points: As os1, on that site' + chr(39) + 's core switch\n    zones: [aircraft-datalinks, stations, site-services]\n'),
    'an open-mode point': ('    points: The site switch' + chr(39) + 's host-facing ports\n    segments: [alt-infrastructure, alt-tier0, alt-backup]\n    mode: closed\n',
                           '    points: The site switch' + chr(39) + 's host-facing ports\n    segments: [alt-infrastructure, alt-tier0, alt-backup]\n    mode: open\n'),
    'several hosts on one port': ('    points: bench-sw-01' + chr(39) + 's device ports, Gi1/0/1 to Gi1/0/8\n    zones: [aircraft-datalinks, stations, launch-recovery, site-services]\n    mode: closed\n    host_mode: single-host\n',
                                  '    points: bench-sw-01' + chr(39) + 's device ports, Gi1/0/1 to Gi1/0/8\n    zones: [aircraft-datalinks, stations, launch-recovery, site-services]\n    mode: closed\n    host_mode: multi-auth\n'),
    'the bench enforced late': ('    points: bench-sw-01' + chr(39) + 's device ports, Gi1/0/1 to Gi1/0/8\n', '    points: bench-sw-01' + chr(39) + 's device ports, Gi1/0/1 to Gi1/0/8\n    phase: 3\n'),
    'a posture requirement dropped': ('    - id: endpoint-protection\n', '    - id: endpoint-sensor\n'),
    'a posture requirement with no source': ('      source: The VPMP' + chr(39) + 's tier deadlines, read from the vulnerability findings each day\n', ''),
    'a posture grace period': ('  grace_minutes: 0\n', '  grace_minutes: 30\n'),
    'a network class left out of MAB': ('    - { class: Launch and recovery equipment, why: The fixed controller has no supplicant and no credential store }\n', ''),
    'a certificate class admitted by MAB': ('  classes:\n    - { class: Launch', '  classes:\n    - { class: Ground control stations, why: x }\n    - { class: Launch'),
    'MAB without port binding': ('  port_binding: required\n', '  port_binding: preferred\n'),
    'a ground segment quarantine with a path out': ('    ground_segment: [The site' + chr(39) + 's ISE policy service node]\n',
                                                     '    ground_segment: [The site' + chr(39) + 's ISE policy service node, The site resolvers]\n'),
    'a quarantine with no profile': ('  profile: KESTREL-Quarantine\n', ''),
    'a detection that does not exist': ('  detections: [infra/splunk/detections/network-admission.yaml, infra/splunk/detections/ot-admission.yaml]\n',
                                        '  detections: [infra/splunk/detections/network-admission.yaml, infra/splunk/detections/nac.yaml]\n'),
    'a source the platform lacks': ('  source: network-admission\n', '  source: ise-records\n'),
    'a license not in the register': ('license: C09\n', 'license: C99\n'),
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'nac.yaml')
open(path, 'w', encoding='utf-8').write(ORIG)
if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
    sys.exit('the unbroken register fails the check')
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches nac.yaml'
    open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
os.remove(path)
os.rmdir(tmp)
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
