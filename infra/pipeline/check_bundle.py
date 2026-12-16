"""Check the release bundle integrity template and its alerting. AP-4.2.1 and AP-4.2.2.

The rules:
  (1) Assembly runs on the protected release runner, for release tags only, records the
      bundle with bundle_manifest.py, and signs the manifest with the release key held
      in Key Vault, kept off the public transparency log.
  (2) Verification checks the manifest's signature against the release key's public half
      in infra/crypto/signing before it checks any member, on the release runner.
  (3) Nothing can let a failed verification through: no allow_failure, no manual or
      on-failure rule, and no exit code passed over.
  (4) The release key the template names is the one the image signing template uses.
  (5) Splunk keeps every verify-bundle-<target> job's events, and a failure is a critical
      finding in the threat domain, worked through incident response.

Run from the repository root: python infra/pipeline/check_bundle.py [template]
"""
import importlib.util, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)


class Loader(yaml.SafeLoader):
    """Reads GitLab CI YAML, whose !reference tag the safe loader does not know."""


Loader.add_constructor('!reference', lambda loader, node: loader.construct_sequence(node))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'templates', 'bundle-integrity.gitlab-ci.yml')
tpl = yaml.load(open(path, encoding='utf-8'), Loader=Loader)
sign = yaml.load(open(os.path.join(HERE, 'templates', 'image-signing.gitlab-ci.yml'), encoding='utf-8'), Loader=Loader)
errors = []
a, v = tpl.get('.assemble-bundle', {}), tpl.get('.verify-bundle', {})
script_a, script_v = a.get('script', []), v.get('script', [])

# (1) Assembly.
if a.get('tags') != ['release'] or a.get('rules') != [{'if': '$CI_COMMIT_TAG'}]:
    errors.append('assemble: must run on the protected release runner, for release tags only')
if not any('bundle_manifest.py assemble' in s for s in script_a):
    errors.append('assemble: must record the bundle with bundle_manifest.py assemble')
signs = [s for s in script_a if s.startswith('cosign sign-blob')]
if len(signs) != 1 or '--key "$RELEASE_SIGNING_KEY"' not in signs[0] or '--tlog-upload=false' not in signs[0] or 'release-manifest.json' not in signs[0]:
    errors.append('assemble: must sign release-manifest.json once with the release key, off the transparency log')
elif script_a.index(signs[0]) < next((i for i, s in enumerate(script_a) if 'bundle_manifest.py assemble' in s), 99):
    errors.append('assemble: must sign the manifest after it is written')

# (2) Verification order and key.
keyfile = tpl.get('variables', {}).get('RELEASE_SIGNING_PUBLIC_KEY', '')
if not os.path.exists(os.path.join(ROOT, keyfile)) or not keyfile.startswith('infra/crypto/signing/release'):
    errors.append(f'verify: must check the signature against the release key\'s public half in infra/crypto/signing, not {keyfile!r}')
first = script_v[0] if script_v else ''
if not first.startswith('cosign verify-blob') or '--key "$RELEASE_SIGNING_PUBLIC_KEY"' not in first:
    errors.append('verify: must check the manifest\'s signature first, against the release public key')
if not any('bundle_manifest.py verify' in s and '--tag "$CI_COMMIT_TAG"' in s for s in script_v):
    errors.append('verify: must check every member against the manifest for the tag being deployed')
if v.get('tags') != ['release']:
    errors.append('verify: must run on the protected release runner')

# (3) No way around a failure.
for name, job in (('assemble', a), ('verify', v)):
    if job.get('allow_failure') not in (None, False):
        errors.append(f'{name}: must not allow failure')
    if any(r.get('when') in ('manual', 'on_failure', 'always') for r in job.get('rules', [])) or job.get('when'):
        errors.append(f'{name}: must not run manually or past a failure')
    if any(re.search(r'\|\|\s*true|;\s*true\b|set \+e', s) for s in job.get('script', [])):
        errors.append(f'{name}: must not pass over a failed command')
if v.get('allow_failure') is not False:
    errors.append('verify: must state allow_failure: false, so a project cannot inherit a looser default')

# (4) The same release key.
if sign.get('variables', {}).get('RELEASE_SIGNING_KEY', '').split('/')[-1] != 'release-signing' or \
        not keyfile.endswith('release-signing.pub'):
    errors.append('the bundle must be signed and checked with the release-signing key the image signing template uses')

# (5) Splunk.
spec = importlib.util.spec_from_file_location('splunk_render', os.path.join(INFRA, 'splunk', 'render.py'))
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)
if not re.search(render.GUARD_JOB_REGEX, '"build_name": "verify-bundle-mt1-prod",'):
    errors.append('splunk: the heavy forwarders must keep every verify-bundle-<target> job event')
dets = yaml.safe_load(open(os.path.join(INFRA, 'splunk', 'detections', 'pipeline-governance.yaml'), encoding='utf-8'))['detections']
d = [x for x in dets if 'build_name="verify-bundle-*"' in x['search'] and 'build_status=failed' in x['search']]
if len(d) != 1 or d[0]['severity'] != 'critical' or d[0]['security_domain'] != 'threat':
    errors.append('splunk: a failed bundle verification must raise one critical finding in the threat domain')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print('The release manifest is signed with the release key at assembly, verified against its public half before '
      'every member at each deployment with no override, and a failure is a critical Splunk finding')
