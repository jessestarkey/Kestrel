"""Scan every KESTREL repository's branch protection, and route drift to its owner. AP-4.1.1 and AP-4.1.2.

The daily governance job runs this against infra/gitlab/branch-protection.yaml. It lists
every project in the KESTREL group from GitLab itself, never from a maintained list, and
evaluates each against the standard's rules. Each missing, weakened, or exempting setting
becomes a finding in branch-protection-report.json. A project whose every finding an
unexpired exception covers is reported as under exception.

For each project with drift, the scan opens one issue in that project, labeled from the
standard, listing the settings to restore, and keeps it current while the drift lasts. It
closes the issue once the project conforms. The issue's age is therefore the deviation's.

It reads settings with GOVERNANCE_TOKEN, a read_api token at the Maintainer role, and
writes issues with DRIFT_TICKET_TOKEN, an api token at the Reporter role, so the scan
cannot change any setting itself. Both come from Platform Prod's Key Vault.

Run in a job: python3 branch_protection_scan.py infra/gitlab/branch-protection.yaml
"""
import datetime as dt, fnmatch, json, os, sys, urllib.parse, urllib.request
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline_guard import GitLab  # noqa: E402

NO_ACCESS = 0


def _named(levels):
    return [lv for lv in levels or [] if lv.get('user_id') or lv.get('group_id') or lv.get('deploy_key_id')]


def _rule_no_direct_push(p):
    out = []
    for b in p['protected_branches']:
        levels = b.get('push_access_levels') or []
        if not levels or any(lv.get('access_level') != NO_ACCESS for lv in levels) or _named(levels):
            out.append((b['name'], 'push allowed to no one', ', '.join(lv.get('access_level_description', '?') for lv in levels) or 'not set'))
    return out


def _rule_no_force_push(p):
    return [(b['name'], 'allow_force_push false', 'true') for b in p['protected_branches'] if b.get('allow_force_push') is not False]


def _rule_no_named_merger(p):
    return [(b['name'], 'merge by role only', ', '.join(lv.get('access_level_description', '?') for lv in _named(b.get('merge_access_levels'))))
            for b in p['protected_branches'] if [lv for lv in _named(b.get('merge_access_levels')) if not lv.get('group_id')]]


def _rule_code_owner_approval(p):
    default = p['project'].get('default_branch')
    rules = [b for b in p['protected_branches'] if fnmatch.fnmatch(default or '', b['name'])]
    if not rules:
        return [(default, 'the default branch protected', 'unprotected')]
    return [(b['name'], 'code_owner_approval_required true', 'false') for b in rules if b.get('code_owner_approval_required') is not True]


def _rule_second_reviewer(p):
    for r in p['approval_rules']:
        if (r.get('approvals_required') or 0) >= 1 and (r.get('applies_to_all_protected_branches') or r.get('report_type') == 'any_merge_request'):
            return []
    return [(None, 'one approval required on protected branches', 'no rule requires one')]


def _rule_no_self_approval(p):
    a, out = p['approvals'], []
    want = {'merge_requests_author_approval': False, 'merge_requests_disable_committers_approval': True,
            'reset_approvals_on_push': True, 'disable_overriding_approvers_per_merge_request': True}
    for k, v in want.items():
        if a.get(k) is not v:
            out.append((None, f'{k} {str(v).lower()}', str(a.get(k)).lower()))
    return out


def _rule_pipeline_must_succeed(p):
    pr, out = p['project'], []
    if pr.get('only_allow_merge_if_pipeline_succeeds') is not True:
        out.append((None, 'only_allow_merge_if_pipeline_succeeds true', str(pr.get('only_allow_merge_if_pipeline_succeeds')).lower()))
    if pr.get('allow_merge_on_skipped_pipeline') is not False:
        out.append((None, 'allow_merge_on_skipped_pipeline false', str(pr.get('allow_merge_on_skipped_pipeline')).lower()))
    return out


def _rule_signed_commits(p):
    rule = p['push_rule'] or {}
    return [] if rule.get('reject_unsigned_commits') is True else [(None, 'reject_unsigned_commits true', str(rule.get('reject_unsigned_commits')).lower())]


# Each rule in the standard, by its id. check_branch_protection.py confirms they match.
RULES = {'no-direct-push': _rule_no_direct_push, 'no-force-push': _rule_no_force_push, 'no-named-merger': _rule_no_named_merger,
         'code-owner-approval': _rule_code_owner_approval, 'second-reviewer': _rule_second_reviewer,
         'no-self-approval': _rule_no_self_approval, 'pipeline-must-succeed': _rule_pipeline_must_succeed,
         'signed-commits': _rule_signed_commits}


