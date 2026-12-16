"""Refuse a release whose merges were not approved by a separate, entitled person. AP-4.3.2.

The release pipeline runs this on the protected release runner before the release key
signs anything. It finds every merge request merged since the previous release tag,
resolves each approver, the author, and every commit author and committer to an Entra ID
account, and refuses the release on any rule infra/gitlab/merge-separation.yaml lists.
The result is kept as merge-separation.json.

GitLab is read with PIPELINE_GUARD_TOKEN, and Microsoft Graph with the runner's workload
identity, which holds User.Read.All and GroupMember.Read.All and nothing else in Graph.

Run in a job: python3 merge_separation.py infra/gitlab/merge-separation.yaml
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline_guard import GitLab, RELEASE_TAG  # noqa: E402

AUTHORITY = 'https://login.microsoftonline.us'


class Graph:
    """Reads Entra ID through Microsoft Graph, signed in with the job's workload identity."""

    def __init__(self, base):
        self.base, self._token, self._groups = base.rstrip('/'), None, {}

    def _call(self, path, data=None):
        if self._token is None:
            body = urllib.parse.urlencode({
                'client_id': os.environ['AZURE_CLIENT_ID'], 'grant_type': 'client_credentials', 'scope': f'{self.base}/.default',
                'client_assertion_type': 'urn:ietf:params:oauth:client-assertion-type:jwt-bearer',
                'client_assertion': open(os.environ['AZURE_FEDERATED_TOKEN_FILE'], encoding='utf-8').read().strip()}).encode()
            req = urllib.request.Request(f"{AUTHORITY}/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token", data=body)
            with urllib.request.urlopen(req, timeout=30) as r:
                self._token = json.load(r)['access_token']
        req = urllib.request.Request(f'{self.base}/v1.0{path}', data=json.dumps(data).encode() if data else None,
                                     headers={'Authorization': f'Bearer {self._token}', 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise

    SELECT = '$select=id,userPrincipalName,employeeId,accountEnabled'

    def user(self, upn):
        return self._call(f'/users/{urllib.parse.quote(upn)}?{self.SELECT}')

    def user_by_mail(self, email):
        e = email.replace("'", "''")
        found = self._call('/users?' + urllib.parse.urlencode({'$filter': f"mail eq '{e}' or userPrincipalName eq '{e}'",
                                                                '$select': 'id,userPrincipalName,employeeId,accountEnabled'}))
        values = (found or {}).get('value', [])
        return values[0] if len(values) == 1 else None

    def member_of_any(self, user_id, names):
        ids = []
        for n in names:
            if n not in self._groups:
                g = self._call('/groups?' + urllib.parse.urlencode({'$filter': f"displayName eq '{n}'", '$select': 'id'}))
                self._groups[n] = [x['id'] for x in (g or {}).get('value', [])]
            ids += self._groups[n]
        hit = self._call(f'/users/{user_id}/checkMemberGroups', {'groupIds': ids}) if ids else None
        return bool((hit or {}).get('value'))


def merges_in_release(api, pid, tag):
    """Every merge request merged into the release since the previous release tag."""
    tags = [t['name'] for t in api.get(f'/projects/{pid}/repository/tags', order_by='updated', sort='desc')
            if RELEASE_TAG.fullmatch(t['name'])]
    prev = next((t for t in tags[tags.index(tag) + 1:]), None) if tag in tags else None
    if prev:
        commits = api.get(f'/projects/{pid}/repository/compare', **{'from': prev, 'to': tag})['commits']
    else:
        commits = api.get(f'/projects/{pid}/repository/commits', ref_name=tag)
    seen = {}
    for c in commits:
        for m in api.get(f"/projects/{pid}/repository/commits/{c['id']}/merge_requests"):
            if m.get('state') == 'merged':
                seen[m['iid']] = m
    return [seen[k] for k in sorted(seen)]


def check_merge(api, graph, pid, mr, team, cfg):
    """Return every reason the merge breaks separation of duties."""
    problems = []
    domain = cfg['upn_domain']
    teams = cfg['approver_groups']['teams']
    allowed = cfg['approver_groups']['all'] + [teams[team]] if team in teams else []  # an unowned project has no approvers

    def account(user):
        if user.get('bot') or user['username'] in cfg['non_person_accounts']:
            return 'non-person', None
        e = graph.user(f"{user['username']}@{domain}")
        return ('unresolved', None) if not e else ('person', e)

    authors = {}
    kind, e = account(mr['author'])
    if kind == 'person':
        authors[mr['author']['username']] = e.get(cfg['person_attribute'])
    elif kind == 'unresolved':
        problems.append(f"the author {mr['author']['username']} resolves to no Entra account")
    for c in api.get(f"/projects/{pid}/merge_requests/{mr['iid']}/commits"):
        for role in ('author', 'committer'):
            email = c.get(f'{role}_email')
            if not email or email in authors:
                continue
            e = graph.user_by_mail(email)
            if e is None:
                problems.append(f"{c['short_id']}'s {role} {email} resolves to no one Entra account")
            else:
                authors[email] = e.get(cfg['person_attribute'])
    people = {p for p in authors.values() if p}
    approvals = api.get(f"/projects/{pid}/merge_requests/{mr['iid']}/approvals").get('approved_by', [])
    counted = 0
    for a in approvals:
        u = a['user']
        if u['username'] in cfg['non_person_accounts']:
            kind, e = 'non-person', None
        else:
            kind, e = account(api.get(f"/users/{u['id']}"))
        if kind == 'non-person':
            problems.append(f"{u['username']} approved, but is a non-person identity")
            continue
        if kind == 'unresolved':
            problems.append(f"the approver {u['username']} resolves to no Entra account")
            continue
        person = e.get(cfg['person_attribute'])
        if not person:
            problems.append(f"the approver {u['username']} has no {cfg['person_attribute']}, so cannot be tied to a person")
            continue
        if person in people:
            problems.append(f"{u['username']} approved a change the same person wrote or committed")
            continue
        if not e.get('accountEnabled') or not allowed or not graph.member_of_any(e['id'], allowed):
            problems.append(f"{u['username']} approved without an approval entitlement for the {team or 'unowned'} team")
            continue
        counted += 1
    if counted < cfg['min_approvals']:
        problems.append(f"{counted} valid approvals, fewer than the {cfg['min_approvals']} required")
    return problems


def validate(api, graph, env, cfg):
    pid, tag, path = env['CI_PROJECT_ID'], env['CI_COMMIT_TAG'], env['CI_PROJECT_PATH']
    parts = path.split('/')
    team = parts[1] if len(parts) > 2 else None
    results = []
    for mr in merges_in_release(api, pid, tag):
        results.append({'merge_request': mr['iid'], 'title': mr.get('title'), 'problems': check_merge(api, graph, pid, mr, team, cfg)})
    return results


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: merge_separation.py CONFIG')
    cfg = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    env = os.environ
    results = validate(GitLab(env['CI_API_V4_URL'], env['PIPELINE_GUARD_TOKEN']), Graph(cfg['graph']), env, cfg)
    json.dump({'release': env['CI_COMMIT_TAG'], 'merges': results}, open('merge-separation.json', 'w', encoding='utf-8'), indent=2)
    bad = [r for r in results if r['problems']]
    for r in bad:
        print(f"!{r['merge_request']}: " + '. '.join(r['problems']))
    if bad:
        sys.exit(f'Release refused: {len(bad)} of {len(results)} merges break separation of duties')
    print(f"{len(results)} merges in {env['CI_COMMIT_TAG']}, each approved by an entitled person other than its authors")
