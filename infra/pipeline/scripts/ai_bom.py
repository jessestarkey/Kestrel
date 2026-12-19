"""Write and query KESTREL's AI-BOMs, as CycloneDX 1.6 JSON. AI-4.15.1 and AI-4.15.2.

  generate RUN LOCK ARTIFACT OUT
      At the end of a training run, write the AI-BOM from the run's own record. RUN is the
      run record the training entry point writes as the run ends, LOCK is the environment's
      pinned requirements file, and ARTIFACT is the trained weights file. The script hashes
      the artifact itself and refuses a record whose digest differs, so the manifest
      describes the file that exists rather than one somebody names later.
  affected DIR REF
      List every model whose AI-BOM in DIR names REF, a snapshot identifier, a base model
      digest, or a package as name or name@version. The registry's AI-BOMs are pulled into
      DIR by digest, so the answer covers every model version the registry holds.

The AI-BOM sits beside the serving image's SBOM rather than inside it. The model is the
metadata component, typed machine-learning-model. Each snapshot is a data component and
the base checkpoint a machine-learning-model component, each with its digest. A model
trained from scratch has no base component, so lineage still reaches it through its
snapshots (AI-2.4.2). Each pinned
package is a library component with its purl. CycloneDX has no field for hyperparameters
or payload vendor terms, so KESTREL records them as properties under the kestrel: prefix,
listed in infra/pipeline/training.yaml's ai_bom.added_properties.
"""
import hashlib, json, os, re, sys, uuid

REQUIRED_RUN = ['run_id', 'definition_sha384', 'environment_sha256', 'image', 'ended', 'model', 'snapshots', 'base_model', 'hyperparameters', 'approach', 'task']
LOCK_LINE = re.compile(r'^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s;\\]+)')
NS = uuid.UUID('6f1d2c55-6b0e-4c1e-9a7a-6b657374726c')  # KESTREL's namespace for BOM serial numbers


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def pins(lock_text):
    out = []
    for line in lock_text.splitlines():
        m = LOCK_LINE.match(line.strip())
        if m:
            out.append((m.group(1).lower().replace('_', '-'), m.group(2)))
        elif line.strip() and not line.strip().startswith(('#', '--')) and not line.startswith(' '):
            raise ValueError(f'the lock file pins nothing exactly on: {line.strip()}')
    return out


