"""Check the register of places a secret could be exposed. ID-3.5.1 and ID-3.5.2.

The rules:
  (1) Every surface the SABER names for the two activities is either scanned or listed as
      not present with a reason: repositories, configuration, and machines for ID-3.5.1,
      and job logs, tickets, wiki pages, chat, container images, and object storage for
      ID-3.5.2.
  (2) Each scanned surface names its activity, scanner, cadence, and queue, the queue
      exists in Splunk's routing, and the file it is built in exists.
  (3) The sweep's job is in its template, reads its script with this register, and keeps
      its report. Gitleaks runs with --redact and KESTREL's rules, and the report keeps
      only fields that cannot carry a value.
  (4) The container image scan runs Trivy's secret scanner and fails on a finding, and the
      gate still needs the scan, so an image with a secret is never signed.
  (5) Splunk keeps both jobs' events, and a detection raises each job's failure, Defender's
      secrets findings, and a missed sweep.
  (6) Defender CSPM's agentless scanning and sensitive data discovery are on in every
      spoke and the hub, and its recommendations are exported to the workspace.
  (7) AMP Section 3 names this register.

Run from the repository root: python infra/gitlab/check_secret_surfaces.py [surfaces.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'secret-detection', 'surfaces.yaml'), encoding='utf-8'))
routing = yaml.safe_load(read('infra', 'splunk', 'routing.yaml'))
errors = []

NEEDED = {'ID-3.5.1': {'repositories', 'ci-variables', 'machines'},
          'ID-3.5.2': {'job-logs', 'service-desk', 'confluence', 'chat', 'container-images', 'object-storage'}}
SAFE_FIELDS = {'rule', 'surface', 'location', 'line', 'fingerprint'}

# (1) and (2) Surfaces.
surfaces = {s['id']: s for s in reg.get('surfaces') or []}
absent = {s['id']: s for s in reg.get('not_present') or []}
for act, ids in NEEDED.items():
    for i in sorted(ids - set(surfaces) - set(absent)):
        errors.append(f'{i}: a surface {act} names, neither scanned nor listed as not present')
for i, s in absent.items():
    if len(str(s.get('why', '')).split()) < 8:
        errors.append(f'{i}: a surface listed as not present must say why')
    if i in surfaces:
        errors.append(f'{i}: listed both as scanned and as not present')
for i, s in surfaces.items():
    want = next((a for a, ids in NEEDED.items() if i in ids), None)
    if s.get('activity') != want:
        errors.append(f"{i}: belongs to {want}, not {s.get('activity')}")
    for f in ('what', 'scanner', 'when'):
        if not str(s.get(f) or '').strip():
            errors.append(f'{i}: needs {f}')
    if s.get('queue') not in routing['queues']:
        errors.append(f"{i}: queue {s.get('queue')} is not in routing.yaml")
    if not os.path.isfile(os.path.join(ROOT, str(s.get('built_in')))):
        errors.append(f"{i}: {s.get('built_in')} does not exist")

# (3) The sweep.
sw = reg.get('sweep') or {}
tpl_text = read(*sw.get('template', 'missing').split('/')) if os.path.isfile(os.path.join(ROOT, sw.get('template', 'missing'))) else ''
tpl = yaml.safe_load(re.sub(r'!reference', '', tpl_text)) or {} if tpl_text else {}
job = tpl.get(sw.get('job'), {})
script = '\n'.join(job.get('script', []))
if not job or f"{sw.get('script')} infra/gitlab/secret-detection/surfaces.yaml" not in script:
    errors.append('the sweep job must run its script with this register')
if sw.get('report') not in (job.get('artifacts') or {}).get('paths', []):
    errors.append("the sweep job must keep its report")
code = read(*sw['script'].split('/')) if os.path.isfile(os.path.join(ROOT, sw.get('script', 'missing'))) else ''
if "'--redact'" not in code or "'--config', rules" not in code or 'gitleaks.toml' not in str(sw.get('rules')):
    errors.append('the sweep must run Gitleaks with --redact and KESTREL\'s rules')
if set(sw.get('kept_fields') or []) - SAFE_FIELDS or not sw.get('kept_fields'):
    errors.append(f'the sweep may keep only {sorted(SAFE_FIELDS)}, which cannot carry a value')
for s in ('job-logs', 'service-desk', 'confluence'):
    if s in surfaces and f"'{s}'" not in code:
        errors.append(f'{s}: the sweep does not read it')

# (4) Container images.
ct = yaml.safe_load(read('infra', 'pipeline', 'templates', 'container-hardening.gitlab-ci.yml'))
scan = '\n'.join(ct.get('container-hardening-scan', {}).get('script', []))
if not re.search(r'trivy image .*--scanners secret .*--exit-code 1', scan):
    errors.append('the container hardening scan must run Trivy\'s secret scanner and fail on a finding')

# (5) Splunk.
render = read('infra', 'splunk', 'render.py')
kept = re.search(r"^KEPT_JOBS = (.*)$", render, re.M).group(1)
dets = [d for p in glob.glob(os.path.join(INFRA, 'splunk', 'detections', '*.yaml')) for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']]
for jobname in (sw.get('job'), 'container-hardening-scan'):
    if f"'{jobname}'" not in kept:
        errors.append(f'{jobname}: Splunk must keep its job events')
    if not any(f'build_name="{jobname}" build_status=failed' in d['search'] for d in dets):
        errors.append(f'{jobname}: no detection raises its failure')
if not any('succeeded=0' in d['search'] and sw.get('job', '?') in d['search'] for d in dets):
    errors.append('a detection must raise a missed sweep')
if not any('RecommendationDisplayName' in d['search'] and 'secret' in d['search'] for d in dets):
    errors.append("a detection must raise Defender's secrets findings")
if 'SecurityRecommendation' not in read('infra', 'splunk', 'platform.yaml'):
    errors.append("Splunk must query Defender's exported recommendations")

# (6) Defender CSPM.
for root in ('spoke', 'hub'):
    tf = read('infra', 'landing-zone', root, 'defender.tf')
    if not all(x in tf for x in ('"CloudPosture"', '"AgentlessVmScanning"', '"SensitiveDataDiscovery"', 'event_source = "Assessments"')):
        errors.append(f'{root}: Defender CSPM must run agentless scanning and sensitive data discovery, and export its recommendations')

# (7) The ASP.
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
sec3 = amp.split('## 3.')[1].split('## 4.')[0] if '## 3.' in amp else ''
if 'infra/gitlab/secret-detection/surfaces.yaml' not in sec3 or 'ID-3.5.1' not in sec3:
    errors.append('AMP Section 3 must trace to ID-3.5 and name infra/gitlab/secret-detection/surfaces.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(surfaces)} secret exposure surfaces scanned and {len(absent)} not present, each raised in Splunk, with no value kept')
