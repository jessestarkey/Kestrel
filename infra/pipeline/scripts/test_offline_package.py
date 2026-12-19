"""Prove offline_package.py builds a complete package and that verification refuses every
tampered, unsigned, or unpinned one before anything loads. AI-8.13.1 and AI-8.13.2.

Signatures are stood in for by an HMAC-free stub: a .sig file holds the SHA-384 of the
manifest it signs and the key name, and the stub verifier accepts it only for the pinned
key. That exercises every rule except Cosign itself, which is confirmed on the spares.
Files are written under a temporary directory outside the repository, removed at the end.
Run from the repository root: python infra/pipeline/scripts/test_offline_package.py
"""
import datetime, hashlib, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import offline_package as op  # noqa: E402

TODAY = datetime.date(2029, 3, 1)


def stub_sign(pkg, sig, key):
    digest = hashlib.sha384(open(os.path.join(pkg, 'manifest.json'), 'rb').read()).hexdigest()
    open(os.path.join(pkg, sig), 'w').write(f'{key}:{digest}')


def stub_verify(pub, sig, blob):
    key = open(pub).read().strip()
    want = f'{key}:{hashlib.sha384(open(blob, "rb").read()).hexdigest()}'
    return open(sig).read() == want


def pin(d, key, rotate_by='2030-06-30'):
    open(os.path.join(d, f'{key}.pub'), 'w').write(key)
    json.dump({'rotate_by': rotate_by}, open(os.path.join(d, f'{key}.pin.json'), 'w'))


failed = []


def expect(label, ok, detail=''):
    print(f"{'passed' if ok else 'FAILED'}: {label} {detail if not ok else ''}")
    if not ok:
        failed.append(label)


tmp = tempfile.mkdtemp()
try:
    src = os.path.join(tmp, 'src')
    for m in op.REG['required_members']:
        os.makedirs(os.path.join(src, m))
        open(os.path.join(src, m, f'{m}.bin'), 'wb').write(m.encode())
    pins = os.path.join(tmp, 'pins')
    os.makedirs(pins)
    pin(pins, 'devtest-signing')
    pin(pins, 'fleet-signing')

    def fresh(name='pkg'):
        out = os.path.join(tmp, name)
        shutil.rmtree(out, ignore_errors=True)
        op.build(src, 'test-detection', '0.1.0', out)
        stub_sign(out, 'manifest.sig', 'devtest-signing')
        stub_sign(out, 'manifest.fleet.sig', 'fleet-signing')
        return out

    def problems(pkg, dest='spare-station', pinned=pins, today=TODAY):
        return op.verify(pkg, dest, pinned, today, stub_verify)

    pkg = fresh()
    expect('the manifest names every file of every member', len(json.load(open(os.path.join(pkg, 'manifest.json')))['files']) == len(op.REG['required_members']))
    expect('a signed, unchanged package verifies at the spare station', problems(pkg) == [], problems(pkg))
    expect('the spare aircraft needs only the fleet signature', problems(pkg, 'spare-aircraft') == [])

    os.remove(os.path.join(src, 'model-card', 'model-card.bin'))
    try:
        op.build(src, 'x', '1', os.path.join(tmp, 'nocard'))
        expect('a package without its model card is not built', False)
    except ValueError:
        expect('a package without its model card is not built', True)
    open(os.path.join(src, 'model-card', 'model-card.bin'), 'wb').write(b'model-card')

    BAD = {
        'a changed weights file': (lambda p: open(os.path.join(p, 'weights', 'weights.bin'), 'ab').write(b'x'), 'differs from its signed digest'),
        'an added file': (lambda p: open(os.path.join(p, 'weights', 'loader.py'), 'w').write('import os'), 'not in the signed manifest'),
        'a removed file': (lambda p: os.remove(os.path.join(p, 'config', 'config.bin')), 'is missing'),
        'a missing fleet signature': (lambda p: os.remove(os.path.join(p, 'manifest.fleet.sig')), 'manifest.fleet.sig is missing'),
        'a signature by another key': (lambda p: stub_sign(p, 'manifest.fleet.sig', 'devtest-signing'), 'does not verify'),
        'a manifest edited after signing': (lambda p: open(os.path.join(p, 'manifest.json'), 'a').write(' '), 'does not verify'),
    }
    for label, (change, want) in BAD.items():
        p = fresh('bad')
        change(p)
        found = problems(p)
        expect(f'refuses {label}', any(want in x for x in found), found)

    p = fresh('nomember')
    m = json.load(open(os.path.join(p, 'manifest.json')))
    m['files'] = {k: v for k, v in m['files'].items() if not k.startswith('certification/')}
    json.dump(m, open(os.path.join(p, 'manifest.json'), 'w'), indent=1, sort_keys=True)
    shutil.rmtree(os.path.join(p, 'certification'))
    stub_sign(p, 'manifest.sig', 'devtest-signing')
    stub_sign(p, 'manifest.fleet.sig', 'fleet-signing')
    expect('refuses a signed package with no certification record', any('no certification' in x for x in problems(p)))

    nopin = os.path.join(tmp, 'nopin')
    os.makedirs(nopin)
    pin(nopin, 'devtest-signing')
    expect('refuses everything when the fleet key is not pinned', any('no fleet-signing key is pinned' in x for x in problems(pkg, pinned=nopin)))
    expect('refuses after the pin passes its rotate-by date', any('rotate-by' in x for x in problems(pkg, today=datetime.date(2030, 7, 1))))
    expect('refuses an unregistered destination', problems(pkg, 'a field laptop') != [])
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print('All cases behaved as expected')
