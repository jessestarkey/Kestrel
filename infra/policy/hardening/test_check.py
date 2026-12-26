"""Prove check.py rejects a broken hardening benchmark or waiver register. AP-2.16.1 and AP-2.16.2.

Each case edits a copy of the benchmark or the register and expects the check to fail.
Run from the repository root: python infra/policy/hardening/test_check.py
"""
import datetime as dt, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {'benchmark': os.path.join(HERE, 'benchmark.yaml'), 'waivers': os.path.join(HERE, 'waivers.yaml')}
# The waiver cases edit the first waiver's own values, so they follow each new decision.
W = yaml.safe_load(open(FILES['waivers'], encoding='utf-8'))['waivers'][0]
EXPIRES, DECISION, APPROVED = f"    expires: {W['expires']}\n", f"    decision: {W['decision']}\n", f"    approved: {W['approved']}\n"
NEXT = f"    next_review: {W['next_review']}\n"
TOO_CLOSE = f"    next_review: {W['expires'] - dt.timedelta(days=10)}\n"

# (file, old text, new text)
CASES = {
    'Trivy from Docker Hub directly': ('benchmark', '  image: artifactory.kestrel.mil/dockerhub/aquasec/trivy:0.77.0', '  image: docker.io/aquasec/trivy:0.77.0'),
    'Trivy unpinned': ('benchmark', '  image: artifactory.kestrel.mil/dockerhub/aquasec/trivy:0.77.0', '  image: artifactory.kestrel.mil/dockerhub/aquasec/trivy:latest'),
    'no check for a root image user': ('benchmark', '  - { id: DS-0002, target: image, title: "Image user should not be \'root\'", enforces: RB-04 }\n', ''),
    'no check for a read-only root filesystem': ('benchmark', '  - { id: KSV-0014, target: manifest, title: Root file system is not read-only, enforces: RB-07 }\n', ''),
    'no check for memory and CPU limits': ('benchmark', '  - { id: KSV-0011, target: manifest, title: CPU not limited, enforces: RB-09 }\n  - { id: KSV-0018, target: manifest, title: Memory not limited, enforces: RB-09 }\n', ''),
    'a check enforcing a setting that does not exist': ('benchmark', 'title: Access to host ports, enforces: RB-10 }', 'title: Access to host ports, enforces: RB-99 }'),
    'a check listed twice': ('benchmark', '  - { id: KSV-0008,', '  - { id: KSV-0010,'),
    'a waiver with no expiry': ('waivers', EXPIRES, ''),
    'a waiver past its expiry': ('waivers', EXPIRES, '    expires: 2000-01-01\n'),
    'a waiver running more than a year': ('waivers', EXPIRES, '    expires: 2099-12-31\n'),
    'a waiver resting on no approved decision': ('waivers', DECISION, '    decision: CCB-2027-999\n'),
    'a waiver dated apart from its decision': ('waivers', APPROVED, '    approved: 2000-01-01\n'),
    'a waiver with no compensating control': ('waivers', '    compensating_control: >-\n', '    compensating_control: ""\n    note: >-\n'),
    'a waiver above Very Low with no risk acceptance': ('waivers', '    residual_risk: Very Low\n', '    residual_risk: Low\n'),
    'a residual risk off the scale': ('waivers', '    residual_risk: Very Low\n', '    residual_risk: Minimal\n'),
    'a waiver for a check the benchmark does not require': ('waivers', '    rules: [KSV-0010, KSV-0012, KSV-0023]\n', '    rules: [KSV-0010, KSV-0012, KSV-0023, KSV-0125]\n'),
    'a manifest waiver naming a missing file': ('waivers', '    subject: infra/kubernetes/baseline/kube-bench.yaml\n', '    subject: infra/kubernetes/baseline/kube-bench-v2.yaml\n'),
    'a waiver of an unknown kind': ('waivers', '    kind: manifest\n', '    kind: helm-chart\n'),
    'no quarterly review': ('waivers', 'review_cycle: Periodic (Quarterly)', 'review_cycle: Periodic (Annual)'),
    # SAR-2030-010. Review before expiry, matched on the waiver's own dates.
    'a waiver with no next review': ('waivers', NEXT, ''),
    'a next review fewer than 30 days before expiry': ('waivers', NEXT, TOO_CLOSE),
    'a next review the clock has passed': ('waivers', NEXT, '    next_review: 2000-01-01\n'),
    'a review lead under 30 days': ('waivers', 'review_lead_days: 30\n', 'review_lead_days: 7\n'),
    'a lapse with no response': ('waivers', '        response: CCB-2027-178', '        note: CCB-2027-178'),
    'a lapse whose dates run backward': ('waivers', '      - from: 2029-02-28\n        to: 2029-04-05\n', '      - from: 2029-04-05\n        to: 2029-02-28\n'),
}


def check(paths):
    return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), paths['benchmark'], paths['waivers']],
                          capture_output=True, text=True)


r = check(FILES)
assert r.returncode == 0, f'check.py fails on the committed files: {r.stdout}'
failed = []
for name, (which, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        paths = dict(FILES)
        paths[which] = os.path.join(tmp, os.path.basename(FILES[which]))
        shutil.copy(FILES[which], paths[which])
        text = open(paths[which], encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches its input'
        open(paths[which], 'w', encoding='utf-8').write(text.replace(old, new))
        r = check(paths)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
