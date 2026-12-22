"""Prove check_ot_devices.py rejects a broken OT device identity register.

Each case writes an edited copy of ot-devices.yaml and expects the check to fail.
Run from the repository root: python infra/identity/test_check_ot_devices.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'ot-devices.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'an OT class left out': ('  - class: Launch and recovery equipment\n', '  - class: Launch equipment\n'),
    'an exclusion with no reason': ('    excluded: Its servers are ordinary', '    excluded: ""\n    note: Its servers are ordinary'),
    'a default left in place': ('        disposition: removed\n', '        disposition: accepted\n'),
    'a default with no how': ('        how: The station\'s baseline disables the account, and a vendor engineer works only through the brokered maintenance path\n', ''),
    'a shared replacement password': ('        how: A unique password per controller, vaulted, so no two controllers share one', '        how: One maintenance password for every controller, vaulted'),
    'a vault privileged.yaml does not build': ('  safe: KESTREL-GroundSegment', '  safe: KESTREL-Fleet'),
    'a zone the zone model lacks': ('    zone: launch-recovery\n', '    zone: launch-pad\n'),
    'too few network signals': ('      signals: [mac-registration, switch-port-binding, zone-placement]\n      why: The firewall', '      signals: [zone-placement, traffic-fingerprint]\n      why: The firewall'),
    'no zone placement': ('      signals: [mac-registration, switch-port-binding, traffic-fingerprint, zone-placement]\n      why: The fixed controller', '      signals: [mac-registration, switch-port-binding, traffic-fingerprint]\n      why: The fixed controller'),
    'an unknown signal': ('      signals: [mac-registration, switch-port-binding, traffic-fingerprint, zone-placement]\n      why: A switch', '      signals: [mac-registration, switch-port-binding, zone-placement, vendor-says-so]\n      why: A switch'),
    'a certificate profile that does not exist': ("    identity: { kind: certificate, profile: aircraft-station, enrolled_by: The manufacturer's loading tool, in a maintenance window }\n  - class: Ground control stations", "    identity: { kind: certificate, profile: fleet-device, enrolled_by: The manufacturer's loading tool, in a maintenance window }\n  - class: Ground control stations"),
    'a certificate profile renewed outside a window': ("    identity: { kind: certificate, profile: aircraft-station, enrolled_by: The manufacturer's loading tool, in a maintenance window }\n  - class: Ground control stations", "    identity: { kind: certificate, profile: device-8021x, enrolled_by: The manufacturer's loading tool, in a maintenance window }\n  - class: Ground control stations"),
    'an unknown identity kind': ('    identity: { kind: datalink-key,', '    identity: { kind: shared-secret,'),
    'two devices with one address': ('mac: "02:4b:53:00:07:02"', 'mac: "02:4b:53:00:07:01"'),
    'a globally administered placeholder address': ('mac: "02:4b:53:00:01:01"', 'mac: "00:4b:53:00:01:01"'),
    'a device with no remediation record': ('switch_port: bench-sw-01 Gi1/0/3, remediated: 2028-08-04 }', 'switch_port: bench-sw-01 Gi1/0/3 }'),
    'a device with no switch port': ('mac: "02:4b:53:00:02:01", switch_port: bench-sw-01 Gi1/0/2,', 'mac: "02:4b:53:00:02:01",'),
    'a device of the disconnected workstation': ('  - { id: gs-spares-nios-02, class: Operating site services,', '  - { id: gs-spares-nios-02, class: Payload processing workstation,'),
    'a connected class with no device on the bench': ('  - { id: spare-gdt-01, class: Command and payload datalinks, mac: "02:4b:53:00:04:01", switch_port: bench-sw-01 Gi1/0/4, remediated: 2028-08-04 }\n', ''),
    'a gateway class that holds no certificate': ('      through: Ground control stations\n', '      through: Ground segment network\n'),
    'a gateway over a conduit that does not reach the zone': ('      conduit: C2\n', '      conduit: C3\n'),
    'a gateway credential with no rotation kind': ('      rotation: gateway-credential\n', '      rotation: whenever\n'),
    'a device that cannot authenticate with no gateway': ('    self_authenticates: false\n    gateway:\n      through:', '    self_authenticates: false\n    proxy:\n      through:'),
    'rotation outside the window days': ('    execution_days: [Tue]\n', '    execution_days: [Tue, Fri]\n'),
    'rotation outside the window hours': ('    to_hour: 6\n', '    to_hour: 9\n'),
    'rotation on no window': ('  window: maintenance-window\n', '  window: weekend\n'),
    'a password interval over 90 days': ('    interval_days: 90\n    execution_days', '    interval_days: 180\n    execution_days'),
    'no change after checkout': ('    after_checkout: true\n', '    after_checkout: false\n'),
    'a password living two windows past its interval': ('kind: replaced-default, by: The CPM on the platform above, interval_days: 90, max_days: 97 }', 'kind: replaced-default, by: The CPM on the platform above, interval_days: 90, max_days: 104 }'),
    'a certificate outliving its profile': ('interval_days: 640, max_days: 730 }', 'interval_days: 640, max_days: 1095 }'),
    'a detection that does not exist': ('  file: infra/splunk/detections/ot-device-identity.yaml', '  file: infra/splunk/detections/ot-devices.yaml'),
}
failed = []
# Copies are written outside the repository, so a killed run leaves nothing behind.
tmp = tempfile.mkdtemp()
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches ot-devices.yaml'
        path = os.path.join(tmp, 'ot-devices.yaml')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_devices.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
