"""Prove check_segments.py rejects a segment plan that breaks a rule.

The check reads the rule base and spoke files from the repository, so each broken copy
runs in place of the real file, which is restored afterward.
Run from the repository root: python infra/network/test_check_segments.py
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'segments.yaml')
ORIG = open(PATH, encoding='utf-8').read()
CASES = {
    'an out-of-band network sending logs elsewhere': ('    sends_logs_to: dc-security-monitoring\n\n  # Alternate', '    sends_logs_to: dc-app-hosts\n\n  # Alternate'),
    'overlapping segments':('    range: 10.10.22.0/24', '    range: 10.10.21.128/25'),
    'a segment outside its site': ('    range: 10.30.40.0/24', '    range: 10.10.70.0/24'),
    'a data lake reachable from the other team': ('reachable_from: [mt1-devtest, mt1-prod, dc-ml-training-zone]', 'reachable_from: [mt1-devtest, mt1-prod, mt2-prod, dc-ml-training-zone]'),
    'an out-of-band network reachable from a spoke': ("    holds: Management interfaces of every device in the data center\n    out_of_band: true\n    reachable_from: [privileged-access-platform]",
                                                      "    holds: Management interfaces of every device in the data center\n    out_of_band: true\n    reachable_from: [privileged-access-platform, plat-prod]"),
    'Tier 0 without a managed interface': ('    managed_interface: alternate site firewall pair, Tier 0 rules only\n', ''),
    'a site with no out-of-band network': ("    out_of_band: true\n    reachable_from: [privileged-access-platform]\n", ""),
}

failed = []
backup = PATH + '.orig'
shutil.copy(PATH, backup)
try:
    for name, (old, new) in CASES.items():
        n = ORIG.count(old)
        assert n >= 1, f'{name}: the case no longer matches segments.yaml'
        text = ORIG.replace(old, new) if name == 'a site with no out-of-band network' else ORIG.replace(old, new, 1)
        if n > 1 and name != 'a site with no out-of-band network':
            raise SystemExit(f'{name}: the case matches more than once')
        open(PATH, 'w', encoding='utf-8', newline='\n').write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_segments.py')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.move(backup, PATH)
if failed:
    sys.exit(f'{len(failed)} broken plans passed the check')
print(f'{len(CASES)} broken plans rejected')
