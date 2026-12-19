"""Check the model integrity register. AI-1.5, AI-3.3, and AI-8.13, under AISP Section 6.

The rules:
  (1) Every approved model in the component catalog is either an external checkpoint with
      an approved distribution path or a hosted deployment, and never both.
  (2) Each external checkpoint is fetched over HTTPS from the host and path the register
      approves, its URL carries the publisher's digest prefix where that is the evidence,
      and its full digest, once recorded, is a SHA-256 the prefix begins.
  (3) Each hosted model pins the version its selection record approved, with automatic
      upgrades off, and the OPA plan rule allows exactly the register's versions.
  (4) The model intake verifies the origin before anything else runs and attests the
      provenance, the submit job runs the base gate, and the entry point re-checks the
      base at load.
  (5) Reference models are promoted only by the promote job, signed with every annotation
      the register lists, and their record holds every field the register lists.
  (6) Offline packages carry every required member, each destination requires only
      signatures the register defines, each pin names a registered destination and key,
      every Phase 2 destination holds a pin for each key it requires, and no pin falls due
      within 60 days of the clock.

Run from the repository root: python infra/pipeline/check_model_integrity.py
"""
import datetime, json, os, re, sys
from urllib.parse import urlparse

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, 'scripts'))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    return {
        'reg': yaml.safe_load(read('infra', 'pipeline', 'model-integrity.yaml')),
        'catalog': yaml.safe_load(read('tools', 'ai', 'catalog.yaml')),
        'selections': yaml.safe_load(read('tools', 'ai', 'selections.yaml')),
        'rego': read('infra', 'policy', 'opa', 'ai_models.rego'),
        'tpl': read('infra', 'pipeline', 'templates', 'training.gitlab-ci.yml'),
        'entry': read('infra', 'pipeline', 'scripts', 'training_entrypoint.py'),
        'ref_script': read('infra', 'pipeline', 'scripts', 'reference_model.py'),
        'clock': datetime.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of']),
    }


def job(tpl, name):
    return tpl.split(f'\n{name}:', 1)[1].split('\n\n#', 1)[0] if f'\n{name}:' in tpl else ''


