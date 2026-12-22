"""Prove verify_firmware.py accepts a listed image and refuses a tampered or unlisted one.

The images and the release list are written under a temporary directory outside the
repository, and removed afterwards.
Run from the repository root: python tools/provenance/test_verify_firmware.py
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'verify_firmware.py')
tmp = tempfile.mkdtemp()
failed = []
try:
    good = os.path.join(tmp, 'controller-2.1.4.bin')
    open(good, 'wb').write(b'KLRC-1 controller image 2.1.4\n' * 64)
    bad = os.path.join(tmp, 'controller-2.1.4-altered.bin')
    open(bad, 'wb').write(b'KLRC-1 controller image 2.1.4\n' * 63 + b'altered\n')
    listing = os.path.join(tmp, 'release-list.json')
    json.dump({'manufacturer': 'notional', 'model': 'KLRC-1 controller',
               'releases': [{'version': '2.1.4', 'sha256': hashlib.sha256(open(good, 'rb').read()).hexdigest()}]},
              open(listing, 'w', encoding='utf-8'))
    cases = [
        ('the listed image verifies', good, '2.1.4', 0, 'verified'),
        ('an altered image is refused', bad, '2.1.4', 1, 'rejected'),
        ('an unlisted version is refused', good, '2.1.5', 1, 'rejected'),
    ]
    for name, image, version, code, result in cases:
        r = subprocess.run([sys.executable, SCRIPT, image, listing, version, 'ground-control-stations', 'manufacturer',
                            'Fleet Operations', 'KHW-0203'], capture_output=True, text=True)
        ok = r.returncode == code and json.loads(r.stdout).get('result') == result
        print(f"{'ok' if ok else 'WRONG'}: {name}")
        if not ok:
            failed.append(name)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(cases)} cases behaved as the record requires')
