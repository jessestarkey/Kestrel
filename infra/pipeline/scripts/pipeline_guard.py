"""Stop a pipeline whose definition changed outside an approved merge. AP-2.23.1 and AP-2.23.2.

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
  (4) A platform template the definition includes differs from the signed manifest of
      its release tag, or that manifest is missing, or its signature does not verify
      against the pipeline template signing key. The public key comes from the security
      policy project, in TEMPLATE_SIGNING_PUBLIC_KEY, never from the templates project.

It reads the project through the GitLab API with a read_api token. Run in a job:
  python3 pipeline_guard.py
"""
import json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import template_manifest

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

    def package(self, project, name, version, filename):
        """A generic package file's bytes."""
        p = urllib.parse.quote(str(project), safe='')
        with self._open(f'/projects/{p}/packages/generic/{name}/{version}/{filename}', {}) as r:
            return r.read()

    def raw(self, project, path, ref):
        f = urllib.parse.quote(path.lstrip('/'), safe='')
        p = urllib.parse.quote(str(project), safe='')
        with self._open(f'/projects/{p}/repository/files/{f}/raw', {'ref': ref}) as r:
            return r.read().decode('utf-8')


def includes(config):
    inc = (config or {}).get('include', [])
    for i in inc if isinstance(inc, list) else [inc]:
        if isinstance(i, str):
            i = {'remote': i} if '://' in i else {'local': i}
        yield i


def check_includes(api, project, sha, path, seen, pinned=None):
    """Rule (2), following local includes into the files they name. Records each
    platform template included at a release tag in pinned, for rule (4)."""
    errors = []
    pinned = {} if pinned is None else pinned
    seen.add(path)
    config = yaml.load(api.raw(project, path, sha), Loader=Loader)
    for i in includes(config):
        if 'local' in i:
            local = i['local'].lstrip('/')
            if not is_pipeline_path(local):
                errors.append(f'{path}: includes {local}, outside the code-owned pipeline paths')
            elif '*' not in local and local not in seen:
                errors += check_includes(api, project, sha, local, seen, pinned)
        elif 'project' in i:
            if i['project'] != TEMPLATES:
                errors.append(f"{path}: includes from {i['project']}, not {TEMPLATES}")
            elif not RELEASE_TAG.fullmatch(str(i.get('ref', ''))):
                errors.append(f"{path}: includes {TEMPLATES} at {i.get('ref', 'its default branch')!r}, not a release tag")
            else:
                files = i.get('file', [])
                pinned.setdefault(i['ref'], set()).update([files] if isinstance(files, str) else files)
        elif 'template' not in i:
            errors.append(f'{path}: includes by {next(iter(i), "an empty entry")}, which the guard does not allow')
    return errors


def cosign_verify(manifest, bundle, public_key):
    """True when the bundle's signature over the manifest verifies against the key."""
    with tempfile.TemporaryDirectory() as d:
        paths = [os.path.join(d, n) for n in ('m', 'b', 'k')]
        for path, data in zip(paths, (manifest, bundle, public_key.encode('utf-8'))):
            with open(path, 'wb') as f:
                f.write(data)
        r = subprocess.run(['cosign', 'verify-blob', '--key', paths[2], '--bundle', paths[1], '--insecure-ignore-tlog', paths[0]],
                           capture_output=True)
        return r.returncode == 0


def check_signed(api, pinned, public_key, verify):
    """Rule (4)."""
    errors = []
    if pinned and not (public_key or '').startswith('-----BEGIN PUBLIC KEY-----'):
        return ['no pipeline template signing key is set, so no platform template can be verified']
    for ref, files in sorted(pinned.items()):
        try:
            manifest = api.package(TEMPLATES, template_manifest.PACKAGE, ref, template_manifest.NAME)
            bundle = api.package(TEMPLATES, template_manifest.PACKAGE, ref, template_manifest.BUNDLE)
        except Exception:  # noqa: BLE001, a missing package is a refusal, whatever the error
            errors.append(f'{TEMPLATES} {ref} has no signed manifest')
            continue
        if not verify(manifest, bundle, public_key):
            errors.append(f'{TEMPLATES} {ref}: the manifest signature does not verify against the template signing key')
            continue
        try:
            digests = template_manifest.parse(manifest.decode('utf-8'))
        except ValueError as e:
            errors.append(f'{TEMPLATES} {ref}: {e}')
            continue
        for f in sorted(files):
            f = f.lstrip('/')
            if f not in digests:
                errors.append(f'{TEMPLATES} {ref}: {f} is not in the signed manifest')
            elif template_manifest.digest(api.raw(TEMPLATES, f, ref)) != digests[f]:
                errors.append(f'{TEMPLATES} {ref}: {f} differs from the signed manifest')
    return errors


def guard(api, env, verify=cosign_verify):
    pid, sha = env['CI_PROJECT_ID'], env['CI_COMMIT_SHA']
    # (1) The definition file.
    path = api.get(f'/projects/{pid}').get('ci_config_path') or '.gitlab-ci.yml'
    if path != '.gitlab-ci.yml':
        return [f'the project runs its pipeline from {path}, not .gitlab-ci.yml']
    # (2) What it includes.
    pinned = {}
    errors = check_includes(api, pid, sha, path, set(), pinned)
    # (4) The signed templates.
    errors += check_signed(api, pinned, env.get('TEMPLATE_SIGNING_PUBLIC_KEY'), verify)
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
    print('Pipeline definition accepted: default file, pinned and signed includes, and an approved merge where one applies')
