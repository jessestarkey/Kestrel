"""Check the pipeline evidence register. AP-5.11.1 to AP-5.11.3, under ASP Section 6.

The rules:
  (1) Every type names a SIP activity whose outcome claims at least one control in the
      SADD, so every artifact it files carries a control tag.
  (2) Every type's job and file appear in its pipeline template, or, for GitLab's own
      scanners, in the release gate's report list, so the collection job fetches a file
      that exists. No two types share a job.
  (3) Every type runs per release or daily, and each run rule has a window. The periodic
      windows cover the four ConMon periods, each at least as long as its period.
  (4) The export runs quarterly as OSCAL, and the collection template runs collect.py on
      the release runner for both run types.
  (5) Only the release runner and the evidence filing job's runner may append to the
      repository, and the collection job runs on the release runner.
  (6) ASP Section 6 names the register, the freshness report, and the export.

Run from the repository root: python tools/evidence/check_pipeline.py [pipeline.yaml]
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from collect import claims  # noqa: E402

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'pipeline.yaml'), encoding='utf-8'))
TPL = os.path.join(ROOT, 'infra', 'pipeline', 'templates')
activities = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['activities']
claimed = claims()
gate = open(os.path.join(TPL, 'release-gate.gitlab-ci.yml'), encoding='utf-8').read()
asp = ' '.join(open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read().split())
errors = []

# (1), (2), (3)
jobs = [t['job'] for t in reg['types']]
for j in sorted({j for j in jobs if jobs.count(j) > 1}):
    errors.append(f'{j}: two types name the same job')
for t in reg['types']:
    if t['activity'] not in activities:
        errors.append(f"{t['id']}: {t['activity']} is not a SIP activity")
    elif not claimed.get('.'.join(t['activity'].split('.')[:2])):
        errors.append(f"{t['id']}: {t['activity']}'s outcome claims no control, so its artifacts would carry no tag")
    path = os.path.join(TPL, t['template'])
    text = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    in_gate = f"{t['job']}:{os.path.basename(t['file'])}" in gate
    if not in_gate and not (t['job'] in text and os.path.basename(t['file']) in text):
        errors.append(f"{t['id']}: {t['template']} does not write {t['file']} from {t['job']}")
    if t['runs'] not in reg['runs']:
        errors.append(f"{t['id']}: runs {t['runs']}, which has no window")
for name, rule in reg['runs'].items():
    if not 0 < rule.get('at_most_days', 0) <= 365:
        errors.append(f'runs {name}: needs a window of at most a year')
NOMINAL = {'Periodic (Monthly)': 28, 'Periodic (Quarterly)': 90, 'Periodic (Semi-Annual)': 181, 'Periodic (Annual)': 365}
for period, days in NOMINAL.items():
    if not days <= reg['periodic_days'].get(period, 0) <= days + 3:
        errors.append(f'{period}: its window must match the period')
if not 0 < reg['grace_days'] <= 30:
    errors.append('the grace period runs at most 30 days')

# (4) and (5)
ex = reg['export']
if ex['cadence'] != 'Periodic (Quarterly)' or 'OSCAL' not in ex['format']:
    errors.append('export: quarterly, as OSCAL')
ctpl = open(os.path.join(TPL, 'evidence-collection.gitlab-ci.yml'), encoding='utf-8').read()
for runs in reg['runs']:
    if f'collect.py --runs {runs}' not in ctpl:
        errors.append(f'the collection template never collects the {runs} artifacts')
if not re.search(r'^  tags: \[release\]$', ctpl, re.M):
    errors.append('the collection job runs on the release runner, which holds the append grant')
work = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'workloads.yaml'), encoding='utf-8'))['identities']
appenders = sorted(w['name'] for w in work if 'append' in w.get('evidence_grants', []))
if appenders != ['runner-platform', 'runner-release']:
    errors.append(f'only the filing and collection runners append to the repository, not {appenders}')

# (6)
for phrase in ('pipeline.yaml', 'freshness.py', 'export.py', 'OSCAL', 'each quarter'):
    if phrase not in asp:
        errors.append(f'ASP Section 6 does not state {phrase!r}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Pipeline evidence: {len(reg['types'])} artifact types filed as produced and tagged to their controls, exported each quarter as OSCAL")
