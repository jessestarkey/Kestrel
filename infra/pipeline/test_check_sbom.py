"""Test the SBOM check against broken copies of its files.

Run from the repository root: python infra/pipeline/test_check_sbom.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = ['infra/images/containers/build-base/Containerfile', 'infra/artifactory/repositories.yaml', 'infra/artifactory/main.tf',
         'infra/pipeline/templates/sbom.gitlab-ci.yml', 'infra/pipeline/runners.yaml', 'tools/github/wiki/Application-Security-Plan.md']
T = 'infra/pipeline/templates/sbom.gitlab-ci.yml'
CASES = {
    'Syft by tag alone': ('infra/images/containers/build-base/Containerfile', 'syft:v1.57.2@sha256:e97e20b6e6d1699c60296b66ab337941724f9bd06ac279d893eda89601fc4b2a', 'syft:v1.57.2'),
    'a mirror that does not serve Syft': ('infra/artifactory/repositories.yaml', 'sigstore/, anchore/, dependencytrack/, opentofu/, gitleaks/]', 'sigstore/, dependencytrack/, opentofu/, gitleaks/]'),
    'an SBOM of the source tree': (T, 'syft scan "registry:$IMAGE"', 'syft scan "dir:."'),
    "Syft's moving default format": (T, '-o cyclonedx-json@1.6=sbom.cdx.json', '-o cyclonedx-json=sbom.cdx.json'),
    'an image by tag': (T, "artifactory.kestrel.mil/*@sha256:*)", "artifactory.kestrel.mil/*)"),
    'an SBOM uploaded to the public log': (T, '--predicate sbom.cdx.json --tlog-upload=false', '--predicate sbom.cdx.json'),
    'an SBOM left unsigned': (T, '    - cosign attest --key', '    - echo skipped --key'),
    'a release gate that skips the SBOM': (T, '--insecure-ignore-tlog --type cyclonedx "$IMAGE" | head', '--insecure-ignore-tlog --type slsaprovenance1 "$IMAGE" | head'),
    'a job outside the build image': (T, 'image: artifactory.kestrel.mil/platform/build-base:2028.01.1\n  variables', 'image: artifactory.kestrel.mil/ghcr/anchore/syft:v1.57.2\n  variables'),
    'a release allowed without an SBOM': ('tools/github/wiki/Application-Security-Plan.md', '- A missing signature, provenance attestation, or SBOM', '- A missing signature or provenance attestation'),
    'a cleanup policy': ('infra/artifactory/main.tf', 'resource "artifactory_local_go_repository" "kestrel" {',
                         'resource "artifactory_package_cleanup_policy" "old" {\n}\n\nresource "artifactory_local_go_repository" "kestrel" {'),
}
check = os.path.join(HERE, 'check_sbom.py')
r = subprocess.run([sys.executable, check], capture_output=True, text=True)
if r.returncode:
    sys.exit(f'the repository itself fails the check:\n{r.stdout}')
failed = []
for name, (f, old, new) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        for x in FILES:
            os.makedirs(os.path.dirname(os.path.join(tmp, x)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, x), os.path.join(tmp, x))
        text = open(os.path.join(tmp, f), encoding='utf-8').read()
        assert old in text, f'{name}: the case no longer matches {f}'
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(text.replace(old, new, 1))
        r = subprocess.run([sys.executable, check, tmp], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
