"""Decide whether a checkpoint may seed a training run. AI-3.3.2 and AI-1.5.2, under
infra/pipeline/model-integrity.yaml.

The training submit job verifies the base model with Cosign in four ways and writes what
each verification returned into EVIDENCE_DIR, writing nothing for one that failed:
  scan.json         the model-scan attestation's predicate, which every admitted model has
  provenance.json   the model-provenance attestation's predicate, for an external checkpoint
  reference.json    the reference-record attestation's predicate, for a promoted experiment
  reference.sig     the reference signature's annotations, as a JSON object
  aibom.json        the CycloneDX attestation's predicate, for a finished training run

  decide BASE EVIDENCE_DIR JOB OUT
      Admit BASE only when it is in the model registry by digest, its scan attestation
      verified, and exactly one origin is proven: external, reference, or trained. The
      signed job definition JOB must declare the same file digests in its
      KESTREL_BASE_DIGESTS environment variable, which the entry point re-checks against
      the mounted files before the job's code loads them. OUT receives the proven map.
      Refusal is the default, so a missing, invalid, or unrecognized signature refuses.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BASE = re.compile(r'^artifactory\.kestrel\.mil/ml-models/[a-z0-9._/-]+@sha256:[0-9a-f]{64}$')
HEX64 = re.compile(r'^[0-9a-f]{64}$')


def load(directory, name):
    p = os.path.join(directory, name)
    return json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None


def approved_external(catalog=None):
    cat = catalog or yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'catalog.yaml'), encoding='utf-8'))
    return {e['id'] for e in cat['entries'] if e.get('category') == 'model' and e.get('status') == 'approved'}


def decide(base, ev, declared=None, catalog=None):
    """Return (origin, digests, problems). problems empty means admit."""
    problems = []
    if not BASE.match(base or ''):
        problems.append(f'{base} is not a model registry artifact named by digest')
    if not ev.get('scan'):
        problems.append('no model-scan attestation verified, so the model never passed intake')
    origins = {}
    prov = ev.get('provenance')
    if prov:
        if prov.get('catalog_id') not in approved_external(catalog):
            problems.append(f"provenance names {prov.get('catalog_id')}, which is not an approved catalog model")
        elif prov.get('admitted'):
            origins['external'] = prov['admitted']
    ref, sig = ev.get('reference'), ev.get('reference_sig')
    if ref or sig:
        if not (ref and sig):
            problems.append('a reference model needs both its signed annotations and its record attestation')
        elif sig.get('kestrel.reference') != 'true' or sig.get('kestrel.run-id') != ref.get('run_id'):
            problems.append('the reference signature does not carry the record it claims')
        elif ref.get('files'):
            origins['reference'] = ref['files']
    bom = ev.get('aibom')
    if bom:
        comp = (bom.get('metadata') or {}).get('component') or {}
        h = next((x['content'] for x in comp.get('hashes') or [] if x.get('alg') == 'SHA-256'), '')
        if comp.get('type') == 'machine-learning-model' and HEX64.match(h):
            origins['trained'] = {'model.safetensors': h}
        else:
            problems.append('the AI-BOM does not name the model and its weights digest')
    if not origins and not problems:
        problems.append('no origin is proven: the model is not an admitted external checkpoint, a signed reference model, or a signed training run')
    if len(origins) > 1:
        problems.append(f'more than one origin is claimed ({", ".join(sorted(origins))}), so the evidence is inconsistent')
    for files in origins.values():
        for f, h in files.items():
            if not HEX64.match(str(h)):
                problems.append(f'{f} carries no SHA-256 digest')
    origin = next(iter(origins)) if len(origins) == 1 else None
    if origin and declared != origins[origin]:
        problems.append('the signed definition does not declare the proven file digests in KESTREL_BASE_DIGESTS, so the load cannot be re-checked')
    return origin, (origins.get(origin) if origin else None), problems


def main(argv):
    if argv[:1] != ['decide'] or len(argv) != 5:
        print(__doc__, file=sys.stderr)
        return 2
    d = argv[2]
    ev = {'scan': load(d, 'scan.json'), 'provenance': load(d, 'provenance.json'), 'reference': load(d, 'reference.json'),
          'reference_sig': load(d, 'reference.sig'), 'aibom': load(d, 'aibom.json')}
    env = (yaml.safe_load(open(argv[3], encoding='utf-8')) or {}).get('environment_variables') or {}
    declared = json.loads(env['KESTREL_BASE_DIGESTS']) if env.get('KESTREL_BASE_DIGESTS') else None
    origin, digests, problems = decide(argv[1], ev, declared)
    if problems:
        print('The base model is refused, so the run is not submitted:', *problems, sep='\n  ', file=sys.stderr)
        return 1
    json.dump(digests, open(argv[4], 'w', encoding='utf-8'), indent=1, sort_keys=True)
    print(f'Admitted as a {origin} model')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