def owner(path, standard):
    parts = path.split('/')
    return standard['owners'].get(parts[1]) if len(parts) > 2 and parts[0] == standard['group'] else None


def evaluate(settings, standard):
    """Return every finding for one project's settings, as dicts."""
    findings = []
    for rule in standard['rules']:
        for branch, expected, actual in RULES[rule['id']](settings):
            findings.append({'rule': rule['id'], 'branch': branch, 'expected': expected, 'actual': actual})
    return findings


def classify(path, findings, standard, today):
    """Return the project's status, its findings, and the exception applied, if any."""
    if owner(path, standard) is None:
        findings = findings + [{'rule': 'owner', 'branch': None, 'expected': 'a project inside a team subgroup', 'actual': path}]
    ex = next((e for e in standard.get('exceptions', []) if e['project'] == path), None)
    if not findings:
        return 'conforms', [], None
    if ex is None:
        return 'deviates', findings, None
    if dt.date.fromisoformat(str(ex['expires'])) < today:
        return 'deviates', findings + [{'rule': 'exception-expired', 'branch': None, 'expected': f"renewed before {ex['expires']}", 'actual': 'expired'}], ex
    rest = [f for f in findings if f['rule'] not in ex['rules']]
    return ('exception', findings, ex) if not rest else ('deviates', rest, ex)


def settings(api, pid):
    return {
        'project': api.get(f'/projects/{pid}'),
        'protected_branches': api.get(f'/projects/{pid}/protected_branches'),
        'approvals': api.get(f'/projects/{pid}/approvals'),
        'approval_rules': api.get(f'/projects/{pid}/approval_rules'),
        'push_rule': api.get(f'/projects/{pid}/push_rule'),
    }


def body(path, findings, standard):
    lines = [f'The daily branch protection scan found that {path} has drifted from KESTREL\'s branch protection standard '
             f'(ASP Section 5). Restore each setting below within {standard["tickets"]["restore_within_days"]} days. '
             'The scan closes this issue the day the project conforms.', '']
    for f in findings:
        where = f" on {f['branch']}" if f.get('branch') else ''
        lines.append(f"- **{f['rule']}**{where}: expected {f['expected']}, found {f['actual']}")
    lines += ['', 'A repository that cannot conform needs an exception the ISSM approves, recorded in infra/gitlab/branch-protection.yaml.']
    return '\n'.join(lines)


def scan(api, tickets, standard, today):
    label, report = standard['tickets']['label'], []
    for pr in api.get(f"/groups/{standard['group']}/projects", include_subgroups='true', archived='false'):
        path = pr['path_with_namespace']
        status, findings, ex = classify(path, evaluate(settings(api, pr['id']), standard), standard, today)
        open_issues = tickets.get(f"/projects/{pr['id']}/issues", labels=label, state='opened')
        since = min((i['created_at'][:10] for i in open_issues), default=None)
        if status == 'deviates':
            text = body(path, findings, standard)
            if open_issues:
                tickets.send('PUT', f"/projects/{pr['id']}/issues/{open_issues[0]['iid']}", {'description': text})
            else:
                tickets.send('POST', f"/projects/{pr['id']}/issues", {'title': 'Branch protection has drifted from the standard',
                                                                      'description': text, 'labels': label})
                since = today.isoformat()
        else:
            for i in open_issues:
                tickets.send('PUT', f"/projects/{pr['id']}/issues/{i['iid']}", {'state_event': 'close'})
            since = None
        report.append({'project': path, 'team': owner(path, standard), 'status': status, 'findings': findings,
                       'exception': ex and {'rules': ex['rules'], 'expires': str(ex['expires'])}, 'deviating_since': since})
    return report


class Writer(GitLab):
    """The GitLab client, able to write, for the issue token only."""

    def send(self, method, path, data):
        req = urllib.request.Request(f'{self.url}{path}', method=method, data=urllib.parse.urlencode(data).encode(),
                                     headers={'PRIVATE-TOKEN': self.token})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: branch_protection_scan.py STANDARD')
    standard = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    env, today = os.environ, dt.date.today()
    report = scan(GitLab(env['CI_API_V4_URL'], env['GOVERNANCE_TOKEN']), Writer(env['CI_API_V4_URL'], env['DRIFT_TICKET_TOKEN']), standard, today)
    counts = {s: sum(1 for r in report if r['status'] == s) for s in ('conforms', 'deviates', 'exception')}
    json.dump({'scanned': today.isoformat(), 'standard': standard['version'], 'counts': counts, 'projects': report},
              open('branch-protection-report.json', 'w', encoding='utf-8'), indent=2)
    print(f"{len(report)} projects: {counts['conforms']} conform, {counts['deviates']} drifted, {counts['exception']} under exception")
