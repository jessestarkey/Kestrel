"""Check KESTREL's container hardening benchmark and its waiver register. AP-2.16.1 and AP-2.16.2.

The rules:
  (1) Trivy runs from its pinned image in Artifactory with only its embedded checks, reads
      both the image's configuration and the release's manifests, and the gate applies
      this benchmark before signing.
  (2) Every required check has a unique ID and a target, and names the runtime baseline
      setting or Pod Security Standard control it enforces. The settings named exist,
      and the benchmark covers the four the design names: a non-root user in both the
      image and the manifest, a read-only root filesystem, dropped capabilities, and
      resource limits.
  (3) Every waiver has a unique ID, a kind, a project, a subject, and rules that kind can
      waive: required checks for images and manifests, and build profile properties for
      binaries. It states its justification, compensating control, owner, and residual
      risk on the risk charter's scale.
  (4) Every waiver rests on an approved board decision dated the day it says, expires no
      more than a year later, and has not expired on the demo clock. A residual risk
      above Very Low needs a Risk Acceptance Process (RK-1.4) record.
  (5) A waiver for one of this repository's own manifests names a file that exists, and
      the register is reviewed each quarter.
  (6) The ASP points to the benchmark and the register, routes a waiver above Very Low
      through RK-1.4, and states the review lead time the register sets.
  (7) SAR-2030-010. Every waiver has a next review date on or after its approval and at
      least the register's lead time, no less than 30 days, before its expiry. The demo
      clock has not passed that date, so a waiver is decided again while its term still
      runs. Each recorded lapse names its dates, its cause, and the program's response.

Run from the repository root: python infra/policy/hardening/check.py [benchmark] [waivers]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 2
bench = yaml.safe_load(open(args[0] or os.path.join(HERE, 'benchmark.yaml'), encoding='utf-8'))
reg = yaml.safe_load(open(args[1] or os.path.join(HERE, 'waivers.yaml'), encoding='utf-8'))
std = yaml.safe_load(open(os.path.join(INFRA, 'policy', 'coding-standard', 'standard.yaml'), encoding='utf-8'))
baseline = yaml.safe_load(open(os.path.join(INFRA, 'kubernetes', 'runtime-baseline', 'baseline.yaml'), encoding='utf-8'))
log = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
SELF = 'platform/infrastructure'  # this repository's project
SCALE = ('Very Low', 'Low', 'Moderate', 'High', 'Very High')
PSS = {'Host Namespaces', 'HostPath Volumes', 'Privileged Containers', 'Capabilities', 'Host Ports'}
errors = []

# (1) The scanner and the template.
img = bench.get('scanner', {}).get('image', '')
if not re.fullmatch(r'artifactory\.kestrel\.mil/dockerhub/aquasec/trivy:\d+\.\d+\.\d+', img):
    errors.append(f'scanner: {img!r} is not a pinned Trivy release from Artifactory')
tpl = yaml.safe_load(open(os.path.join(ROOT, bench.get('template', '')), encoding='utf-8'))
scan, gate = tpl.get('container-hardening-scan', {}), tpl.get('container-hardening-gate', {})
script = ' '.join(scan.get('script', []))
if tpl.get('variables', {}).get('TRIVY_IMAGE') != img or scan.get('image', {}).get('name') != '$TRIVY_IMAGE':
    errors.append('template: must run the benchmark\'s pinned Trivy image')
for need in ('trivy image --skip-check-update --scanners misconfig --image-config-scanners misconfig', 'trivy config --skip-check-update', '"$MANIFESTS"', '"$IMAGE"'):
    if need not in script:
        errors.append(f'template: the scan must run {need}')
if not any('hardening_gate.py' in s for s in gate.get('script', [])):
    errors.append('template: the gate job must apply the benchmark with hardening_gate.py')

# (2) The required checks.
req = bench.get('required', [])
ids = [c.get('id') for c in req]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{i}: listed twice')
settings = {s['id'] for s in baseline['settings']}
for c in req:
    if c.get('target') not in ('image', 'manifest') or not c.get('title'):
        errors.append(f"{c.get('id')}: needs its target, image or manifest, and its title")
    if c.get('enforces') not in settings | PSS:
        errors.append(f"{c.get('id')}: enforces {c.get('enforces')!r}, which is no runtime baseline setting or Pod Security Standard control")
covered = {(c.get('target'), c.get('enforces')) for c in req}
for target, setting, what in (('image', 'RB-04', 'a non-root image user'), ('manifest', 'RB-04', 'a non-root container'),
                              ('manifest', 'RB-07', 'a read-only root filesystem'), ('manifest', 'RB-05', 'dropped capabilities'),
                              ('manifest', 'RB-09', 'resource limits')):
    if (target, setting) not in covered:
        errors.append(f'the benchmark has no required check for {what}')

# (3) to (5) The waivers.
by_kind = {'image': {c['id'] for c in req if c.get('target') == 'image'},
           'manifest': {c['id'] for c in req if c.get('target') == 'manifest'},
           'binary': {p for prof in std['build_hardening']['profiles'].values() for p in prof['required']},
           # A release that cannot meet a stage setting of the runtime baseline. AP-4.4.2.
           'runtime': {s['id'] for s in baseline['settings'] if s['enforced_by']['kind'] == 'stage'}}
lead = reg.get('review_lead_days')
if not isinstance(lead, int) or lead < 30:
    errors.append('review_lead_days: each waiver is decided again at least 30 days before it expires')
    lead = 30
decisions = {m[0]: dt.date.fromisoformat(m[1]) for m in re.findall(r'^\| (CCB-\d{4}-\d{3}) \| (\d{4}-\d{2}-\d{2}) \|[^\n]*\| Approved \|', log, re.M)}
wids = [w.get('id') for w in reg.get('waivers') or []]
for i in sorted({i for i in wids if wids.count(i) > 1}):
    errors.append(f'{i}: two waivers share this ID')
for w in reg.get('waivers') or []:
    who = w.get('id')
    kind = w.get('kind')
    if kind not in by_kind:
        errors.append(f'{who}: kind must be image, manifest, binary, or runtime')
        continue
    if not w.get('project') or not w.get('subject') or not w.get('rules'):
        errors.append(f'{who}: needs its project, subject, and rules')
    for r in sorted(set(w.get('rules') or []) - by_kind[kind]):
        errors.append(f'{who}: {r} is not a rule a {kind} waiver can waive')
    for f in ('justification', 'compensating_control', 'owner'):
        if not str(w.get(f) or '').strip():
            errors.append(f'{who}: needs its {f}')
    if w.get('residual_risk') not in SCALE:
        errors.append(f"{who}: residual risk {w.get('residual_risk')!r} is not on the risk charter's scale")
    elif w['residual_risk'] != 'Very Low' and str(w.get('risk_acceptance', 'Not required')).strip().lower() in ('', 'not required', 'none'):
        errors.append(f'{who}: a residual risk above Very Low needs a Risk Acceptance Process (RK-1.4) record')
    when = decisions.get(w.get('decision'))
    if not when:
        errors.append(f"{who}: {w.get('decision')!r} is not an approved board decision")
    elif w.get('approved') != when:
        errors.append(f'{who}: its approval date is not its decision\'s date, {when}')
    exp = w.get('expires')
    if not isinstance(exp, dt.date):
        errors.append(f'{who}: needs an expiry date')
    else:
        if when and exp > when.replace(year=when.year + 1):
            errors.append(f'{who}: expires more than a year after its decision')
        if exp < clock:
            errors.append(f'{who}: expired on {exp}, so it must be decided again')
    if kind == 'manifest' and w.get('project') == SELF and not os.path.exists(os.path.join(ROOT, str(w.get('subject')))):
        errors.append(f"{who}: {w.get('subject')} does not exist")
    # (7) Review before expiry.
    nxt = w.get('next_review')
    if not isinstance(nxt, dt.date):
        errors.append(f'{who}: needs a next review date, when the board decides it again')
    elif isinstance(exp, dt.date):
        if (exp - nxt).days < lead:
            errors.append(f'{who}: its next review, {nxt}, must fall at least {lead} days before its expiry, {exp}')
        if isinstance(w.get('approved'), dt.date) and nxt < w['approved']:
            errors.append(f'{who}: its next review falls before its approval')
        if nxt < clock:
            errors.append(f'{who}: passed its next review on {nxt} with no new decision, so it will lapse')
    for lp in w.get('lapses') or []:
        a, b = lp.get('from'), lp.get('to')
        if not (isinstance(a, dt.date) and isinstance(b, dt.date) and a < b) or not lp.get('cause') or not lp.get('response'):
            errors.append(f'{who}: each lapse names its dates in order, its cause, and the response')
if reg.get('review_cycle') != 'Periodic (Quarterly)':
    errors.append('the register must be reviewed each quarter')

# (6) The ASP.
for need in ('infra/policy/hardening/benchmark.yaml', 'infra/policy/hardening/waivers.yaml', 'Risk Acceptance Process (`RK-1.4`)',
             f'at least {lead} days before its expiry'):
    if need not in asp.split('## 3.')[1].split('## 4.')[0]:
        errors.append(f'ASP Section 3: must name {need}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'The container hardening benchmark requires {len(req)} checks through pinned Trivy, '
      f"and every one of the register's {len(wids)} waivers rests on an approved decision, expires within a year, "
      f"and is decided again at least {lead} days before it expires")
