"""Prove check_ot_baselines.py rejects a register that breaks one of its rules.

Each case edits a copy of ot-baselines.yaml in a temporary folder and runs the check on the
copy.
Run from the repository root: python infra/network/test_check_ot_baselines.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_ot_baselines.py')
ORIG = open(os.path.join(HERE, 'ot-baselines.yaml'), encoding='utf-8').read()
CASES = {
    'a delivery that does not exist': ('source: evidence/DI/DI-3/DI-3.5/DI-3.5.1/delivery-hardening-guides.md\n', 'source: evidence/DI/DI-3/DI-3.5/DI-3.5.1/delivery-missing.md\n'),
    'a class with no baseline': ('  - class: Launch and recovery equipment\n    kind: vendor-guide\n', '  - class: Launch and recovery gear\n    kind: vendor-guide\n'),
    'an unknown kind': ('  - class: Aircraft\n    kind: vendor-guide\n', '  - class: Aircraft\n    kind: cis-benchmark\n'),
    'a guide with no revision': ('    guide: { title: Air Vehicle Security Configuration Guide, revision: C }\n', '    guide: { title: Air Vehicle Security Configuration Guide }\n'),
    'a station without allow-listing': ('    allow_listing: Windows Defender Application Control in enforced mode, from the policy the manufacturer' + chr(39) + 's guide supplies\n', ''),
    'a station STIG with no conflicts recorded': ('conflicts: The manufacturer' + chr(39) + 's conflict list in its guide, each one recorded as a deviation under CMP Section 4 }', 'conflicts: null }'),
    'a network class held by nothing': ('    held_by: ground-segment-switches\n', '    held_by: ground-switches\n'),
    'a compensating control dropped': ('    - id: virtual-patching\n', '    - id: virtual-patch\n'),
    'a zone shared with another class': ('      ref: { zone: payload-workstation }\n', '      ref: { zone: stations }\n'),
    'a conduit that misses the zone': ('      ref: { conduits: [C4, C6] }\n', '      ref: { conduits: [C4, C2] }\n'),
    'allow-listing with no license': ('      ref: { license: C32 }\n', '      ref: { license: C99 }\n'),
    'a compensating class not marked': ('  applies_to: [Payload processing workstation]\n', '  applies_to: [Payload processing workstation, Aircraft]\n'),
    'a compensating class with no reason': ('    why: Payload Vendor A certifies its conversion software only on the workstation' + chr(39) + 's current operating system, which cannot reach a current baseline\n', ''),
    'a model with no approved firmware': ('model: KLRC-1 controller, approved: 2.1.4,', 'model: KLRC-1 controller, approved: null,'),
    'firmware recorded outside Assets': ('  recorded_in: Jira Service Management Assets, the Approved firmware attribute on each OT device model\n', '  recorded_in: A spreadsheet\n'),
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'ot-baselines.yaml')


def errors_of(text):
    open(path, 'w', encoding='utf-8').write(text)
    r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
    return r.stdout.splitlines() if r.returncode else []


if errors_of(ORIG):
    sys.exit('the unbroken register fails the check: ' + '; '.join(errors_of(ORIG)))
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches ot-baselines.yaml'
    rejected = bool(errors_of(ORIG.replace(old, new)))
    if not rejected:
        failed.append(name)
    print(f"{'rejected' if rejected else 'ACCEPTED'}: {name}")
os.remove(path)
os.rmdir(tmp)
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
