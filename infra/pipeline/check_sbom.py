"""Check KESTREL's SBOM generation and storage. AP-2.11.1 and AP-2.11.4.

The rules:
  (1) The build image carries Syft, pinned by digest from Artifactory's mirror of its
      publisher's registry, and that mirror serves Syft's namespace.
  (2) The SBOM job reads the pushed image by digest from Artifactory, so it lists what the
      build resolved, and writes CycloneDX 1.6 JSON with at least one component.
  (3) The job attaches the SBOM to the image as a signed CycloneDX attestation, off the
      public transparency log, and verifies it after attaching.
  (4) The release gate verifies the SBOM attestation against the dev/test public key, and
      ASP Section 5 refuses a release that lacks one.
  (5) Artifactory defines no cleanup policy, so no image or SBOM is removed while a
      release that used it is kept.

Run from the repository root: python infra/pipeline/check_sbom.py [repository-root]
"""
import os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
errors = []


def read(*parts):
    return open(os.path.join(ROOT, *parts), encoding='utf-8').read()


# (1) Syft in the build image.
cf = read('infra', 'images', 'containers', 'build-base', 'Containerfile')
m = re.search(r'^COPY --from=artifactory\.kestrel\.mil/(\w+)/(\S+?)/syft:(v[\d.]+)@sha256:[0-9a-f]{64} /syft /usr/local/bin/syft$', cf, re.M)
if not m:
    errors.append('build-base: must copy Syft, pinned by digest, from an Artifactory mirror')
else:
    remotes = yaml.safe_load(read('infra', 'artifactory', 'repositories.yaml'))['images']['remotes']
    if f'{m[2]}/' not in remotes.get(m[1], {}).get('paths', []):
        errors.append(f'build-base: the {m[1]} mirror does not serve {m[2]}/')

# (2) and (3) Generation and storage.
tpl = read('infra', 'pipeline', 'templates', 'sbom.gitlab-ci.yml')
gen, _, ver = tpl.partition('\n.verify-sbom:')
for need, why in [("artifactory.kestrel.mil/*@sha256:*)", 'describe only an image in Artifactory, by digest'),
                  ('syft scan "registry:$IMAGE"', 'read the pushed image itself, not a manifest'),
                  ('-o cyclonedx-json@1.6=sbom.cdx.json', 'pin CycloneDX 1.6 JSON'),
                  ('(.components | length) > 0', 'refuse an SBOM with no components'),
                  ('cosign attest --key "$DEVTEST_SIGNING_KEY" --type cyclonedx --predicate sbom.cdx.json --tlog-upload=false "$IMAGE"',
                   'attach the SBOM to the image as a signed attestation, off the public transparency log'),
                  ('cosign verify-attestation', 'verify the attestation after attaching it'),
                  ('AZURE_ENVIRONMENT: AZUREUSGOVERNMENT', 'use Azure Government')]:
    if need not in gen:
        errors.append(f'SBOM job: must {why}')
image = re.findall(r'image: (\S+)', tpl)
runner = yaml.safe_load(read('infra', 'pipeline', 'runners.yaml'))['defaults']['image']
if not image or any(i != runner for i in image):
    errors.append(f'SBOM template: its jobs must run in the runners\' build image, {runner}')

# (4) The release gate.
if '--key infra/crypto/signing/devtest-signing.pub --insecure-ignore-tlog --type cyclonedx' not in ver \
        or '.predicateType == "https://cyclonedx.org/bom"' not in ver:
    errors.append('release gate: must verify the SBOM attestation against the dev/test public key')
if '- A missing signature, provenance attestation, or SBOM' not in read('tools', 'github', 'wiki', 'Application-Security-Plan.md'):
    errors.append('ASP Section 5: a missing SBOM must block a release')

# (5) Retention.
tf = read('infra', 'artifactory', 'main.tf')
if re.search(r'resource "artifactory_\w*cleanup\w*"', tf):
    errors.append('artifactory: a cleanup policy could remove an image or its SBOM')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Syft {m[3]} writes a CycloneDX 1.6 SBOM of every image, attached to its digest and verified at the release gate, '
      'and Artifactory keeps every image and SBOM')
