"""Check KESTREL's build runners. AP-2.21.1 and AP-2.21.2.

The rules, from the AP-2 design and the CMP:
  (1) Every runner uses the Kubernetes executor, so each job gets a fresh pod that is
      deleted when it ends, and its rendered config.toml parses.
  (2) Job pods are unprivileged, cannot escalate, run as non-root, and drop every
      capability.
  (3) Jobs may use only images and services from Artifactory.
  (4) Each runner has its own namespace and job service account, so no two teams' jobs
      ever share one.
  (5) Each namespace's network policy admits no inbound traffic, so concurrent jobs
      cannot reach each other, and allows egress only to the resolvers and KESTREL's
      ranges.
  (6) Exactly two runners are protected, each scoped to one project: the release runner
      and the landing zone runner. No other runner carries either one's tag.
  (7) Every runner has a job limit, and its namespace enforces the restricted pod
      security standard.

Run from the repository root: python infra/pipeline/check.py [path-to-runners]
"""
import os, sys, tomllib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
spec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'runners.yaml'), encoding='utf-8'))
d = spec['defaults']
errors = []

if any(not i.startswith(d['registry'] + '/') for i in d['allowed_images']) or not d['image'].startswith(d['registry'] + '/') \
        or not d['helper_image'].startswith(d['registry'] + '/'):
    errors.append('jobs may use only images from Artifactory')
if not d.get('run_as_user') or d['run_as_user'] == 0:
    errors.append('jobs must run as a non-root user')

ids = [r['id'] for r in spec['runners']]
if len(ids) != len(set(ids)):
    errors.append('two runners share an id, and so a namespace')
protected = {r['id']: r for r in spec['runners'] if r.get('protected')}
if set(protected) != {'release', 'landing-zone'} or not all(r['scope'].startswith('project') for r in protected.values()):
    errors.append('exactly two runners, release and landing-zone, are protected, each scoped to one project')
for r in spec['runners']:
    for t in ('release', 'landing-zone'):
        if t in r['tags'] and r['id'] != t:
            errors.append(f"{r['id']}: only the protected {t} runner may carry the {t} tag")
    if not isinstance(r.get('limit'), int) or r['limit'] < 1:
        errors.append(f"{r['id']}: needs a job limit")

    vpath, mpath = os.path.join(HERE, 'values', f"{r['id']}.yaml"), os.path.join(HERE, 'manifests', f"{r['id']}.yaml")
    if not (os.path.exists(vpath) and os.path.exists(mpath)):
        errors.append(f"{r['id']}: not rendered, run render.py")
        continue
    cfg = tomllib.loads(yaml.safe_load(open(vpath, encoding='utf-8'))['runners']['config'])['runners'][0]
    k = cfg['kubernetes']
    if cfg['executor'] != 'kubernetes':
        errors.append(f"{r['id']}: must use the Kubernetes executor")
    if k['privileged'] or k['allow_privilege_escalation'] or k.get('cap_drop') != ['ALL'] or not k['pod_security_context']['run_as_non_root']:
        errors.append(f"{r['id']}: job pods must be unprivileged, non-root, and drop every capability")
    if k['namespace'] != f"gitlab-runner-{r['id']}" or k['service_account'] != f"job-{r['id']}":
        errors.append(f"{r['id']}: must use its own namespace and job service account")

    docs = list(yaml.safe_load_all(open(mpath, encoding='utf-8')))
    ns = next((x for x in docs if x['kind'] == 'Namespace'), {})
    if ns.get('metadata', {}).get('labels', {}).get('pod-security.kubernetes.io/enforce') != 'restricted':
        errors.append(f"{r['id']}: its namespace must enforce the restricted pod security standard")
    pol = next((x for x in docs if x['kind'] == 'NetworkPolicy'), None)
    if not pol or pol['spec'].get('podSelector') != {} or pol['spec'].get('ingress') != [] or 'Ingress' not in pol['spec']['policyTypes']:
        errors.append(f"{r['id']}: job pods must accept no inbound traffic")
    elif {b['ipBlock']['cidr'] for e in pol['spec']['egress'] for b in e['to']} - set(d['resolvers']) - set(d['egress']):
        errors.append(f"{r['id']}: egress reaches beyond the resolvers and KESTREL's ranges")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(ids)} runners, each in its own namespace, with unprivileged, non-root, isolated job pods and two protected runners, for release and the landing zone')