def generate(run, lock_text, artifact_path):
    missing = [k for k in REQUIRED_RUN if not run.get(k)]
    if missing:
        raise ValueError(f"the run record lacks {', '.join(missing)}")
    actual = sha256(artifact_path)
    if run['model'].get('sha256') != actual:
        raise ValueError(f"the run record names weights {run['model'].get('sha256')}, but the artifact is {actual}")
    for s in run['snapshots']:
        if not s.get('id') or not re.fullmatch(r'[0-9a-f]{64}', str(s.get('content_hash', ''))):
            raise ValueError(f'snapshot {s.get("id")} lacks its identifier or content hash')
        if not s.get('vendor_terms'):
            raise ValueError(f'snapshot {s["id"]} records no payload vendor terms')
    base = run['base_model']
    scratch = base.get('sha256') is None and str(base.get('name', '')).startswith('none')
    if not scratch and not re.fullmatch(r'[0-9a-f]{64}', str(base.get('sha256', ''))):
        raise ValueError('the base model lacks its digest')
    packages = pins(lock_text)
    if not packages:
        raise ValueError('the lock file pins no packages')

    model_ref = f"model:{run['model']['name']}@sha256:{actual}"
    data = [{'type': 'data', 'bom-ref': f"snapshot:{s['id']}", 'name': s['id'],
             'hashes': [{'alg': 'SHA-256', 'content': s['content_hash']}],
             'properties': [{'name': 'kestrel:zone', 'value': s.get('zone', '')}]
             + [{'name': 'kestrel:payload-vendor-terms', 'value': t} for t in s['vendor_terms']]}
            for s in run['snapshots']]
    base_c = None if scratch else {'type': 'machine-learning-model', 'bom-ref': f"base:{base['sha256']}", 'name': base['name'],
                                   'hashes': [{'alg': 'SHA-256', 'content': base['sha256']}]}
    if base_c and base.get('registry_path'):
        base_c['properties'] = [{'name': 'kestrel:registry-path', 'value': base['registry_path']}]
    libs = [{'type': 'library', 'bom-ref': f'pkg:pypi/{n}@{v}', 'name': n, 'version': v, 'purl': f'pkg:pypi/{n}@{v}'} for n, v in packages]
    image = {'type': 'container', 'bom-ref': f"image:{run['image']}", 'name': run['image'].split('@')[0], 'version': run['image'].split('@')[-1]}
    props = [{'name': f'kestrel:hyperparameter:{k}', 'value': json.dumps(v) if not isinstance(v, str) else v}
             for k, v in sorted(run['hyperparameters'].items())]
    props += [{'name': 'kestrel:run-id', 'value': run['run_id']},
              {'name': 'kestrel:definition-sha384', 'value': run['definition_sha384']},
              {'name': 'kestrel:environment-sha256', 'value': run['environment_sha256']}]
    model = {'type': 'machine-learning-model', 'bom-ref': model_ref, 'name': run['model']['name'],
             'version': run['model'].get('version', 'sha256:' + actual),
             'hashes': [{'alg': 'SHA-256', 'content': actual}],
             'modelCard': {'modelParameters': {'approach': {'type': run['approach']}, 'task': run['task'],
                                               'datasets': [{'ref': d['bom-ref']} for d in data]}},
             'properties': props + ([{'name': 'kestrel:base-model', 'value': 'none, trained from scratch'}] if scratch else [])}
    return {
        'bomFormat': 'CycloneDX', 'specVersion': '1.6',
        'serialNumber': f'urn:uuid:{uuid.uuid5(NS, actual)}', 'version': 1,
        'metadata': {'timestamp': run['ended'], 'component': model,
                     'tools': {'components': [{'type': 'application', 'name': 'kestrel ai_bom.py'}]}},
        'components': ([base_c] if base_c else []) + [image] + data + libs,
        'dependencies': [{'ref': model_ref, 'dependsOn': ([base_c['bom-ref']] if base_c else []) + [image['bom-ref']] + [d['bom-ref'] for d in data] + [x['bom-ref'] for x in libs]}],
    }


def names(bom):
    """Every reference one AI-BOM answers to."""
    refs = set()
    for c in bom.get('components', []):
        if c['type'] == 'data':
            refs |= {c['name']} | {h['content'] for h in c.get('hashes', [])}
        elif c['type'] == 'machine-learning-model':
            refs |= {c['name']} | {h['content'] for h in c.get('hashes', [])}
        elif c['type'] == 'library':
            refs |= {c['name'], f"{c['name']}@{c['version']}"}
    return refs


def affected(directory, ref):
    hits = []
    for f in sorted(os.listdir(directory)):
        if f.endswith('.cdx.json'):
            bom = json.load(open(os.path.join(directory, f), encoding='utf-8'))
            if ref.lower() in {r.lower() for r in names(bom)}:
                m = bom['metadata']['component']
                hits.append(f"{m['name']} {m['version']} sha256:{m['hashes'][0]['content']}")
    return hits


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['generate'] and len(a) == 5:
        try:
            bom = generate(json.load(open(a[1], encoding='utf-8')), open(a[2], encoding='utf-8').read(), a[3])
        except ValueError as e:
            sys.exit(f'No AI-BOM written: {e}')
        json.dump(bom, open(a[4], 'w', encoding='utf-8'), indent=2)
        print(f"Wrote the AI-BOM for {bom['metadata']['component']['bom-ref']}")
    elif a[:1] == ['affected'] and len(a) == 3:
        for h in affected(a[1], a[2]):
            print(h)
    else:
        sys.exit(__doc__)
