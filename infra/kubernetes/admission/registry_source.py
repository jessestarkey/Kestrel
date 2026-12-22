"""Resolve every running container's registry source. AP-5.3.1 and AP-5.3.2.

The runtime audit job runs this daily on each production cluster's pod export
(infra/pipeline/scripts/runtime_export.py). For every container and init container it
reads the image ID the node reports, which names the registry host and the digest
actually pulled, and matches it against infra/kubernetes/admission/registries.yaml. An
image from Artifactory must also come through one of its image repositories. Each
result is recorded against the workload that owns the pod.

It exits 1 when any container is untrusted or reports no digest, so the job fails and
Splunk alerts the Security Team (infra/splunk/detections/registry-source.yaml). The
report also lists each namespace admission exempts and what runs there, which is how
the job shows enforcement and the runtime list together cover every namespace.

  python registry_source.py report pods.json --results registry-source.json --report registry-source.md
  python registry_source.py check     # the list agrees with the admission constraint
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


def approved(root=INFRA):
    return load(os.path.join(root, 'kubernetes', 'admission', 'registries.yaml'))['approved']


def image_repos(root=INFRA):
    spec = load(os.path.join(root, 'artifactory', 'repositories.yaml'))
    imgs = spec['images']
    # The model registry is an image repository too, since a modelcar container runs a
    # model's OCI artifact (AI-9.6.1, under model-sources.yaml).
    return {imgs['local']: None, spec['models']['local']: None, **{k: r['paths'] for k, r in imgs['remotes'].items()}}


def owner(pod):
    """The workload behind a pod: a ReplicaSet's Deployment, or the direct owner."""
    meta = pod['metadata']
    refs = meta.get('ownerReferences') or []
    if not refs:
        return 'Pod', meta['name']
    ref = refs[0]
    h = (meta.get('labels') or {}).get('pod-template-hash')
    if ref['kind'] == 'ReplicaSet' and h and ref['name'].endswith('-' + h):
        return 'Deployment', ref['name'][:-len(h) - 1]
    return ref['kind'], ref['name']


def normalize(image_id):
    """An image ID without the runtime's scheme, as host/path@sha256:digest."""
    return re.sub(r'^[a-z-]+://', '', image_id or '')


def judge(ns, container, ref, entries, repos):
    """The approved entry a running image matches, or None."""
    name, _, digest = ref.partition('@')
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
        return None, 'the node reports no digest for it'
    for e in entries:
        if not ref.startswith(e['prefix']):
            continue
        if e['namespaces'] != 'all' and ns not in e['namespaces']:
            continue
        if e.get('containers') and container not in e['containers']:
            continue
        if e['prefix'] == 'artifactory.kestrel.mil/':
            path = name.split('/', 1)[1] if '/' in name else ''
            repo, _, rest = path.partition('/')
            if repo not in repos:
                return None, f'{repo} is not an Artifactory image repository'
            if repos[repo] is not None and not any(rest.startswith(p) for p in repos[repo]):
                return None, f"{rest} is not a namespace the {repo} remote serves"
        return e['id'], ''
    return None, 'no approved registry matches it'


def report(pods, spoke, entries, repos):
    results = []
    for pod in pods:
        ns = pod['metadata']['namespace']
        kind, wl = owner(pod)
        st = pod.get('status') or {}
        for cs in (st.get('initContainerStatuses') or []) + (st.get('containerStatuses') or []):
            ref = normalize(cs.get('imageID'))
            entry, why = judge(ns, cs['name'], ref, entries, repos)
            results.append({'spoke': spoke, 'namespace': ns, 'workload': f'{kind}/{wl}', 'pod': pod['metadata']['name'],
                            'container': cs['name'], 'image': cs.get('image'), 'resolved': ref,
                            'registry': ref.split('/', 1)[0] if ref else None, 'approved_by': entry,
                            'trusted': entry is not None, 'reason': why})
    return results