def check(d):
    reg, errors = d['reg'], []
    models = {e['id']: e for e in d['catalog']['entries'] if e.get('category') == 'model' and e.get('status') == 'approved'}
    ext = {m['catalog_id']: m for m in reg.get('external_models') or []}
    hosted = {m['catalog_id']: m for m in reg.get('hosted_models') or []}

    # (1)
    for cid in models:
        if (cid in ext) == (cid in hosted):
            errors.append(f'(1) {cid} must be exactly one of an external checkpoint or a hosted deployment')
    for cid in set(ext) | set(hosted):
        if cid not in models:
            errors.append(f'(1) {cid} is not an approved model in the component catalog')

    # (2)
    for cid, m in ext.items():
        dist, ev = m.get('distribution') or {}, m.get('publisher_evidence') or {}
        u = urlparse(dist.get('url', ''))
        if u.scheme != 'https' or u.hostname != dist.get('host') or not u.path.startswith(dist.get('path_prefix') or '//'):
            errors.append(f'(2) {cid}: the URL is not an HTTPS URL on the approved host and path')
        if ev.get('kind') == 'sha256-prefix-in-filename':
            if not re.fullmatch(r'[0-9a-f]{8,64}', str(ev.get('value'))) or f"-{ev.get('value')}." not in os.path.basename(u.path):
                errors.append(f'(2) {cid}: the URL must carry the publisher\'s digest prefix of at least eight digits')
        elif ev.get('kind') not in ('sha256',):
            errors.append(f"(2) {cid}: publisher evidence of kind {ev.get('kind')} has no verifier")
        full = m.get('full_sha256')
        if full is not None and (not re.fullmatch(r'[0-9a-f]{64}', str(full)) or
                                 (ev.get('kind') == 'sha256-prefix-in-filename' and not str(full).startswith(str(ev.get('value'))))):
            errors.append(f'(2) {cid}: the recorded full digest is not a SHA-256 the publisher prefix begins')
        if not m.get('publisher') or not m.get('recorded_by'):
            errors.append(f'(2) {cid}: names no publisher or recorder')

    # (3)
    sel = {r['selected']: r for r in d['selections']['records']}
    pairs = set()
    for cid, m in hosted.items():
        if m.get('version_upgrade_option') != 'NoAutoUpgrade':
            errors.append(f'(3) {cid}: automatic version upgrades must be off')
        rec = sel.get(cid)
        cand = next((c for c in (rec or {}).get('candidates', []) if c['id'] == cid), None)
        if not cand or m.get('name') not in cand['name'] or f"version {m.get('version')}" not in cand['name']:
            errors.append(f"(3) {cid}: version {m.get('version')} of {m.get('name')} is not the one its selection record approved")
        if not m.get('deployments'):
            errors.append(f'(3) {cid}: names no deployment')
        pairs.add((m.get('format'), m.get('name'), str(m.get('version'))))
    rego = set(re.findall(r'\{"format": "([^"]+)", "name": "([^"]+)", "version": "([^"]+)"\}', d['rego']))
    if rego != pairs:
        errors.append(f'(3) the OPA plan rule allows {sorted(rego)}, but the register approves {sorted(pairs)}')
    if '"NoAutoUpgrade"' not in d['rego']:
        errors.append('(3) the OPA plan rule must require NoAutoUpgrade')

    # (4)
    pv, tpl = reg['provenance'], d['tpl']
    intake = job(tpl, '.model-intake')
    v = intake.find('model_provenance.py verify')
    if v < 0 or v > intake.find('model_intake.py classify'):
        errors.append('(4) the model intake must verify the origin before it classifies or scans anything')
    if 'model_provenance.py predicate' not in intake or '--type "$MODEL_PROVENANCE_TYPE"' not in intake:
        errors.append('(4) the model intake must attest the provenance predicate')
    if f"MODEL_PROVENANCE_TYPE: {pv['attestation_type']}" not in tpl:
        errors.append('(4) the template must use the registered provenance attestation type')
    submit = job(tpl, '.training-submit')
    if 'base_gate.py decide "$BASE" base-evidence "$JOB"' not in submit or '"$MODEL_PROVENANCE_TYPE"' not in submit:
        errors.append('(4) the submit job must run the base gate over the provenance, reference, and training evidence')
    if 'KESTREL_BASE_DIGESTS' not in d['entry'] or 'model_provenance.load_problems' not in d['entry']:
        errors.append('(4) the training entry point must re-check the base model at load')

    # (5)
    rm = reg['reference_models']
    promote = job(tpl, '.reference-promote')
    if not promote:
        errors.append('(5) the template has no reference promotion job')
    sign = next((l for l in promote.splitlines() if 'cosign sign --key' in l), '')
    for a in rm['annotations']:
        if f'-a {a}=' not in sign and f'-a "{a}=' not in sign:
            errors.append(f'(5) the promote job must sign with the {a} annotation')
    for need in ('reference_model.py record', 'model_intake.py admit', '--type "$REFERENCE_RECORD_TYPE"', f"{rm['registry_path'].split('/', 1)[1].replace('ml-models', '$MODEL_REGISTRY')}/"):
        if need not in promote:
            errors.append(f'(5) the promote job must contain {need}')
    fields = re.search(r"FIELDS = \[(.*?)\]", d['ref_script'], re.S).group(1)
    for f in rm['record_fields']:
        if f"'{f}'" not in fields:
            errors.append(f'(5) the reference record must hold {f}')

    # (6)
    op = reg['offline_packages']
    if set(op['required_members']) != {'weights', 'config', 'preprocessing', 'version', 'ai-bom', 'model-card', 'certification'}:
        errors.append('(6) an offline package carries weights, configuration, preprocessing, version, AI-BOM, model card, and certification')
    sigs = {s['file']: s['key'] for s in op['signatures']}
    dests = {x['id']: x for x in op['destinations']}
    pins = {}
    for p in op.get('pins') or []:
        if p['destination'] not in dests or p['key'] not in sigs.values():
            errors.append(f"(6) pin {p['key']} at {p['destination']} names an unregistered destination or key")
        pins.setdefault(p['destination'], set()).add(p['key'])
        due = p['rotate_by'] if isinstance(p['rotate_by'], datetime.date) else datetime.date.fromisoformat(str(p['rotate_by']))
        if due < d['clock'] + datetime.timedelta(days=60):
            errors.append(f"(6) pin {p['key']} at {p['destination']} falls due {due}, within 60 days, with no re-pin scheduled")
        if not p.get('approved_by') or not p.get('import_record'):
            errors.append(f"(6) pin {p['key']} at {p['destination']} names no approver or import record")
    for did, x in dests.items():
        for s in x['requires']:
            if s not in sigs:
                errors.append(f'(6) {did} requires {s}, which no signature defines')
            elif x.get('phase') == 2 and sigs[s] not in pins.get(did, set()):
                errors.append(f'(6) {did} has no pin for {sigs[s]}, so it could load nothing')
    pkg = job(tpl, '.offline-package')
    for need in ('offline_package.py build', 'cosign sign-blob', 'manifest.sig', '*.pub'):
        if need not in pkg:
            errors.append(f'(6) the package job must contain {need}')
    return errors


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        print('Model integrity register check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load_all()['reg']
    print(f"{len(r['external_models'])} external checkpoint(s) with an approved path, {len(r['hosted_models'])} pinned hosted models, "
          f"reference promotion signed and gated, and {len(r['offline_packages']['destinations'])} offline package destinations")
