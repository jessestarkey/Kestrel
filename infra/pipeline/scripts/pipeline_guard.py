"""Stop a pipeline whose definition changed outside an approved merge. AP-2.23.2.

The security policy project injects this guard into every KESTREL pipeline, through
templates/pipeline-integrity.gitlab-ci.yml, and a failure skips every later stage. It
refuses a pipeline when any of these holds:
  (1) The project runs its pipeline from a file other than .gitlab-ci.yml, which could
      sit outside the code-owned paths or in another project.
  (2) The definition includes anything but GitLab's own templates, files under the
      code-owned pipeline paths, or the platform templates pinned to a release tag. A
      branch or a remote URL could change the pipeline without a merge here.
  (3) On a protected branch, the commit reached the branch without a merged merge
      request, or its merge request changed a pipeline path without every code owner
      rule approved.

It reads the project through the GitLab API with a read_api token. Run in a job:
  python3 pipeline_guard.py
"""
import json, os, re, sys, urllib.parse, urllib.request
import yaml

TEMPLATES = 'platform/pipeline-templates'
RELEASE_TAG = re.compile(r'v\d+\.\d+\.\d+')
# The pipeline paths CODEOWNERS holds for both teams. infra/gitlab/check.py confirms they match.
PIPELINE_PATHS = ('.gitlab-ci.yml', '.gitlab/', 'ci/')


class Loader(yaml.SafeLoader):
    """Reads GitLab CI YAML, whose !reference tag the safe loader does not know."""


Loader.add_constructor('!reference', lambda loader, node: loader.construct_sequence(node))


def is_pipeline_path(path):
    path = path.lstrip('/')
    return path == PIPELINE_PATHS[0] or path.startswith(PIPELINE_PATHS[1:])


class GitLab:
    def __init__(self, url, token):
        self.url, self.token = url.rstrip('/'), token

    def _open(self, path, params):
        q = urllib.parse.urlencode(params)
        req = urllib.request.Request(f'{self.url}{path}?{q}', headers={'PRIVATE-TOKEN': self.token})
        return urllib.request.urlopen(req, timeout=30)

    def get(self, path, **params):
        """One object, or every page of a list."""
        params.setdefault('per_page', 100)
        out, page = None, 1
        while True:
            with self._open(path, {**params, 'page': page}) as r:
                body, nxt = json.load(r), r.headers.get('X-Next-Page')
            if not isinstance(body, list):
                return body
            out = (out or []) + body
            if not nxt:
                return out
            page = int(nxt)

    def raw(self, project, path, ref):
        f = urllib.parse.quote(path.lstrip('/'), safe='')
        with self._open(f'/projects/{project}/repository/files/{f}/raw', {'ref': ref}) as r:
            return r.read().decode('utf-8')


def includes(config):
    inc = (config or {}).get('include', [])
    for i in inc if isinstance(inc, list) else [inc]:
        if isinstance(i, str):
            i = {'remote': i} if '://' in i else {'local': i}
        yield i


def check_includes(api, project, sha, path, seen):
    """Rule (2), following local includes into the files they name."""
    errors = []
    seen.add(path)
    config = yaml.load(api.raw(project, path, sha), Loader=Loader)
    for i in includes(config):
        if 'local' in i:
            local = i['local'].lstrip('/')
            if not is_pipeline_path(local):
                errors.append(f'{path}: includes {local}, outside the code-owned pipeline paths')
            elif '*' not in local and local not in seen:
                errors += check_includes(api, project, sha, local, seen)
        elif 'project' in i:
            if i['project'] != TEMPLATES:
                errors.append(f"{path}: includes from {i['project']}, not {TEMPLATES}")
            elif not RELEASE_TAG.fullmatch(str(i.get('ref', ''))):
                errors.append(f"{path}: includes {TEMPLATES} at {i.get('ref', 'its default branch')!r}, not a release tag")
        elif 'template' not in i:
            errors.append(f'{path}: includes by {next(iter(i), "an empty entry")}, which the guard does not allow')
    return errors


def guard(api, env):
    pid, sha = env['CI_PROJECT_ID'], env['CI_COMMIT_SHA']
    # (1) The definition file.
    path = api.get(f'/projects/{pid}').get('ci_config_path') or '.gitlab-ci.yml'
    if path != '.gitlab-ci.yml':
        return [f'the project runs its pipeline from {path}, not .gitlab-ci.yml']
    # (2) What it includes.
    errors = check_includes(api, pid, sha, path, set())
    # (3) How it reached a protected branch.
    branch = env.get('CI_COMMIT_BRANCH')
    if branch and env.get('CI_COMMIT_REF_PROTECTED') == 'true':
        mrs = [m for m in api.get(f'/projects/{pid}/repository/commits/{sha}/merge_requests', state='merged')
               if m.get('target_branch') == branch]
        if not mrs:
            errors.append(f'{sha[:8]} reached {branch} without a merged merge request')
        for m in mrs:
            diffs = api.get(f"/projects/{pid}/merge_requests/{m['iid']}/diffs")
            touched = sorted({p for d in diffs for p in (d['old_path'], d['new_path']) if is_pipeline_path(p)})
            if not touched:
                continue
            rules = [r for r in api.get(f"/projects/{pid}/merge_requests/{m['iid']}/approval_state")['rules']
                     if r.get('rule_type') == 'code_owner']
            if not rules:
                errors.append(f"!{m['iid']} changed {', '.join(touched)} with no code owner rule applied")
            for r in rules:
                if not r.get('approved'):
                    errors.append(f"!{m['iid']} changed {', '.join(touched)} without code owner rule {r.get('name')!r} approved")
    return errors


if __name__ == '__main__':
    env = os.environ
    errors = guard(GitLab(env['CI_API_V4_URL'], env['PIPELINE_GUARD_TOKEN']), env)
    if errors:
        print('Pipeline definition refused:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    print('Pipeline definition accepted: default file, pinned includes, and an approved merge where one applies')
