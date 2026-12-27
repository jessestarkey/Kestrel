"""Prove check_onboard_models.py rejects a register that breaks one of its rules.

Each case edits a copy of onboard-models.yaml in a temporary folder and runs the check on
the copy.
Run from the repository root: python infra/crypto/test_check_onboard_models.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_onboard_models.py')
ORIG = open(os.path.join(HERE, 'onboard-models.yaml'), encoding='utf-8').read()
RUN = ('  runs:\n    - { date: 2099-01-15, results: { storage: none, memory: none, debug: none, timing: none }, risk: RISK-2099-001 }\n')
CASES = {
    'an onboard model left out': ('  - id: onboard-detection\n', '  - id: onboard-tracking\n'),
    'proven on a fielded aircraft': ('    proven_on: spare-aircraft-01\n', '    proven_on: tail-007\n'),
    'proven late': ('    phase: 2\n    proven_on:', '    phase: 3\n    proven_on:'),
    'an enclave delivery that does not exist': ('  delivery: evidence/AI/AI-8/AI-8.12/AI-8.12.1/delivery-onboard-tee.md\n', '  delivery: evidence/AI/AI-8/AI-8.12/AI-8.12.1/delivery-missing.md\n'),
    'weights under a weaker cipher': ('  weights: Encrypted with AES-256-GCM', '  weights: Encrypted with AES-128-CBC'),
    'a card set that does not protect the keys': ('  card_set: datalink\n', '  card_set: issuing-ca\n'),
    'a module outside the FIPS inventory': ('  module: datalink-crypto\n', '  module: enclave-crypto\n'),
    'a key released despite a mismatch': ('  on_mismatch: The module releases no key,', '  on_mismatch: The module logs the mismatch,'),
    'no tamper trigger': ('    - The enclave' + chr(39) + 's tamper detection\n', ''),
    'no uplink trigger': ('    - A zeroize command over the authenticated command uplink, while the link holds\n', ''),
    'a test only every two years': ('  cadence: Periodic (Annual)\n', '  cadence: Periodic (Biennial)\n'),
    'a test on a fielded aircraft': ('  target: A representative spare aircraft, never a fielded one\n', '  target: A fielded aircraft between missions\n'),
    'a path left untested': ('    - { id: power,', '    - { id: thermal,'),
    'a report without yield': ('    - The fraction of the model each method recovered, and whether the content key was recovered\n', ''),
    'a recovery kept out of the risk register': ('  residual_risk: Each result that recovers any part of the model is entered in the program risk register', '  residual_risk: Each result that recovers any part of the model is noted'),
    'a run missing a path': ('  runs: []\n', RUN),
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'onboard-models.yaml')
open(path, 'w', encoding='utf-8').write(ORIG)
if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
    sys.exit('the unbroken register fails the check')
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches onboard-models.yaml'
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
