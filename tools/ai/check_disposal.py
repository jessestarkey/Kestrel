"""Check model decommissioning and disposal. AI-9.8.1 to AI-9.8.3, under AISP Section 8.

The rules:
  (1) The policy covers every asset class a fielded model accumulates: weights, training
      data, embeddings, inference logs, keys, credentials, and the AI-BOM. Each method is
      one the DMP defines, and the onboard copy is zeroized.
  (2) A decommission never shortens inference logs, which the DMP's period holds, and the
      AI-BOM is archived with the certification evidence rather than deleted.
  (3) The vendor terms cite a specific clause the contract library holds, require written
      confirmation within a stated period, and keep it with the record. The IL6 enclave's
      owner is told of every retired baseline.
  (4) Every model record carries a disposal asset list. A first-party model names every
      resting place the artifact register gives it, and only places it holds. A model
      whose weights KESTREL does not hold names none, and cites the vendor clause. Each
      embedding is a retrieval index, each named log is a serving-path record, and the
      list carries its annual review date.
  (5) Every completion record names a model whose registry entry is retired, carries
      every field, was verified by every review, and is signed by the model owner and the
      ISSO no later than the clock.
  (6) AISP Section 8 points to the register, and the model registry hygiene report reads
      the completion records.

Run from the repository root: python tools/ai/check_disposal.py
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ASSETS = {'weights', 'training data', 'embeddings', 'inference logs', 'keys', 'credentials', 'sbom'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def day(v):
    if v in (None, 'DATE-PENDING'):
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def load_all():
    return {'pol': y('tools', 'ai', 'disposal.yaml'), 'dmp': y('tools', 'dmp', 'dmp.yaml'),
            'records': y('infra', 'inventory', 'applications.yaml')['models'], 'art': y('infra', 'crypto', 'model-artifacts.yaml'),
            'corpora': y('infra', 'retrieval', 'corpora.yaml')['corpora'], 'inference': y('tools', 'privacy', 'inference.yaml'),
            'clauses': y('tools', 'contracts', 'clauses.yaml')['clauses'],
            'clock': day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']),
            'aisp': text('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), 'hygiene': text('infra', 'artifactory', 'model_hygiene.py')}


def check(d):
    errors, pol = [], d['pol']
    methods = {m['id'] for m in d['dmp']['methods']}
    rows = {r.get('asset'): r for r in pol.get('policy') or []}
    # (1)
    for a in sorted(ASSETS - set(rows)):
        errors.append(f'(1) the policy sets no disposal method for {a}')
    for a, r in rows.items():
        if r.get('cui') not in methods:
            errors.append(f"(1) {a}: {r.get('cui')} is not a DMP disposition method")
        if not r.get('where'):
            errors.append(f'(1) {a}: names where the asset rests')
    if (rows.get('weights') or {}).get('aircraft_method') != 'zeroize':
        errors.append('(1) weights: the onboard copy is zeroized in the aircraft crypto module')
    # (2)
    if 'never shortens' not in str((rows.get('inference logs') or {}).get('kept_while')):
        errors.append('(2) inference logs: a decommission never shortens their DMP period')
    if (rows.get('sbom') or {}).get('cui') != 'archive' or 'certification evidence' not in str((rows.get('sbom') or {}).get('kept_while')):
        errors.append('(2) sbom: archived with the certification evidence, not deleted')
    # (3)
    v = pol.get('vendor') or {}
    cl = d['clauses'].get(v.get('clause')) or {}
    if cl.get('set') != 'specific' or 'confirmation' not in str(cl.get('title')).lower():
        errors.append(f"(3) the vendor terms cite {v.get('clause')}, which is not a deletion confirmation clause in the library")
    if 'within' not in str(v.get('confirmation')) or 'keeps the confirmation' not in str(v.get('retention')):
        errors.append('(3) the provider confirms deletion within a stated period, and KESTREL keeps it with the record')
    if 'IL6 enclave' not in str(v.get('il6')):
        errors.append("(3) the IL6 enclave's owner is told of every retired baseline")
    # (4)
    locs = {l['id']: l for l in d['art']['locations']}
    indexes = {c['index'] for c in d['corpora']}
    stores = {lg['store'] for lg in d['inference']['logs']}
    for m, r in d['records'].items():
        ds = r.get('disposal')
        if not ds:
            errors.append(f'(4) {m}: its record carries no disposal asset list')
            continue
        weights = set(ds.get('weights') or [])
        for w in sorted(weights - set(locs)):
            errors.append(f'(4) {m}: names {w}, which the artifact register does not hold')
        if r.get('origin') == 'first-party':
            for lid, l in locs.items():
                held = l.get('models')
                if held is not None and m in held and lid not in weights:
                    errors.append(f'(4) {m}: the artifact register rests it in {lid}, which its list does not name')
            if 'registry-filestore' not in weights:
                errors.append(f'(4) {m}: a first-party model rests in the registry, which its list does not name')
            for lid in weights:
                held = locs.get(lid, {}).get('models')
                if held is not None and m not in held:
                    errors.append(f'(4) {m}: names {lid}, which holds other models only')
        else:
            if weights or m not in (d['art'].get('not_held') or {}):
                errors.append(f'(4) {m}: KESTREL holds no weights for a hosted model, and the artifact register says so')
            if ds.get('vendor_confirmation') != v.get('clause'):
                errors.append(f'(4) {m}: a hosted model cites the vendor deletion clause')
        for e in ds.get('embeddings') or []:
            if e not in indexes:
                errors.append(f'(4) {m}: {e} is not a retrieval index')
        for lg in ds.get('logs') or []:
            if ' ' not in lg and lg not in stores:
                errors.append(f'(4) {m}: {lg} is not a serving-path record')
        if not ds.get('credentials') or not ds.get('sbom'):
            errors.append(f'(4) {m}: names its credentials and its AI-BOM')
        if 'reviewed' not in ds or (ds['reviewed'] != 'DATE-PENDING' and day(ds['reviewed']) > d['clock']):
            errors.append(f'(4) {m}: the list carries its annual review date, no later than the clock')
    # (5)
    rec = pol.get('record') or {}
    for x in pol.get('records') or []:
        mid = x.get('id', '?')
        if (d['records'].get(x.get('model')) or {}).get('lifecycle') != rec.get('registry_status'):
            errors.append(f'(5) {mid}: its model is not retired in the inventory')
        missing = [f for f in rec.get('fields') or [] if f not in x]
        if missing:
            errors.append(f"(5) {mid}: lacks {', '.join(missing)}")
        if set(x.get('verification') or []) != set(rec.get('verification') or []):
            errors.append(f'(5) {mid}: was not verified by every review')
        if {s.get('role') for s in x.get('signed_by') or []} != set(rec.get('signers') or []):
            errors.append(f'(5) {mid}: is signed by the model owner and the ISSO')
        if day(x.get('completed')) and day(x['completed']) > d['clock']:
            errors.append(f'(5) {mid}: completed after the clock')
    # (6)
    sec8 = d['aisp'].split('## 8.', 1)[1].split('\n## ', 1)[0]
    for need in ('tools/ai/disposal.yaml', 'tools/ai/decommission.py'):
        if need not in sec8:
            errors.append(f'(6) AISP Section 8 does not point to {need}')
    if 'disposal.yaml' not in d['hygiene'] or 'def decommissioned' not in d['hygiene']:
        errors.append('(6) the model registry hygiene report does not read the completion records')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('Model disposal check failed:\n  ' + '\n  '.join(errs))
    print(f"Model disposal: {len(d['pol']['policy'])} asset classes with their methods, {len(d['records'])} models with a disposal list, "
          f"and {len(d['pol']['records'])} completion records")
