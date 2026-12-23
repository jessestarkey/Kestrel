"""Plan, verify, and record a model's decommission. AI-9.8.3, under AISP Section 8 and
tools/ai/disposal.yaml.

Three commands:
  plan MODEL OUT.json             the steps the model's disposal asset list calls for,
                                  each with the method the policy sets and the mechanism
                                  that carries it out
  verify MODEL SCAN.json OUT.json  compares the storage scan, the key review, and the
                                  identity review with the disposal asset list, and fails
                                  when any named asset survives
  record MODEL VERIFY.json OUT.yaml
                                  the completion record, unsigned, once verification is
                                  clean and, for a hosted model, the provider's
                                  confirmation is attached

The scan is what the Platform Team's sweep finds after the steps run: the artifact
register locations still holding the model's digests, the indexes still present, the
keys still enabled, and the identities and role assignments still active. A record is
complete only when the model owner and the ISSO have signed it and the registry entry is
retired, and the model registry hygiene report then reads it.

Run from the repository root:
  python tools/ai/decommission.py plan cloud-detection plan.json
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MECHANISMS = {
    'weights': 'The model-withdraw action, which removes kestrel.certified and deletes each digest from the registry and its trash, then each location the artifact register lists',
    'aircraft': 'Fleet Operations zeroizes the content key and deletes the package at each aircraft\'s next maintenance window, and the spares at once',
    'datasets': 'The Data Team deletes each snapshot no other certified model traces to, with its versions purged',
    'embeddings': 'The search index is deleted, and the corpus re-embedded first if another model still needs it',
    'credentials': 'The Tier 0 administrators remove the identity, the gateway API, and the role assignments through a reviewed change',
    'keys': 'Key Lifecycle Automation schedules each per-version content key for destruction',
    'logs': 'Nothing now. Each log class follows the DMP period, which the decommission does not shorten',
    'sbom': 'Nothing now. The AI-BOM, card, and certification record stay with the certification evidence',
}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def policy_method(pol, asset):
    row = next((r for r in pol['policy'] if r['asset'] == asset), None)
    return row['cui'] if row else None


def plan(model, records, pol):
    """The ordered steps for one model, from its disposal asset list."""
    rec = records[model]
    ds = rec.get('disposal')
    if not ds:
        raise ValueError(f'{model} has no disposal asset list, so its decommission cannot be planned')
    steps = []
    edge = [w for w in ds.get('weights') or [] if w == 'aircraft']
    for w in ds.get('weights') or []:
        if w != 'aircraft':
            steps.append({'asset': 'weights', 'target': w, 'method': policy_method(pol, 'weights'), 'by': MECHANISMS['weights']})
    for w in edge:
        steps.append({'asset': 'weights', 'target': w, 'method': 'zeroize', 'by': MECHANISMS['aircraft']})
    if isinstance(ds.get('datasets'), str):
        steps.append({'asset': 'training data', 'target': ds['datasets'], 'method': policy_method(pol, 'training data'), 'by': MECHANISMS['datasets']})
    for e in ds.get('embeddings') or []:
        steps.append({'asset': 'embeddings', 'target': e, 'method': policy_method(pol, 'embeddings'), 'by': MECHANISMS['embeddings']})
    for c in ds.get('credentials') or []:
        asset = 'keys' if 'key' in c.lower() else 'credentials'
        steps.append({'asset': asset, 'target': c, 'method': policy_method(pol, asset), 'by': MECHANISMS[asset]})
    for lg in ds.get('logs') or []:
        steps.append({'asset': 'inference logs', 'target': lg, 'method': 'kept', 'by': MECHANISMS['logs']})
    steps.append({'asset': 'sbom', 'target': ds.get('sbom'), 'method': 'kept', 'by': MECHANISMS['sbom']})
    if ds.get('vendor_confirmation'):
        steps.append({'asset': 'vendor', 'target': rec.get('endpoint') or model, 'method': 'confirmation',
                      'by': f"Notice to the provider and its written confirmation under {ds['vendor_confirmation']}"})
    if ds.get('il6_baseline'):
        steps.append({'asset': 'il6', 'target': 'The IL6 enclave baseline copies', 'method': 'notice',
                      'by': "Notice to the IL6 enclave's owner, and its acknowledgment"})
    return steps


def verify(model, records, scan):
    """Each asset the disposal list named that the scan still finds, or an empty list."""
    ds = records[model]['disposal']
    survivors = []
    for loc in scan.get('locations') or []:
        if loc in (ds.get('weights') or []):
            survivors.append(f'weights still rest in {loc}')
    for idx in scan.get('indexes') or []:
        if idx in (ds.get('embeddings') or []):
            survivors.append(f'the {idx} index still exists')
    for k in scan.get('keys') or []:
        survivors.append(f'key {k} is still enabled')
    for i in scan.get('identities') or []:
        survivors.append(f'{i} is still active')
    for need in ('storage scan', 'key review', 'identity review'):
        if need not in (scan.get('performed') or []):
            survivors.append(f'the {need} was not performed, so nothing is verified')
    return survivors


def record(model, records, pol, verification, decision, confirmation=None, acknowledgment=None):
    """The completion record, unsigned, or the reason it cannot be written yet."""
    ds = records[model]['disposal']
    if verification.get('survivors'):
        return None, 'assets survive, so the decommission is not complete'
    if ds.get('vendor_confirmation') and not confirmation:
        return None, "a hosted model's record needs the provider's written confirmation"
    if ds.get('il6_baseline') and not acknowledgment:
        return None, "a model with an IL6 baseline needs the enclave owner's acknowledgment"
    return {'id': None, 'model': model, 'decision': decision, 'opened': None,
            'assets': [s['target'] for s in plan(model, records, pol)],
            'verification': verification.get('performed'), 'vendor_confirmation': confirmation,
            'il6_acknowledgment': acknowledgment, 'signed_by': [], 'completed': None,
            'registry_status': pol['record']['registry_status']}, None


if __name__ == '__main__':
    a = sys.argv[1:]
    records, pol = y('infra', 'inventory', 'applications.yaml')['models'], y('tools', 'ai', 'disposal.yaml')
    if len(a) == 3 and a[0] == 'plan':
        json.dump(plan(a[1], records, pol), open(a[2], 'w', encoding='utf-8'), indent=2)
        print(f'{a[1]}: {len(plan(a[1], records, pol))} steps')
    elif len(a) == 4 and a[0] == 'verify':
        scan = json.load(open(a[2], encoding='utf-8'))
        surv = verify(a[1], records, scan)
        json.dump({'model': a[1], 'performed': scan.get('performed'), 'survivors': surv}, open(a[3], 'w', encoding='utf-8'), indent=2)
        print('\n'.join(surv) or f'{a[1]}: nothing the disposal list named survives')
        sys.exit(1 if surv else 0)
    elif len(a) == 4 and a[0] == 'record':
        v = json.load(open(a[2], encoding='utf-8'))
        rec, why = record(a[1], records, pol, v, os.environ.get('DECOMMISSION_DECISION', ''),
                          os.environ.get('VENDOR_CONFIRMATION'), os.environ.get('IL6_ACKNOWLEDGMENT'))
        if why:
            sys.exit(f'refused: {why}')
        yaml.safe_dump(rec, open(a[3], 'w', encoding='utf-8'), sort_keys=False)
    else:
        sys.exit(__doc__)
