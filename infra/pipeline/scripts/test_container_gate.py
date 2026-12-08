"""Prove the container scan gate refuses what it must and admits what is accepted.

Uses a real GitLab Container Scanning report on alpine:3.18.0, trimmed, which has
Critical and High findings across four CVEs.
Run from the repository root: python infra/pipeline/scripts/test_container_gate.py
"""
import json, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, 'fixtures', 'alpine-3.18.0.json')
IMAGE = 'artifactory.kestrel.mil/ironbank/alpine@sha256:' + 'a' * 64
CVES = ['CVE-2022-48174', 'CVE-2023-5363', 'CVE-2024-6119', 'CVE-2025-26519']

def run(accepted, report=REPORT, today='2027-11-17'):
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        yaml.safe_dump({'threshold': ['Critical', 'High'], 'accepted': accepted}, f)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'container_gate.py'), report, IMAGE, f.name, '--today', today], capture_output=True, text=True)
    os.unlink(f.name)
    return r.returncode

def acc(cves, expires='2028-01-31', image='ironbank/alpine'):
    return [{'image': image, 'cve': c, 'decision': 'CCB-2027-043', 'expires': expires} for c in cves]

clean = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8', dir=HERE)
r = json.load(open(REPORT, encoding='utf-8'))
r['vulnerabilities'] = [v for v in r['vulnerabilities'] if v['severity'] not in ('Critical', 'High')]
json.dump(r, clean); clean.close()

CASES = [
    ('an image with Critical and High findings is refused', run([]), 1),
    ('an image with only Medium and Low findings passes', run([], clean.name), 0),
    ('every finding accepted passes', run(acc(CVES)), 0),
    ('one finding left unaccepted is refused', run(acc(CVES[:3])), 1),
    ('an acceptance past its date is refused', run(acc(CVES, expires='2027-11-01')), 1),
    ('an acceptance for another image is refused', run(acc(CVES, image='platform/portal')), 1),
]
os.unlink(clean.name)
failed = [n for n, got, want in CASES if (got != 0) != (want != 0)]
for n, got, want in CASES:
    print(f"{'ok' if (got != 0) == (want != 0) else 'WRONG'}: {n}")
if failed:
    sys.exit(f'{len(failed)} gate cases went the wrong way')
print(f'{len(CASES)} gate cases behave as they must')
