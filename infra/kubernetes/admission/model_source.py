"""Resolve every loaded model to its source. AI-9.6.1 and AI-9.6.2.

The runtime audit's model-source job runs this each day, on three kinds of record:

  kserve  Each production cluster's pod export (runtime_export.py). For every predictor pod,
          the image ID the node reports for the modelcar container is the model that loaded.
  hosted  The provider's deployment list for each hosted model account, with each
          deployment's model name and version.
  edge    The offline package loader's record from the spares, and from each aircraft
          at its maintenance window, naming the digest of the model each unit loaded.

A result is trusted when (1) it resolves by digest to the model registry's local
repository, and (2) the digest is a version the model inventory registered, approved for
that kind of platform (infra/inventory/applications.yaml). A hosted deployment is trusted
when its model and version match the pin in infra/pipeline/model-integrity.yaml. Anything
else, including a predictor with no modelcar container and so no resolvable source, is
untrusted. Each result is recorded against the deployment it describes, and the command
exits 1 on any untrusted result, so the job fails and Splunk alerts the Security Team
(infra/splunk/detections/model-source.yaml). The detection names the deploying identity
from the Kubernetes audit log.

  python model_source.py kserve pods.json --results model-source.json
  python model_source.py hosted deployments.json --results model-source.json
  python model_source.py edge loads.json --results model-source.json
  python model_source.py check     # the register agrees with the admission constraint
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
LABEL = 'serving.kserve.io/inferenceservice'
MODELCAR = 'modelcar'
DIGEST = re.compile(r'^(?P<name>[^@\s]+)@(?P<digest>sha256:[0-9a-f]{64})$')
ENV_FOR = {'kserve': 'cloud', 'edge': 'edge'}


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


def sources(root=INFRA):
    return load(os.path.join(root, 'kubernetes', 'admission', 'model-sources.yaml'))


def registered(root=INFRA):
    """Each registered model version's digest, with its model and the environments it is approved for."""
    models = load(os.path.join(root, 'inventory', 'applications.yaml')).get('models') or {}
    out = {}
    for mid, m in models.items():
        for v in m.get('versions') or []:
            d = DIGEST.match(str(v.get('artifact', '')))
            if d:
                out[d['digest']] = {'model': mid, 'version': v.get('version'), 'environments': v.get('environments') or []}
    return out


def judge(ref, kind, regs, versions):
    """(trusted, model, reason) for one resolved reference."""
    ref = re.sub(r'^[a-z-]+://', '', ref or '')
    m = DIGEST.match(ref)
    if not m:
        return False, None, 'no digest, so the source cannot be resolved'
    if not any(ref.startswith(r['prefix']) for r in regs):
        return False, None, f"{ref.split('/', 1)[0]} is not an approved model registry"
    v = versions.get(m['digest'])
    if not v:
        return False, None, 'the digest is not a registered model version'
    if ENV_FOR[kind] not in v['environments']:
        return False, v['model'], f"{v['model']} {v['version']} is not approved for {ENV_FOR[kind]} serving"
    return True, v['model'], ''


def kserve(pods, regs, versions):
    results = []
    for pod in pods.get('items', []):
        meta = pod['metadata']
        isvc = (meta.get('labels') or {}).get(LABEL)
        if not isvc:
            continue
        st = pod.get('status') or {}
        car = next((c for c in st.get('containerStatuses') or [] if c['name'] == MODELCAR), None)
        if car is None:
            ok, model, why = False, None, 'no modelcar container, so the model came through a URI no digest pins'
            ref = None
        else:
            ref = car.get('imageID')
            ok, model, why = judge(ref, 'kserve', regs, versions)
        results.append({'platform': 'kserve', 'spoke': pods.get('spoke'), 'namespace': meta['namespace'],
                        'deployment': f'InferenceService/{isvc}', 'pod': meta['name'], 'resolved': ref,
                        'model': model, 'trusted': ok, 'reason': why})
    return results


def hosted(deployments, pins):
    want = {d: (h['name'], str(h['version'])) for h in pins for d in h['deployments']}
    results = []
    for dep in deployments:
        mdl = (dep.get('properties') or {}).get('model') or {}
        got = (mdl.get('name'), str(mdl.get('version')))
        ok = dep['name'] in want and want[dep['name']] == got
        why = '' if ok else ('no pin in model-integrity.yaml' if dep['name'] not in want else f'serves {got[0]} {got[1]}, pinned {want[dep["name"]][0]} {want[dep["name"]][1]}')
        results.append({'platform': 'hosted', 'deployment': dep['name'], 'resolved': f'{got[0]}:{got[1]}',
                        'model': got[0], 'trusted': ok, 'reason': why})
    return results


def edge(loads, regs, versions):
    results = []
    for ld in loads:
        ok, model, why = judge(ld.get('model'), 'edge', regs, versions)
        results.append({'platform': ld.get('platform', 'edge'), 'deployment': ld['unit'], 'resolved': ld.get('model'),
                        'model': model, 'trusted': ok, 'reason': why, 'read_at': ld.get('read_at')})
    return results


def check(root=INFRA):
    """The register's registries are Artifactory local repositories, and admission enforces the same prefix."""
    src, errors = sources(root), []
    repos = load(os.path.join(root, 'artifactory', 'repositories.yaml'))
    text = json.dumps(repos)
    con = load(os.path.join(root, 'kubernetes', 'admission', 'policies', 'constraints', 'model-source.yaml'))
    prefixes = {r['prefix'] for r in src['registries']}
    for r in src['registries']:
        if r.get('kind') != 'local' or not r['prefix'].startswith('artifactory.kestrel.mil/'):
            errors.append(f"model-sources.yaml: {r['id']} must be a local Artifactory repository")
        if f'"{r["repository"]}"' not in text:
            errors.append(f"model-sources.yaml: {r['repository']} is not in infra/artifactory/repositories.yaml")
        if not r.get('why'):
            errors.append(f"model-sources.yaml: {r['id']} must say why it is approved")
    if con['metadata']['name'] != src['constraint'] or set(con['spec']['parameters']['prefixes']) != prefixes:
        errors.append('model-sources.yaml: the admission constraint must allow exactly the registries listed here')
    for d in src['decisions']:
        if not all(d.get(k) for k in ('source', 'decision', 'why')):
            errors.append(f'model-sources.yaml: decision {d} needs its source, decision, and reason')
    return errors


def main(argv):
    if argv[:1] == ['check']:
        errors = check()
        if errors:
            sys.exit('\n'.join(errors))
        print('the model source register agrees with the registry and the admission constraint')
        return
    if len(argv) != 4 or argv[0] not in ('kserve', 'hosted', 'edge') or argv[2] != '--results':
        sys.exit(__doc__)
    data = json.load(open(argv[1], encoding='utf-8'))
    regs, versions = sources()['registries'], registered()
    if argv[0] == 'kserve':
        results = kserve(data, regs, versions)
    elif argv[0] == 'hosted':
        results = hosted(data, load(os.path.join(INFRA, 'pipeline', 'model-integrity.yaml'))['hosted_models'])
    else:
        results = edge(data, regs, versions)
    json.dump(results, open(argv[3], 'w', encoding='utf-8'), indent=1)
    bad = [r for r in results if not r['trusted']]
    for r in bad:
        print(f"UNTRUSTED MODEL {r['deployment']}: {r['resolved'] or 'no source'} ({r['reason']})")
    print(f'{len(results)} loaded models, {len(bad)} untrusted')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
