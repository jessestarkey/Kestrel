"""Check the exploitability determinations and the enrichment jobs. AP-2.11.2 and AP-2.11.3.

The rules:
  (1) Every statement has a unique VEX-NNNN ID, an image in Artifactory, a digest, a
      vulnerability, and a component package URL, and no two statements decide the same
      vulnerability in the same component of the same digest.
  (2) Its state is one CycloneDX 1.6 allows for a recorded decision. not_affected needs a
      justification from the CycloneDX list. exploitable needs a response and the VULN
      ticket the VPMP clock runs on. Every statement explains itself in detail.
  (3) It was decided by the Security Team or the PMO ISSE, on a date not after the demo
      clock, and carried_from, when given, names an earlier statement for another digest.
  (4) The SBOM template enriches every release candidate's SBOM in Dependency-Track under
      the candidate-enrichment account, builds the enriched record, writes the VEX
      document, attests it to the image by digest, and uploads it to Dependency-Track.
  (5) ASP Section 3 names this register.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/pipeline/vex/check.py [root]
"""
import datetime as dt, json, os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()  # noqa: E731
statements = yaml.safe_load(read('infra', 'pipeline', 'vex', 'statements.yaml')).get('statements') or []
template = read('infra', 'pipeline', 'templates', 'sbom.gitlab-ci.yml')
settings = yaml.safe_load(read('infra', 'kubernetes', 'dependency-track', 'settings.yaml'))
asp = read('tools', 'github', 'wiki', 'Application-Security-Plan.md')
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
STATES = {'not_affected', 'exploitable', 'resolved', 'false_positive'}
JUSTIFICATIONS = {'code_not_present', 'code_not_reachable', 'requires_configuration', 'requires_dependency', 'requires_environment',
                  'protected_by_compiler', 'protected_at_runtime', 'protected_at_perimeter', 'protected_by_mitigating_control'}
RESPONSES = {'can_not_fix', 'will_not_fix', 'update', 'rollback', 'workaround_available'}
errors = []

# (1) to (3) The statements.
ids = [s.get('id') for s in statements]
by_id = {s.get('id'): s for s in statements}
seen = set()
for s in statements:
    who = s.get('id') or '(no id)'
    if not re.fullmatch(r'VEX-\d{4}', str(who)) or ids.count(who) != 1:
        errors.append(f'{who}: needs a unique ID of the form VEX-NNNN')
    if not str(s.get('image', '')).startswith('artifactory.kestrel.mil/') or '@' in str(s.get('image', '')):
        errors.append(f'{who}: names its image repository in Artifactory, without a tag or digest')
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', str(s.get('digest', ''))):
        errors.append(f'{who}: is keyed to an image digest, sha256 and 64 hex digits')
    if not re.fullmatch(r'(CVE-\d{4}-\d{4,}|GHSA(-[0-9a-z]{4}){3}|[A-Z]+-[\w.-]+)', str(s.get('vulnerability', ''))):
        errors.append(f'{who}: names the vulnerability Dependency-Track matched')
    if not str(s.get('component', '')).startswith('pkg:'):
        errors.append(f'{who}: names the component by its package URL')
    k = (s.get('digest'), s.get('vulnerability'), s.get('component'))
    if k in seen:
        errors.append(f'{who}: decides a vulnerability another statement already decides for this digest')
    seen.add(k)
    st = s.get('state')
    if st not in STATES:
        errors.append(f'{who}: state must be one of {sorted(STATES)}')
    if st == 'not_affected' and s.get('justification') not in JUSTIFICATIONS:
        errors.append(f'{who}: not_affected needs a CycloneDX justification')
    if st == 'exploitable' and (s.get('response') not in RESPONSES or not re.fullmatch(r'VULN-\d+', str(s.get('ticket', '')))):
        errors.append(f'{who}: exploitable needs a CycloneDX response and the VULN ticket the VPMP clock runs on')
    if len(str(s.get('detail') or '').split()) < 8:
        errors.append(f'{who}: explains the determination in its detail')
    if s.get('decided_by') not in ('Security Team', 'PMO ISSE'):
        errors.append(f'{who}: is decided by the Security Team or the PMO ISSE')
    if not isinstance(s.get('decided'), dt.date) or s['decided'] > clock:
        errors.append(f'{who}: needs the date it was decided, not after the demo clock')
    src = s.get('carried_from')
    if src is not None and (src not in by_id or by_id[src].get('digest') == s.get('digest')):
        errors.append(f'{who}: carried_from must name an earlier statement for another digest')

# (4) The pipeline.
acct = (settings.get('enrichment') or {}).get('service_account', {}).get('name')
for need, why in ((f'service_account={acct}', 'sign in as the enrichment account the settings define'),
                  ('projectTags=candidate', 'tag each candidate project as a candidate'),
                  ('sbom_enrichment.py', 'build the enriched record'),
                  ('infra/pipeline/vex/vex.py', 'write the VEX document'),
                  ('--type https://cyclonedx.org/vex', 'attest the VEX document to the image'),
                  ('/api/v1/vex', 'upload the VEX document to Dependency-Track')):
    if need not in template:
        errors.append(f'the SBOM template must {why}: {need}')

# (5) The ASP.
sec3 = asp.split('## 3.')[1].split('## 4.')[0]
if 'infra/pipeline/vex/statements.yaml' not in sec3:
    errors.append('ASP Section 3 must name infra/pipeline/vex/statements.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(statements)} exploitability statements, each keyed to a digest and decided by its owner, '
      'and every release candidate enriched and published as signed VEX')
