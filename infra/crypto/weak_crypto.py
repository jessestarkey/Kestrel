"""Feed the weak cryptography detections back into the inventory. DA-3.2.4, under KMP Section 1.

The Splunk weak-cryptography detections (infra/splunk/detections/weak-cryptography.yaml)
raise every session that negotiates below the KMP's baseline, on the wire and at the edge.
Each week the Security Team exports their hits and runs this script. It turns each hit
into a scan observation for noncompliance.py, names the rule the hit breaks, and sorts it
into one of three results:
  check   the hit matches an open finding whose seen_as names its host, and the finding's
          mitigation still describes what the wire shows
  drift   the hit matches a finding, but the mitigation's algorithm does not name what the
          wire shows, so the mitigation is reviewed
  new     no finding covers the hit, so it becomes a finding in noncompliance.yaml, and a
          new inventory entry if no entry holds the system
It exits 1 on any drift or new hit, so the weekly job leaves an open task until each is
recorded.

The export is a CSV with the columns detection (tls, ssh, or edge), host, server_name,
version, cipher, curve, and kex. Run from the repository root:
  python infra/crypto/weak_crypto.py export.csv
"""
import csv, fnmatch, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from noncompliance import baseline, violations, load_findings, module_ids
import yaml

VERSIONS = {'TLSv12': 'TLS 1.2', 'TLSv1.2': 'TLS 1.2', 'TLSv13': 'TLS 1.3', 'TLSv1.3': 'TLS 1.3',
            'TLSv11': 'TLS 1.1', 'TLSv1.1': 'TLS 1.1', 'TLSv10': 'TLS 1.0', 'TLSv1': 'TLS 1.0', 'TLSv1.0': 'TLS 1.0'}
CURVES = {'secp384r1': 'P-384', 'secp256r1': 'P-256', 'prime256v1': 'P-256', 'secp521r1': 'P-521', 'x25519': 'X25519'}


def iana(suite):
    """An OpenSSL suite name, as Application Gateway may log it, in its IANA form."""
    m = re.fullmatch(r'ECDHE-(RSA|ECDSA)-(AES\d+)-GCM-(SHA\d+)', suite or '')
    if m:
        return f'TLS_ECDHE_{m[1]}_WITH_{m[2][:3]}_{m[2][3:]}_GCM_{m[3]}'
    return suite


def observation(hit):
    """The scan observation for one detection hit."""
    target = hit.get('server_name') or hit['host']
    if hit['detection'] in ('tls', 'edge'):
        return {'source': 'weak-crypto-detection', 'target': target, 'kind': 'tls',
                'version': VERSIONS.get(hit.get('version'), hit.get('version')), 'suite': iana(hit.get('cipher')) or None,
                'group': CURVES.get(hit.get('curve'), hit.get('curve')) or None}
    if hit['detection'] == 'ssh':
        return {'source': 'weak-crypto-detection', 'target': target, 'kind': 'ssh', 'kex': hit.get('kex') or None}
    raise ValueError(f"unknown detection {hit['detection']!r}")


def triage(hits, findings=None, inventory=None, b=None, mods=None):
    """[(result, rule, target, detail, finding id or None)] for every rule a hit breaks."""
    findings = findings if findings is not None else load_findings()['findings']
    inventory = inventory or yaml.safe_load(open(os.path.join(HERE, 'inventory.yaml'), encoding='utf-8'))
    mitigations = {m['id']: m for m in inventory['mitigations']}
    b, mods = b or baseline(), mods or module_ids()
    out = []
    for hit in hits:
        obs = observation(hit)
        key = f"{hit['detection']}:{obs['target']}"
        for _, rule, detail in violations(obs, b, mods):
            f = next((f for f in findings if f.get('status') != 'closed' and f['rule'] == rule
                      and any(fnmatch.fnmatch(key, p) for p in f.get('seen_as') or [])), None)
            if not f:
                out.append(('new', rule, obs['target'], detail, None))
                continue
            m = mitigations.get(f.get('mitigation'))
            ok = m is None or str(detail) in m['algorithm'] or str(hit.get('cipher')) in m['algorithm']
            out.append(('check' if ok else 'drift', rule, obs['target'], detail, f['id']))
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    results = triage(list(csv.DictReader(open(sys.argv[1], encoding='utf-8', newline=''))))
    for r, rule, target, detail, fid in results:
        print(f'{r:<6} {fid or "-":<12} {rule:<12} {target}: {detail}')
    open_items = [r for r in results if r[0] != 'check']
    if open_items:
        sys.exit(f'{len(open_items)} hit(s) need a finding or a mitigation review in noncompliance.yaml')
    print('every hit is an existing finding whose mitigation still describes it')
