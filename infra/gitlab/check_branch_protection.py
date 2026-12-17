"""Check the branch protection standard, its central enforcement, and its scan. AP-4.1.1, AP-4.1.2, and AP-4.1.3.

The rules:
  (1) The standard has a rule for each requirement in the design: a second reviewer,
      passing checks, signed commits, and no administrator bypass. The daily scan
      evaluates exactly the standard's rules.
  (2) One merge request approval policy requires an approval on every merge to a
      protected branch, for the whole group, with every approval setting the standard
      relies on, no bypass of any kind, and an unenforceable rule failing closed.
  (3) The group push rule rejects unsigned commits and checks committers.
  (4) Every team subgroup maps to a team with developers, and drift issues carry a label
      and a restore deadline.
  (5) Every exception names a project in a team subgroup and only the standard's rules,
      says why and what stands in, was approved by the ISSM for at most 90 days, and has
      not expired on the demo clock.
  (6) The governance template runs the scan on the standard every day on the Platform
      Team's runner, reads its tokens from Key Vault, and keeps its report a year.
  (7) Splunk keeps the scan's job events and alerts on a failed or missed scan and on any
      change to the central policy or push rules.
  (8) A monthly job, on its own schedule, publishes the previous month's compliance
      report from the daily scans' reports, keeps it three years, and the ASP names it.

Run from the repository root: python infra/gitlab/check_branch_protection.py [standard] [policy]
"""
import datetime as dt, importlib.util, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 2
std = yaml.safe_load(open(args[0] or os.path.join(HERE, 'branch-protection.yaml'), encoding='utf-8'))
pol = yaml.safe_load(open(args[1] or os.path.join(HERE, 'security-policies', 'policy.yml'), encoding='utf-8'))
errors = []


def module(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(INFRA, *path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# (1) The requirements and the scan.
sys.path.insert(0, os.path.join(INFRA, 'pipeline', 'scripts'))
scan = module('branch_protection_scan', 'pipeline', 'scripts', 'branch_protection_scan.py')
ids = [r['id'] for r in std.get('rules', [])]
for need in ('second reviewer', 'passing checks', 'signed commits', 'no administrator bypass'):
    if need not in {r.get('requirement') for r in std.get('rules', [])}:
        errors.append(f'standard: no rule enforces "{need}"')
if set(ids) != set(scan.RULES) or len(ids) != len(set(ids)):
    errors.append(f'standard: its rules {sorted(ids)} must be exactly the ones the scan evaluates, {sorted(scan.RULES)}')
for r in std.get('rules', []):
    if not r.get('reads') or not r.get('expect'):
        errors.append(f"standard: rule {r.get('id')} must say what the scan reads and expects")

# (2) The central approval policy.
name = std.get('central', {}).get('approval_policy')
mine = [p for p in pol.get('approval_policy', []) if p.get('name') == name]
if len(mine) != 1:
    errors.append(f'security policy: needs exactly one approval policy named "{name}"')
else:
    p = mine[0]
    rules = p.get('rules', [])
    if p.get('enabled') is not True or not any(r.get('type') == 'any_merge_request' and r.get('branch_type') == 'protected'
                                               and r.get('commits') == 'any' and not r.get('branch_exceptions') for r in rules):
        errors.append('security policy: the second reviewer policy must be enabled for any merge request to any protected branch')
    acts = [a for a in p.get('actions', []) if a.get('type') == 'require_approval']
    if not acts or any((a.get('approvals_required') or 0) < 1 for a in acts):
        errors.append('security policy: the second reviewer policy must require at least one approval')
    s = p.get('approval_settings', {})
    for k in ('block_branch_modification', 'prevent_pushing_and_force_pushing', 'prevent_approval_by_author',
              'prevent_approval_by_commit_author', 'remove_approvals_with_new_commit', 'require_password_to_approve'):
        if s.get(k) is not True:
            errors.append(f'security policy: the second reviewer policy must set {k}')
    if p.get('bypass_settings') or p.get('policy_scope'):
        errors.append('security policy: the second reviewer policy must exempt no one and cover the whole group')
    if p.get('fallback_behavior', {}).get('fail') != 'closed':
        errors.append('security policy: an unenforceable second reviewer rule must fail closed')

# (3) Push rules.
pr = std.get('central', {}).get('group_push_rule', {})
if pr.get('reject_unsigned_commits') is not True or pr.get('commit_committer_check') is not True:
    errors.append('standard: the group push rule must reject unsigned commits and check committers')

# (4) Owners and tickets.
ent = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'entitlements.yaml'), encoding='utf-8'))
teams = set(next(b for b in ent['bundles'] if b['id'] == 'developer')['per_team'])
for sub, team in std.get('owners', {}).items():
    if team not in teams:
        errors.append(f'owners: {sub} maps to {team}, which has no developer bundle')
