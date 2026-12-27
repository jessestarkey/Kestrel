"""Prove check_wireless.py rejects a register that breaks one of its rules.

Each case edits a copy of wireless.yaml in a temporary folder and runs the check on the copy.
Run from the repository root: python infra/network/test_check_wireless.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_wireless.py')
ORIG = open(os.path.join(HERE, 'wireless.yaml'), encoding='utf-8').read()
CASES = {
    'a kind of wireless not addressed': ('  - id: cellular\n', '  - id: cellular-modems\n'),
    'a permitted kind with no connection requirement': ('    connection: Only a keyed KESTREL station and aircraft exchange frames, since a frame without a valid tag is dropped\n', ''),
    'a datalink the register lacks': ('    links: [command-uplink, telemetry-downlink]\n', '    links: [command-uplink, telemetry-downlink, payload-relay]\n'),
    'a prohibited kind with no future terms': ('    future: An approved interconnection under the Interconnection Agreement Register, since a cellular modem is a second boundary\n', ''),
    'a wireless LAN permitted': ('  - id: wireless-lan\n    permitted: false\n', '  - id: wireless-lan\n    permitted: true\n'),
    'a future wireless LAN on a shared key': ('    future: WPA3-Enterprise with EAP-TLS through', '    future: WPA3-Personal through'),
    'a component class with no radio record': ('  - { class: Launch and recovery equipment, radios: none, how: The manufacturer' + chr(39) + 's controller has no radio }\n', ''),
    'a radio kept enabled': ('  - { class: Privileged access workstations, radios: [wifi, bluetooth], how: Disabled in firmware and blocked', '  - { class: Privileged access workstations, radios: [wifi, bluetooth], how: Left on and blocked'),
    'a datalink radio on a class not permitted one': ('  - { class: Launch and recovery equipment, radios: none,', '  - { class: Launch and recovery equipment, radios: [datalink],'),
    'no Phase 2 sensor at the alternate site': ('  - { id: alt-bastille-01, site: alternate_site, phase: 2,', '  - { id: alt-bastille-01, site: alternate_site, phase: 3,'),
    'an operating site with no sensor': ('  - { id: os2-bastille-01, site: os2, phase: 3, zone: site-services, covers: As os1 }\n', ''),
    'a site sensor outside site services': ('  - { id: os1-bastille-01, site: os1, phase: 3, zone: site-services,', '  - { id: os1-bastille-01, site: os1, phase: 3, zone: stations,'),
    'more sensors than the license': ('  - { id: os2-bastille-01, site: os2, phase: 3, zone: site-services, covers: As os1 }\n',
                                      '  - { id: os2-bastille-01, site: os2, phase: 3, zone: site-services, covers: As os1 }\n  - { id: dc-bastille-03, site: data_center, phase: 2, covers: x }\n  - { id: dc-bastille-04, site: data_center, phase: 2, covers: x }\n'),
    'a license not in the register': ('license: C23\n', 'license: C99\n'),
    'a source the platform lacks': ('  source: wireless-sensors\n', '  source: rf-records\n'),
    'a detection that does not exist': ('  detection: infra/splunk/detections/wireless.yaml\n', '  detection: infra/splunk/detections/rf.yaml\n'),
    'settings from no delivery': ('  source: evidence/NE/NE-1/NE-1.8/NE-1.8.4/delivery-datalink-rf-settings.md\n', '  source: evidence/NE/NE-1/NE-1.8/NE-1.8.4/delivery-missing.md\n'),
    'a permitted radio not calibrated': ('    - component: Aircraft\n', '    - component: Airframe\n'),
    'a radio with no transmit power': ('      transmit_power: The manufacturer' + chr(39) + 's setting for KESTREL' + chr(39) + 's mission range, recorded from its settings document\n      set_by: The manufacturer, with Fleet Operations confirming it at each terminal' + chr(39) + 's acceptance\n',
                                       '      set_by: The manufacturer, with Fleet Operations confirming it at each terminal' + chr(39) + 's acceptance\n'),
    'a survey with too few triggers': ('    triggers: [an antenna change, a transmit power change, a change to the facility or its perimeter, a new operating site]\n', '    triggers: [an antenna change]\n'),
    'a survey that skips the bench': ('    first: The spares bench, in Phase 2,', '    first: Operating site 1, in Phase 3,'),
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'wireless.yaml')
open(path, 'w', encoding='utf-8').write(ORIG)
if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
    sys.exit('the unbroken register fails the check')
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches wireless.yaml'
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
