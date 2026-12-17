"""Find cryptographic use outside KESTREL's approved baseline. DA-3.1.3, under KMP Section 1.

Each scanner's export is first turned into observations, one per use seen:
  {"source": "acas", "target": "...", "inventory": "<entry id>", "kind": "tls",
   "version": "TLS 1.2", "suite": "TLS_...", "group": "P-256"}
The kinds and the fields each carries are:
  tls          version, suite, group
  ssh          kex, cipher, mac
  certificate  key, hash      (key as RSA-<bits> or EC-<curve>)
  key          key, hash      (a stored or wrapping key, hash for its padding or signature)
  module       module         (an id from fips-modules.yaml, or what the survey recorded)
violations() reads the baseline from the KMP's tables, so the scan and the plan cannot
differ, and names the rule each observation breaks. A violation is covered when a finding
in noncompliance.yaml has the same target and rule.

Run from the repository root: python infra/crypto/noncompliance.py observations.json
It lists every violation, and exits 1 if any is not yet a finding.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# KMP Section 1's SSH baseline, named as OpenSSH names each algorithm. baseline() confirms
# the KMP still states each family, so a change there fails here until this follows it.
SSH = {
    'kex': {'ecdh-sha2-nistp384', 'diffie-hellman-group16-sha512', 'diffie-hellman-group18-sha512'},
    'cipher': {'aes256-gcm@openssh.com', 'aes256-ctr'},
    'mac': {'hmac-sha2-512', 'hmac-sha2-512-etm@openssh.com'},
}
SSH_TEXT = ['AES-256 in GCM or CTR mode', 'SHA-512 MACs', 'ECDH on P-384', '4096-bit and 8192-bit Diffie-Hellman groups']


def baseline(root=ROOT):
    """The approved baseline, read from KMP Section 1."""
    kmp = open(os.path.join(root, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
    suites = {}
    for v in ('1.3', '1.2'):
        row = re.search(rf'^\| TLS {re.escape(v)} \|([^\n]+)$', kmp, re.M)
        suites[f'TLS {v}'] = set(re.findall(r'TLS_[A-Z0-9_]+', row[1])) if row else set()
    rsa = re.search(r'RSA-(\d{4}) or larger', kmp)
    missing = [s for s in SSH_TEXT if s not in kmp]
    if not all(suites.values()) or not rsa or 'P-384' not in kmp or 'SHA-384 or SHA-512' not in kmp or missing:
        raise SystemExit(f'KMP Section 1 no longer states the baseline this scan reads {missing or ""}'.strip())
    return {'suites': suites, 'curves': {'P-384'}, 'rsa_min': int(rsa[1]), 'hashes': {'SHA384', 'SHA512'}, 'ssh': SSH}


def key_ok(key, b):
    m = re.fullmatch(r'(RSA|EC|AES)-(P-\d+|\d+)', str(key))
    if not m:
        return False
    if m[1] == 'RSA':
        return int(m[2]) >= b['rsa_min']
    if m[1] == 'EC':
        return m[2] in b['curves']
    return m[2] == '256'


def violations(obs, b, modules):
    """Each (target, rule, detail) an observation breaks."""
    out = []
    k, t = obs.get('kind'), obs.get('target')
    norm = lambda h: str(h).replace('-', '').upper()
    if k == 'tls':
        if obs.get('version') not in b['suites']:
            out.append((t, 'tls-version', obs.get('version')))
        elif obs.get('suite') and obs['suite'] not in b['suites'][obs['version']]:
            out.append((t, 'tls-suite', obs['suite']))
        if obs.get('group') and obs['group'] not in b['curves']:
            out.append((t, 'tls-group', obs['group']))
    elif k == 'ssh':
        for f in ('kex', 'cipher', 'mac'):
            if obs.get(f) and obs[f] not in b['ssh'][f]:
                out.append((t, f'ssh-{f}', obs[f]))
    elif k in ('certificate', 'key'):
        if obs.get('key') and not key_ok(obs['key'], b):
            out.append((t, 'key-strength' if k == 'key' else 'cert-key', obs['key']))
        if obs.get('hash') and norm(obs['hash']) not in b['hashes']:
            out.append((t, 'key-hash' if k == 'key' else 'cert-hash', obs['hash']))
    elif k == 'module':
        if obs.get('module') not in modules:
            out.append((t, 'module-unlisted', obs.get('module')))
    else:
        out.append((t, 'unknown-kind', k))
    return out


def load_findings(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'noncompliance.yaml'), encoding='utf-8'))


def module_ids(root=ROOT):
    return {m['id'] for m in yaml.safe_load(open(os.path.join(root, 'infra', 'crypto', 'fips-modules.yaml'), encoding='utf-8'))['modules']}


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    b, mods = baseline(), module_ids()
    covered = {(f['target'], f['rule']): f['id'] for f in load_findings()['findings'] if f.get('status') != 'closed'}
    new = 0
    for o in json.load(open(sys.argv[1], encoding='utf-8')):
        for target, rule, detail in violations(o, b, mods):
            fid = covered.get((target, rule))
            print(f'{fid or "NEW":<12} {rule:<16} {target}: {detail}')
            new += fid is None
    if new:
        sys.exit(f'{new} use(s) outside the baseline have no finding. Add each to noncompliance.yaml with its disposition.')