t = std.get('tickets', {})
if not t.get('label') or not isinstance(t.get('restore_within_days'), int) or not 0 < t['restore_within_days'] <= 30:
    errors.append('tickets: drift issues need a label and a restore deadline of at most 30 days')

# (5) Exceptions.
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
for e in std.get('exceptions', []):
    where = e.get('project', '?')
    if scan.owner(where, std) is None:
        errors.append(f'exception {where}: not a project in a team subgroup')
    if not e.get('rules') or set(e['rules']) - set(ids):
        errors.append(f'exception {where}: must excuse only the standard\'s rules, not {e.get("rules")}')
    if not e.get('reason') or not e.get('compensating') or e.get('approved_by') != 'ISSM':
        errors.append(f'exception {where}: needs a reason, a compensating measure, and the ISSM\'s approval')
    try:
        start, end = dt.date.fromisoformat(str(e['approved'])), dt.date.fromisoformat(str(e['expires']))
    except (KeyError, ValueError):
        errors.append(f'exception {where}: needs its approval and expiry dates')
        continue
    if not 0 < (end - start).days <= 90:
        errors.append(f'exception {where}: may last at most 90 days, not {(end - start).days}')
    if end < clock:
        errors.append(f'exception {where}: expired on {end}, so renew it or bring the project into line')

# (6) The scheduled job.
tpl = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'templates', 'governance-scans.gitlab-ci.yml'), encoding='utf-8'))
job, base = tpl.get('branch-protection-scan', {}), tpl.get('.governance-scan', {})
script = '\n'.join(job.get('script', []))
if 'branch_protection_scan.py infra/gitlab/branch-protection.yaml' not in script:
    errors.append('template: branch-protection-scan must run the scan on infra/gitlab/branch-protection.yaml')
if 'vault_secret.py kv-kestrel-plat-prod gitlab-governance-token' not in script or 'vault_secret.py kv-kestrel-plat-prod gitlab-drift-ticket-token' not in script:
    errors.append('template: the scan must read both of its tokens from Platform Prod\'s Key Vault')
if base.get('tags') != ['platform'] or base.get('rules') != [{'if': '$CI_PIPELINE_SOURCE == "schedule" && $GOVERNANCE_REPORT != "monthly"'}]:
    errors.append('template: the scans must run on the Platform Team\'s runner, on the schedule')
if 'branch-protection-report.json' not in job.get('artifacts', {}).get('paths', []) or job.get('artifacts', {}).get('expire_in') != '1 year':
    errors.append('template: the scan\'s report must be kept for a year')

# (8) The monthly compliance report.
monthly = tpl.get('branch-protection-monthly-report', {})
mscript = '\n'.join(monthly.get('script', []))
if monthly.get('extends') != '.governance-scan' or monthly.get('rules') != [{'if': '$CI_PIPELINE_SOURCE == "schedule" && $GOVERNANCE_REPORT == "monthly"'}]:
    errors.append('template: the monthly report must run on the Platform Team\'s runner, on its own monthly schedule only')
if 'branch_protection_monthly.py' not in mscript or '--gitlab "$CI_PROJECT_ID"' not in mscript or 'gitlab-governance-token' not in mscript:
    errors.append('template: the monthly report must read the daily scans\' reports from this project with the read-only token')
if set(monthly.get('artifacts', {}).get('paths', [])) != {'branch-protection-monthly.json', 'branch-protection-monthly.md'} \
        or monthly.get('artifacts', {}).get('expire_in') != '3 years':
    errors.append('template: the monthly report must be kept for three years')
monthly_mod = module('branch_protection_monthly', 'pipeline', 'scripts', 'branch_protection_monthly.py')
if monthly_mod.JOB != 'branch-protection-scan' or 'branch-protection-scan' not in tpl:
    errors.append('the monthly report must read the daily branch-protection-scan job')
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
if 'branch_protection_monthly.py' not in asp.split('## 5.')[1].split('\n## 6.')[0]:
    errors.append('ASP Section 5 must name the monthly branch protection compliance report')

# (7) Splunk.
render = module('splunk_render', 'splunk', 'render.py')
if not re.search(render.GUARD_JOB_REGEX, '"build_name": "branch-protection-scan",'):
    errors.append('splunk: the heavy forwarders must keep the branch-protection-scan job events')
det = open(os.path.join(INFRA, 'splunk', 'detections', 'pipeline-governance.yaml'), encoding='utf-8').read()
for want in ('"branch-protection-scan"', 'security_policy_update', 'security_policy_delete', 'group_push_rules_reject_unsigned_commits_updated',
             'project_push_rules_reject_unsigned_commits_updated'):
    if want not in det:
        errors.append(f'splunk: the governance detections must watch {want}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(ids)} branch protection rules, enforced at the group by the approval policy and push rule with no bypass, "
      f"scanned daily across {len(std['owners'])} team subgroups, with {len(std.get('exceptions', []))} unexpired exception")
