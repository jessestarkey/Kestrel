"""Read every customer-managed key's expiry and modulus from both of its vaults. DA-3.5.1.

The daily key job runs this on the key import host, signed in with its Tier 0 workload
identity, and passes the result to due.py. A key a vault does not hold is left out.

Usage: python infra/crypto/keys/observe.py OUT_JSON [path-to-register]
"""
import json, os, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import due  # noqa: E402

register = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'cmk-register.yaml'), encoding='utf-8'))
observed = {}
for k in register['keys']:
    for vault in due.vaults(k['spoke']):
        r = subprocess.run(['az', 'keyvault', 'key', 'show', '--vault-name', vault, '--name', k['name'],
                            '--query', '{expires: attributes.expires, n: key.n}', '--output', 'json'],
                           capture_output=True, text=True)
        if r.returncode == 0:
            v = json.loads(r.stdout)
            observed[f'{vault}/{k["name"]}'] = {'expires': (v['expires'] or '')[:10], 'n': v['n']}
        elif 'KeyNotFound' not in r.stderr:
            sys.exit(f'{vault}/{k["name"]}: {r.stderr.strip()}')
json.dump(observed, open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print(f'{len(observed)} key versions read')
