"""Prove weak_crypto.py sorts each detection hit correctly. DA-3.2.4.

Run from the repository root: python infra/crypto/test_weak_crypto.py
"""
import copy, csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weak_crypto import triage, observation, iana
from noncompliance import load_findings
import yaml

hits = list(csv.DictReader(open(os.path.join(HERE, 'fixtures', 'weak-crypto-export.csv'), encoding='utf-8', newline='')))
findings = load_findings()['findings']
inventory = yaml.safe_load(open(os.path.join(HERE, 'inventory.yaml'), encoding='utf-8'))
failed = []


def check(name, cond):
    print(f"{'ok' if cond else 'WRONG'}: {name}")
    if not cond:
        failed.append(name)


r = triage(hits, findings, inventory)
check('an edge AES-128 hit is a check on mitigation M1', ('check', 'tls-suite', 'portal.kestrel.mil', 'TLS_AES_128_GCM_SHA256', 'CF-2028-009') in r)
check('a weak suite on a host no finding names is new', any(x[0] == 'new' and x[1] == 'tls-suite' and x[2] == 'dc-app-01.kestrel.mil' for x in r))
check('a P-256 key exchange is new as its own rule', any(x[0] == 'new' and x[1] == 'tls-group' for x in r))
check('an SSH key exchange outside CNSA 1.0 is new', any(x[0] == 'new' and x[1] == 'ssh-kex' for x in r))

inv = copy.deepcopy(inventory)
next(m for m in inv['mitigations'] if m['id'] == 'M1')['algorithm'] = 'Key exchange groups the provider chooses'
r = triage(hits[:1], findings, inv)
check("a hit the mitigation no longer describes is drift", r and r[0][0] == 'drift')

closed = copy.deepcopy(findings)
next(f for f in closed if f['id'] == 'CF-2028-009')['status'] = 'closed'
r = triage(hits[:1], closed, inventory)
check('a hit on a closed finding is new again', r and r[0][0] == 'new')

check('an OpenSSL suite name becomes its IANA name', iana('ECDHE-RSA-AES256-GCM-SHA384') == 'TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384')
r = triage([{'detection': 'edge', 'host': 'portal.kestrel.mil', 'version': 'TLSv1.2', 'cipher': 'ECDHE-RSA-AES256-GCM-SHA384'}], findings, inventory)
check('an approved suite logged under its OpenSSL name raises nothing', r == [])
try:
    observation({'detection': 'ipsec', 'host': 'x'})
    check('an unknown detection is refused', False)
except ValueError:
    check('an unknown detection is refused', True)

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every hit is sorted into a check, a drift, or a new finding')
