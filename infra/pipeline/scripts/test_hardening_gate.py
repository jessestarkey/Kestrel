"""Prove hardening_gate.py stops a failed required check unless a live waiver covers it. AP-2.16.1.

Each case writes Trivy reports in the shape trivy image and trivy config produce, and
runs the gate against the committed benchmark and waiver register.
Run from the repository root: python infra/pipeline/scripts/test_hardening_gate.py
"""
import datetime as dt, io, json, os, sys, tempfile
import yaml
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hardening_gate as gate  # noqa: E402

IMAGE = 'artifactory.kestrel.mil/platform/tracker@sha256:' + 'a' * 64


def image_report(*checks):
    return {'ArtifactName': IMAGE, 'ArtifactType': 'container_image',
            'Results': [{'Target': IMAGE + ' (redhat 9.6)', 'Class': 'config', 'Type': 'dockerfile',
                         'Misconfigurations': [{'ID': c, 'Title': c, 'Status': 'FAIL'} for c in checks]}]}


def manifest_report(target, *checks):
    return {'ArtifactName': 'deploy', 'ArtifactType': 'filesystem',
            'Results': [{'Target': target, 'Class': 'config', 'Type': 'kubernetes',
                         'Misconfigurations': [{'ID': c, 'Title': c, 'Status': 'FAIL'} for c in checks]
                         + [{'ID': 'KSV-0017', 'Title': 'Privileged', 'Status': 'PASS'}]}]}


KB = ('baseline/kube-bench.yaml', 'KSV-0010', 'KSV-0012', 'KSV-0023')
# The day after HW-001 expires, read from the register so the case follows each renewal.
HW = next(w for w in yaml.safe_load(open(os.path.join(HERE, '..', '..', 'policy', 'hardening', 'waivers.yaml'), encoding='utf-8'))['waivers'] if w['id'] == 'HW-001')
AFTER = str(dt.date.fromisoformat(str(HW['expires'])) + dt.timedelta(days=1))
# (what the reports hold, project, manifest root, date, expected exit code)
CASES = {
    'a clean image and manifest': ([image_report(), manifest_report('app.yaml')], 'platform/tracker', 'deploy', '2028-03-01', 0),
    'only findings the benchmark does not require': ([image_report('DS-0026'), manifest_report('app.yaml', 'KSV-0125', 'KSV-0020')], 'platform/tracker', 'deploy', '2028-03-01', 0),
    'kube-bench under its live waiver': ([manifest_report(*KB)], 'platform/infrastructure', 'infra/kubernetes', '2028-03-01', 0),
    'an image that runs as root': ([image_report('DS-0002')], 'platform/tracker', 'deploy', '2028-03-01', 1),
    'a manifest with a writable root filesystem': ([manifest_report('app.yaml', 'KSV-0014')], 'platform/tracker', 'deploy', '2028-03-01', 1),
    'a container with no memory limit': ([manifest_report('app.yaml', 'KSV-0018')], 'platform/tracker', 'deploy', '2028-03-01', 1),
    'kube-bench after its waiver expires': ([manifest_report(*KB)], 'platform/infrastructure', 'infra/kubernetes', AFTER, 1),
    "kube-bench's waiver claimed by another project": ([manifest_report(*KB)], 'platform/tracker', 'infra/kubernetes', '2028-03-01', 1),
    'a waived manifest that turns privileged': ([manifest_report(*KB, 'KSV-0017')], 'platform/infrastructure', 'infra/kubernetes', '2028-03-01', 1),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    for name, (reports, project, root, today, want) in CASES.items():
        paths = []
        for i, r in enumerate(reports):
            p = os.path.join(tmp, f'{len(failed)}-{i}.json')
            json.dump(r, open(p, 'w', encoding='utf-8'))
            paths.append(p)
        with redirect_stdout(io.StringIO()):
            got = gate.main(['--project', project, '--manifest-root', root, '--today', today] + paths)
        ok = got == want
        print(f"{'held' if ok else 'WRONG'}: {name}")
        if not ok:
            failed.append(name)
assert gate.repository(IMAGE) == 'artifactory.kestrel.mil/platform/tracker'
assert gate.repository('artifactory.kestrel.mil/dockerhub/aquasec/trivy:0.77.0') == 'artifactory.kestrel.mil/dockerhub/aquasec/trivy'
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} cases held')
