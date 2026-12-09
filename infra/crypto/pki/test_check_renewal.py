"""Prove check_renewal.py rejects broken renewal settings. DA-3.8.

Each case copies the renewal register and the Kubernetes files, breaks one thing, and
expects the check to fail for that reason. The unchanged copies must pass.

Run from the repository root: python infra/crypto/pki/test_check_renewal.py
"""
import os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CHECK = os.path.join(HERE, 'check_renewal.py')
K8S = os.path.join(ROOT, 'infra', 'kubernetes', 'certificates')
REG = yaml.safe_load(open(os.path.join(HERE, 'renewal.yaml'), encoding='utf-8'))


def load_k8s():
    out = {}
    for f in sorted(os.listdir(K8S)):
        if f.endswith('.yaml'):
            out[f] = list(yaml.safe_load_all(open(os.path.join(K8S, f), encoding='utf-8')))
    return out


def run(reg, k8s):
    tmp = tempfile.mkdtemp()
    try:
        rp = os.path.join(tmp, 'renewal.yaml')
        yaml.safe_dump(reg, open(rp, 'w', encoding='utf-8'), sort_keys=False)
        kd = os.path.join(tmp, 'k8s')
        os.mkdir(kd)
        for f, docs in k8s.items():
            yaml.safe_dump_all(docs, open(os.path.join(kd, f), 'w', encoding='utf-8'), sort_keys=False)
        return subprocess.run([sys.executable, CHECK, rp, kd], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)


def ep(reg, eid):
    return next(e for e in reg['endpoints'] if e['id'] == eid)


def cert(k8s):
    return next(d for d in k8s['service-desk.yaml'] if d['kind'] == 'Certificate')['spec']


def gateway(k8s):
    return next(d for d in k8s['service-desk.yaml'] if d['kind'] == 'Gateway')['spec']


def issuer(k8s):
    return k8s['cluster-issuer.yaml'][0]['spec']


# Each case: (what it breaks, how, text the failure must contain)
CASES = [
    ('a profile with no renewal method', lambda r, k: r['profiles'].pop('device-8021x'), 'device-8021x: no renewal method'),
    ('a manual profile with no outcome watching it', lambda r, k: r['profiles']['code-signing'].pop('monitored_by'), 'needs a reason'),
    ('a lead time too short for three cert-manager tries', lambda r, k: r['methods']['cert-manager'].update(retry_hours=300), 'fewer than three tries'),
    ('a maintenance window too far apart for three visits', lambda r, k: r['methods']['maintenance-window'].update(retry_hours=800), 'aircraft-station'),
    ('an endpoint renewing by a method its profile does not allow', lambda r, k: ep(r, 'mesh').update(method='cert-manager'), 'does not renew by cert-manager'),
    ('a cert-manager endpoint bound by a restart', lambda r, k: ep(r, 'service-desk').update(binding='orchestrator-restart'), 'does not bind by'),
    ('a host outside KESTREL\'s zones', lambda r, k: ep(r, 'splunk-indexers')['hosts'].append('idx.example.com'), 'not in a KESTREL zone'),
    ('an endpoint nobody probes', lambda r, k: ep(r, 'splunk-indexers').pop('probe_from'), 'no known site probes'),
    ('a Certificate that lives longer than its profile', lambda r, k: cert(k).update(duration='8760h'), 'duration is 8760h'),
    ('a Certificate that keeps its old key', lambda r, k: cert(k)['privateKey'].update(rotationPolicy='Never'), 'rotationPolicy'),
    ('a Certificate with a 2048-bit key', lambda r, k: cert(k)['privateKey'].update(size=2048), 'privateKey.size'),
    ('a Certificate with a wildcard name', lambda r, k: cert(k).update(dnsNames=['*.plat-prod.az.kestrel.mil']), 'no wildcard'),
    ('a Certificate allowing code signing', lambda r, k: cert(k)['usages'].append('code signing'), 'usages'),
    ('an issuer enrolling with the wrong authority', lambda r, k: issuer(k).update(certificateAuthorityLogicalName='KESTREL-ISSUING-CA-2'), 'does not enroll with'),
    ('an issuer with a stored password', lambda r, k: issuer(k).update(commandSecretName='command-credentials'), 'workload identity'),
    ('a gateway presenting another secret', lambda r, k: gateway(k)['servers'][0]['tls'].update(credentialName='old-tls'), 'no gateway'),
    ('an orchestrator endpoint with no restart command', lambda r, k: ep(r, 'splunk-indexers').update(post_job='Splunk Reboot'), 'does not restart a systemd unit'),
    ('a program PKI certificate nobody renews', lambda r, k: ep(r, 'splunk-heavy-forwarders')['inventory'].remove('syslog-senders'), 'syslog-senders'),
    ('a live edge backend with no endpoint', lambda r, k: r.update(pending=[]), 'access-proxy'),
]

good = run(REG, load_k8s())
if good.returncode != 0:
    sys.exit('The unchanged settings fail:\n' + good.stdout)

failed = []
for name, breaks, expect in CASES:
    reg, k8s = yaml.safe_load(yaml.safe_dump(REG)), load_k8s()
    breaks(reg, k8s)
    r = run(reg, k8s)
    if r.returncode == 0 or expect not in r.stdout:
        failed.append(f'{name}: expected a failure mentioning {expect!r}, got {r.stdout.strip()!r}')
if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} broken renewal settings rejected')
