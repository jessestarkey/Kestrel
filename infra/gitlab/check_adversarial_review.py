"""Check adversarial code review: its criteria, reviewers, CODEOWNERS section, and findings. AP-2.10.1, AP-2.10.2, and AP-2.10.4.

The rules, from ASP Section 4:
  (1) Each criterion has an ID, a name, and paths or content patterns that compile, so it
      is checkable from the change itself. The criteria cover authentication, cryptography,
      partner release logic, the payload vendor split, agent tools, and new interfaces.
  (2) CODEOWNERS has a required Adversarial review section owned by the reviewers' group,
      listing exactly the criteria's paths.
  (3) Every designated reviewer has a GitLab account, a team, and a designation date. A
      reviewer who is not a founding reviewer did the required shadow reviews. Every team
      that merges code has a designated reviewer from outside it.
  (4) The criteria's next review is no more than a year after the clock.
  (5) ASP Section 4 links this configuration, the job, and the findings template, and
      states the record's heading.
  (6) Each finding record names its merge request, a known criterion, an application in
      the inventory, a severity, an owner, and a ticket. Its tier and due date are the
      VPMP's for its inputs, moved up for an application the VPMP lists.
  (7) A closed finding was re-reviewed and verified by a designated reviewer who did not
      write the fix, on or after the fix, or closed on a granted acceptance.

Run from the repository root:
    python infra/gitlab/check_adversarial_review.py [config] [codeowners] [findings-dir] [asp]
"""
import datetime as dt, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'vpmp'))
import tier as V  # noqa: E402

args = sys.argv[1:] + [None] * 4
cfg = yaml.safe_load(open(args[0] or os.path.join(ROOT, 'infra', 'pipeline', 'scripts', 'adversarial-review.yaml'), encoding='utf-8'))
co = open(args[1] or os.path.join(HERE, 'CODEOWNERS'), encoding='utf-8').read()
FINDINGS = args[2] or os.path.join(HERE, 'adversarial-findings')
asp = open(args[3] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
apps = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))['applications']
teams = yaml.safe_load(open(os.path.join(HERE, 'merge-separation.yaml'), encoding='utf-8'))['approver_groups']['teams']
acceptances = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8'))['acceptances']
tiers = V.load()
errors = []


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


# (1) Criteria.
SUBJECTS = {'authentication': 'Authentication', 'cryptography': 'Cryptography', 'partner release': 'Partner release',
            'payload vendor split': 'payload vendor', 'agent tools': 'AI agent', 'new interfaces': 'external interface'}
ids, paths = set(), []
for c in cfg.get('criteria', []):
    if not c.get('id') or not c.get('name') or c['id'] in ids:
        errors.append(f'criterion {c.get("id")}: needs a unique ID and a name')
    ids.add(c.get('id'))
    if not (c.get('paths') or c.get('content')):
        errors.append(f"criterion {c['id']}: names no path and no content pattern, so it cannot be checked from the change")
    for p in c.get('content', []):
        try:
            re.compile(p)
        except re.error as e:
            errors.append(f"criterion {c['id']}: pattern {p!r} does not compile ({e})")
    paths += c.get('paths', [])
for subject, word in SUBJECTS.items():
    if not any(word.lower() in c.get('name', '').lower() for c in cfg.get('criteria', [])):
        errors.append(f'criteria: none covers {subject}')

# (2) CODEOWNERS.
section, owners, listed, required = None, [], [], False
for line in co.splitlines():
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    m = re.fullmatch(r'(\^?)\[([^\]]+)\](?:\[(\d+)\])?\s*(.*)', line)
    if m:
        section = m.group(2)
        if section == 'Adversarial review':
            owners, required = m.group(4).split(), not m.group(1) and int(m.group(3) or 1) >= 1
    elif section == 'Adversarial review':
        listed.append(line.split()[0])
group = '@' + cfg['reviewers']['group']
if owners != [group] or not required:
    errors.append(f'CODEOWNERS: needs a required Adversarial review section owned by {group}')
if sorted(listed) != sorted(paths):
    errors.append(f'CODEOWNERS: the Adversarial review section lists {sorted(set(listed) ^ set(paths))} differently from the criteria')

# (3) Reviewers.
need = cfg['reviewers']['shadow_reviews_required']
designated = cfg['reviewers'].get('designated', [])
accounts = [r.get('gitlab') for r in designated]
if len(accounts) != len(set(accounts)):
    errors.append('reviewers: a GitLab account is designated twice')
for r in designated:
    if not (r.get('name') and r.get('gitlab') and r.get('team') and r.get('designated')):
        errors.append(f"reviewer {r.get('name')}: needs a name, a GitLab account, a team, and a designation date")
    if not r.get('founding') and len(r.get('shadow_reviews') or []) < need:
        errors.append(f"reviewer {r.get('name')}: designated without {need} shadow reviews")
