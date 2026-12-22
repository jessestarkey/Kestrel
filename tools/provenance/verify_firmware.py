"""Verify a firmware image against its manufacturer's signed release list. GV-3.4.4, under
SCRM plan Section 5.

The release list is the one each manufacturer delivered under its sourcing requirement,
as JSON: {"manufacturer": ..., "model": ..., "releases": [{"version": ..., "sha256": ...}]}.
Its own signature is checked when it arrives, so this script trusts the list and checks
the image. It refuses an image whose version the list does not hold, or whose SHA-256
differs from the list's, and prints the record to add to firmware.yaml either way. A
refused image is quarantined, never installed, and reported as SCRM plan Section 5 sets.

Usage: python tools/provenance/verify_firmware.py <image> <release-list.json> <version> <class> <channel> <by> <assets-key>
Exit status is 0 when the image verifies, and 1 when it is refused.
"""
import hashlib, json, sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def verify(image, release_list, version):
    """(result, reason): verified when the list holds the version at the image's digest."""
    rel = next((r for r in release_list.get('releases') or [] if str(r.get('version')) == str(version)), None)
    if not rel:
        return 'rejected', f'the release list holds no version {version}'
    got = sha256(image)
    if got != str(rel.get('sha256', '')).lower():
        return 'rejected', f'the image digest {got} differs from the listed {rel.get("sha256")}'
    return 'verified', f'the image digest matches the listed digest for {version}'


def main(argv):
    if len(argv) != 8:
        sys.exit(__doc__)
    image, listing, version, cls, channel, by, assets = argv[1:]
    rl = json.load(open(listing, encoding='utf-8'))
    result, reason = verify(image, rl, version)
    record = {'class': cls, 'model': rl.get('model'), 'version': version, 'source': channel, 'method': 'hash',
              'result': result, 'by': by, 'assets': assets, 'reason': reason}
    print(json.dumps(record))
    return 0 if result == 'verified' else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
