"""Prove check_tagging.py rejects a broken tagging framework, or tags outside it.

Framework cases edit a copy of tagging.yaml. Tag cases edit a spoke's values in place
and restore them afterward. Each expects the check to fail.
Run from the repository root: python infra/inventory/test_check_tagging.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ORIG = open(os.path.join(HERE, 'tagging.yaml'), encoding='utf-8').read()
FRAMEWORK = {
    'a tag the schema does not require': ('  environment:\n    meaning:', '  region:\n    meaning: The region\n    allowed: [usgovvirginia]\n  environment:\n    meaning:'),
    'a segment with no rating': ('  VDI: mission-critical\n', ''),
    'the DMZ left out of the public segments': ('public_segments: [Cloud hub, DMZ]', 'public_segments: [Cloud hub]'),
    'an objective with no recovery figures': ('    objectives: 7-day recovery time, 24-hour recovery point\n', ''),
    'a segment with no recovery objective': ('  VDI: 4h\n', ''),
    'a segment on an objective the framework does not define': ('  DMZ: 24h\n', '  DMZ: 12h\n'),
    'an owner team the enforcement does not allow': ('IT Operations, Fleet Operations, Program Office]', 'IT Operations, Fleet Operations, Program Office, Data Science]'),
    'an exposure value the enforcement does not allow': ('    allowed: [public, internal]', '    allowed: [public, internal, partner]'),
}
SPOKE = os.path.join(INFRA, 'landing-zone', 'spokes', 'mt1-prod.tfvars')
TAGS = {
    'a mission spoke tagged mission-critical': ('"mission-essential"', '"mission-critical"'),
    'a mission spoke on a faster objective than its segment': ('"24h"', '"4h"'),
    'an owner the framework does not know': ('owner-team          = "Mission Team 1"', 'owner-team          = "Team Blue"'),
    'an internal spoke tagged public': ('exposure            = "internal"', 'exposure            = "public"'),
    'a mission spoke under the other vendor': ('payload-vendor      = "Payload Vendor A"', 'payload-vendor      = "Payload Vendor B"'),
}
check = os.path.join(HERE, 'check_tagging.py')
failed = []
for name, (old, new) in FRAMEWORK.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches tagging.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, check, f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

spoke = open(SPOKE, encoding='utf-8', newline='').read()
backup = SPOKE + '.orig'
shutil.copy(SPOKE, backup)
try:
    for name, (old, new) in TAGS.items():
        assert spoke.count(old) == 1, f'{name}: the case no longer matches mt1-prod.tfvars'
        open(SPOKE, 'w', encoding='utf-8', newline='').write(spoke.replace(old, new))
        r = subprocess.run([sys.executable, check], capture_output=True, text=True)
        failed += [name] if r.returncode == 0 else []
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.move(backup, SPOKE)
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check')
print(f'{len(FRAMEWORK) + len(TAGS)} broken cases rejected')