def markdown(results, spoke, exempt, repos):
    bad = [r for r in results if not r['trusted']]
    lines = [f'# Registry source report for {spoke}', '',
             f"{len(results)} running containers, {len(bad)} untrusted.", '',
             '| Namespace | Workload | Container | Registry | Approved by |', '|---|---|---|---|---|']
    lines += [f"| {r['namespace']} | {r['workload']} | {r['container']} | {r['registry']} | {r['approved_by'] or 'UNTRUSTED: ' + r['reason']} |"
              for r in sorted(results, key=lambda r: (r['trusted'], r['namespace'], r['workload']))]
    lines += ['', '## Namespaces admission exempts', '']
    for ns in exempt:
        here = sorted({r['registry'] for r in results if r['namespace'] == ns})
        lines.append(f"- {ns}: {', '.join(here) or 'nothing running'}, judged here rather than at admission")
    lines += ['', '## Pull-through caches', '']
    lines += [f"- {k}: {', '.join(v)}" for k, v in repos.items() if v]
    return '\n'.join(lines) + '\n'


def check(root=INFRA):
    """The runtime list must agree with the admission constraint and Gatekeeper's exemptions."""
    adm = os.path.join(root, 'kubernetes', 'admission')
    con = load(os.path.join(adm, 'policies', 'constraints', 'allowed-registry.yaml'))
    params = con['spec']['parameters']
    exempt = load(os.path.join(adm, 'gatekeeper-values.yaml'))['controllerManager']['exemptNamespaces']
    entries, errors = approved(root), []
    by_prefix = {e['prefix']: e for e in entries}
    if by_prefix.get(params['registry'] + '/', {}).get('namespaces') != 'all':
        errors.append(f"registries.yaml: {params['registry']}/ must be approved in every namespace, as admission allows it")
    for s in params['sidecars']:
        e = by_prefix.get(s['image_prefix'].rstrip(':'))
        if not e or s['name'] not in (e.get('containers') or []):
            errors.append(f"registries.yaml: the {s['name']} sidecar admission allows has no matching runtime entry")
    named = {s['name'] for s in params['sidecars']}
    for e in entries:
        if e['prefix'] != params['registry'] + '/' and e['namespaces'] == 'all' and set(e.get('containers') or []) - named:
            errors.append(f"registries.yaml: {e['id']} allows containers admission does not")
        if e['prefix'] != params['registry'] + '/' and e['namespaces'] == 'all' and not e.get('containers'):
            errors.append(f"registries.yaml: {e['id']} approves an outside registry in every namespace")
        if not e.get('why'):
            errors.append(f"registries.yaml: {e['id']} must say why it is approved")
    listed = {n for e in entries if e['namespaces'] != 'all' for n in e['namespaces']}
    for ns in exempt:
        if ns not in listed and ns != 'gatekeeper-system':
            errors.append(f'registries.yaml: {ns} is exempt from admission, so the runtime list must say what may run there')
    return errors


def main(argv):
    if argv[:1] == ['check']:
        errors = check(argv[1] if len(argv) > 1 else INFRA)
        if errors:
            sys.exit('\n'.join(errors))
        print('the runtime registry list agrees with the admission constraint and its exemptions')
        return
    if len(argv) < 6 or argv[0] != 'report':
        sys.exit(__doc__)
    data = json.load(open(argv[1], encoding='utf-8'))
    out = dict(zip(argv[2::2], argv[3::2]))
    repos = image_repos()
    results = report(data['items'], data['spoke'], approved(), repos)
    exempt = load(os.path.join(HERE, 'gatekeeper-values.yaml'))['controllerManager']['exemptNamespaces']
    json.dump(results, open(out['--results'], 'w', encoding='utf-8'), indent=1)
    open(out['--report'], 'w', encoding='utf-8').write(markdown(results, data['spoke'], exempt, repos))
    bad = [r for r in results if not r['trusted']]
    for r in bad:
        print(f"UNTRUSTED {r['namespace']}/{r['workload']} {r['container']}: {r['resolved'] or r['image']} ({r['reason']})")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