for team in teams:
    if not any(r.get('team') != team for r in designated):
        errors.append(f'reviewers: no designated reviewer sits outside the {team} team')
for r in cfg['reviewers'].get('in_training', []):
    if r.get('gitlab') in accounts:
        errors.append(f"reviewer {r.get('name')}: is both designated and in training")

# (4) Annual review.
if day(cfg['next_review']) > clock + dt.timedelta(days=366):
    errors.append('criteria: the next review is more than a year away')

# (5) The ASP.
m = re.search(r'\n## 4\. Adversarial Code Review\n(.*?)\n## 5\.', asp.replace('\r\n', '\n'), re.S)
sec = m.group(1) if m else ''
for what, needle in {'the configuration': 'infra/pipeline/scripts/adversarial-review.yaml',
                     'the job': 'infra/pipeline/templates/adversarial-review.gitlab-ci.yml',
                     'the findings template': 'infra/gitlab/adversarial-findings/TEMPLATE.yaml',
                     "the record's heading": cfg['record']['heading']}.items():
    if needle not in sec:
        errors.append(f'ASP Section 4: does not name {what}')

# (6) and (7) Findings.
names = {r['name'] for r in designated}
granted = {a['id'] for a in acceptances if a.get('status') == 'granted'}
records = sorted(glob.glob(os.path.join(FINDINGS, '*.yaml')))
for path in records:
    if os.path.basename(path) == 'TEMPLATE.yaml':
        continue
    f = yaml.safe_load(open(path, encoding='utf-8'))
    fid = f.get('id', os.path.basename(path))
    if not re.fullmatch(r'ARF-\d{4}-\d{3,}', str(f.get('id'))) or os.path.basename(path) != f'{f.get("id")}.yaml':
        errors.append(f'{fid}: needs an ARF ID matching its file name')
    for k in ('merge_request', 'summary', 'owner', 'opened'):
        if not f.get(k):
            errors.append(f'{fid}: has no {k}')
    if f.get('criterion') not in ids:
        errors.append(f"{fid}: criterion {f.get('criterion')} is not one of the criteria")
    if f.get('severity') not in cfg['findings']['severities']:
        errors.append(f"{fid}: severity {f.get('severity')} is not one of {cfg['findings']['severities']}")
    if not re.fullmatch(cfg['findings']['ticket_project'] + r'-\d+', str(f.get('ticket'))):
        errors.append(f'{fid}: has no {cfg["findings"]["ticket_project"]} ticket')
    app = apps.get(f.get('application'))
    if not app:
        errors.append(f"{fid}: application {f.get('application')} has no record in the inventory")
        continue
    x = f.get('exposure') or {}
    if set(x) != {'exposed', 'automatable', 'total'} or not f.get('opened'):
        errors.append(f'{fid}: needs the exposed, automatable, and total inputs')
        continue
    intake = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'jira', 'records', app['intake']), encoding='utf-8'))
    move = app.get('mission_criticality') in tiers['move_up'] or (
        'agent-callable' in tiers['move_up'] and str(intake['answers'].get('Called by AI agents')).startswith('Yes'))
    want = V.decide(tiers, x['exposed'], False, x['automatable'], x['total'], move)
    if f.get('tier') != want or day(f.get('due')) != V.due(tiers, want, day(f['opened'])):
        errors.append(f"{fid}: the VPMP sets tier {want}, due {V.due(tiers, want, day(f['opened']))}, not {f.get('tier')} due {f.get('due')}")
    if not f.get('closed'):
        continue
    if f.get('accepted'):
        if f['accepted'] not in granted:
            errors.append(f"{fid}: closed on acceptance {f['accepted']}, which is not granted")
        continue
    fix, rr = f.get('fix') or {}, f.get('re_review') or {}
    if not (fix.get('date') and fix.get('by') and fix.get('change')):
        errors.append(f'{fid}: closed with no fix recorded, so it closed on an assertion')
    elif rr.get('result') != 'verified' or rr.get('by') not in names:
        errors.append(f'{fid}: closed without a designated reviewer verifying the fix by re-review')
    elif rr['by'] == fix['by']:
        errors.append(f'{fid}: re-reviewed by the person who wrote the fix')
    elif day(rr['date']) < day(fix['date']) or day(f['closed']) < day(rr['date']):
        errors.append(f'{fid}: re-reviewed before the fix, or closed before the re-review')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(ids)} adversarial review criteria in CODEOWNERS and the pipeline, {len(designated)} designated reviewers "
      f"covering every team, and {len([r for r in records if not r.endswith('TEMPLATE.yaml')])} finding records")
