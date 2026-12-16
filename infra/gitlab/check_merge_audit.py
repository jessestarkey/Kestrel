"""Check the approval audit record and the merge separation check. AP-4.3.1 and AP-4.3.2.

The rules:
  (1) GitLab streams the KESTREL group's audit events to Splunk, into an index that hashes
      its records, and no Platform Team group holds a Splunk role that could change them.
  (2) Splunk alerts on a bypassed approval or protection, a merge with a policy violation,
      a change to the central policy, and a changed or silent audit stream.
  (3) GitLab refuses an approval by the author or a committer at the merge, through the
      group's approval policy.
  (4) The merge separation rules give every team with developers a subgroup and an
      approver group named for it, match the branch protection standard's subgroups,
      require at least one approval, and tie accounts to people by employeeId.
  (5) The merge-separation job runs on the protected release runner for release tags,
      cannot be allowed to fail, reads its GitLab token from Key Vault, and keeps its
      result. Splunk keeps its job events and raises its failure.

Run from the repository root: python infra/gitlab/check_merge_audit.py [config] [template]
"""
import importlib.util, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
args = sys.argv[1:] + [None] * 2
cfg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'merge-separation.yaml'), encoding='utf-8'))
load = lambda *p: yaml.safe_load(open(os.path.join(INFRA, *p), encoding='utf-8'))
errors = []

# (1) The stream, the index, and who can change it.
stream = load('gitlab', 'audit-streaming.yaml')['destination']
sources = load('splunk', 'sources.yaml')
src = next((s for s in sources['sources'] if s['id'] == 'source-control'), None)
if stream.get('group') != 'kestrel' or 'sourcetype=gitlab:audit' not in stream.get('url', '') or not src:
    errors.append('stream: the KESTREL group must stream its audit events to Splunk as gitlab:audit')
else:
    if f"index={src['index']}" not in stream['url']:
        errors.append(f"stream: the audit events must land in the source's index, {src['index']}")
    conf = open(os.path.join(INFRA, 'splunk', 'apps', 'kestrel_indexes', 'default', 'indexes.conf'), encoding='utf-8').read()
    block = re.search(rf"^\[{src['index']}\]\n(.*?)(?=^\[|\Z)", conf.replace('\r\n', '\n'), re.S | re.M)
    if not block or 'enableDataIntegrityControl = true' not in block.group(1):
        errors.append(f"splunk: the {src['index']} index must hash its records")
for g in load('identity', 'roles.yaml')['groups']:
    if g.get('team') == 'Platform Team' and {'splunk/admin', 'splunk/can_delete'} & set(g.get('roles', [])):
        errors.append(f"{g['group']}: a Platform Team group may not hold a Splunk role that changes records")

# (2) The detections.
det = open(os.path.join(INFRA, 'splunk', 'detections', 'pipeline-governance.yaml'), encoding='utf-8').read()
for want in ('security_policy_merge_request_bypass', 'security_policy_protected_branch_bypass', 'security_policy_merge_request_merged_with_policy_violations',
             'merge_request_merged_with_dismissed_security_policy', 'security_policy_update', 'destroy_event_streaming_destination',
             'tstats count AS events WHERE index=app sourcetype="gitlab:audit"', 'build_name="merge-separation" build_status=failed'):
    if want not in det:
        errors.append(f'splunk: the governance detections must watch {want}')

# (3) Account-level refusal at the merge.
std = load('gitlab', 'branch-protection.yaml')
pol = load('gitlab', 'security-policies', 'policy.yml')
p = next((x for x in pol.get('approval_policy', []) if x.get('name') == std['central']['approval_policy']), {})
s = p.get('approval_settings', {})
if s.get('prevent_approval_by_author') is not True or s.get('prevent_approval_by_commit_author') is not True or p.get('bypass_settings'):
    errors.append('security policy: GitLab must refuse approval by the author or a committer, with no bypass')

# (4) The separation rules.
ent = load('identity', 'entitlements.yaml')
dev = next(b for b in ent['bundles'] if b['id'] == 'developer')
teams = cfg.get('approver_groups', {}).get('teams', {})
if set(teams) != set(std['owners']):
    errors.append(f"config: the approver subgroups {sorted(teams)} must be the standard's, {sorted(std['owners'])}")
for team in dev['per_team']:
    sub = next((k for k, v in std['owners'].items() if v == team), None)
    if not sub or not re.fullmatch(r'KESTREL-[A-Z0-9]+-Developers', teams.get(sub, '')):
        errors.append(f'config: {team} needs a subgroup and a KESTREL-<team>-Developers approver group')
if not isinstance(cfg.get('min_approvals'), int) or cfg['min_approvals'] < 1:
    errors.append('config: at least one approval must remain after the checks')
if cfg.get('person_attribute') != 'employeeId' or not cfg.get('upn_domain'):
    errors.append('config: accounts must resolve to a person by employeeId, under the program UPN domain')
if not cfg.get('graph', '').startswith('https://dod-graph.microsoft.us'):
    errors.append("config: Graph must be the DoD tenant's endpoint")

# (5) The job.
tpl = yaml.safe_load(open(args[1], encoding='utf-8')) if args[1] else load('pipeline', 'templates', 'merge-separation.gitlab-ci.yml')
job = tpl.get('merge-separation', {})
script = '\n'.join(job.get('script', []))
if job.get('tags') != ['release'] or job.get('rules') != [{'if': '$CI_COMMIT_TAG'}] or job.get('allow_failure') is not False:
    errors.append('template: merge-separation must run on the release runner for release tags and never be allowed to fail')
if 'vault_secret.py kv-kestrel-plat-prod gitlab-guard-token' not in script or 'merge_separation.py infra/gitlab/merge-separation.yaml' not in script:
    errors.append('template: merge-separation must read its token from Key Vault and run the check on its rules')
if 'merge-separation.json' not in job.get('artifacts', {}).get('paths', []):
    errors.append('template: merge-separation must keep its result')
spec = importlib.util.spec_from_file_location('splunk_render', os.path.join(INFRA, 'splunk', 'render.py'))
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)
if not re.search(render.GUARD_JOB_REGEX, '"build_name": "merge-separation",'):
    errors.append('splunk: the heavy forwarders must keep the merge-separation job events')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Approvals and overrides streamed to a hashed index the Platform Team cannot change, refused at the merge by account, "
      f"and checked person by person across {len(teams)} team subgroups before every release")
