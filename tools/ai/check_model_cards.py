"""Check KESTREL's model card register. AI-5.8.1 and AI-5.8.2, under AISP Section 3.

The rules:
  (1) Every first-party model the robustness register tests has a card entry, and each
      entry names that model's Assets record.
  (2) The reviewed half is complete: an intended use, at least one use the model is unfit
      for, considerations, and at least one known failure mode. Each failure mode names
      the suite attacks or conditions that test it, so no limit is left vague.
  (3) The retraining envelope names an architecture, data sources that are approved
      dataset entries in the component catalog, and the hyperparameter baseline.
  (4) The reviewers are the model owner, a security reviewer, and the privacy officer,
      and publication attests the card to the artifact and carries it in the offline
      package, whose members include a model card.
  (5) Every version entry names its model, run, artifact by digest, and card digest. A
      published version was approved by every role its model requires, with the privacy
      officer required where its use cases touch personal data, and no review returned it.
  (6) AISP Section 3 points to the register and the generator.

Run from the repository root: python tools/ai/check_model_cards.py [model-cards.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SHA256 = re.compile(r'^[0-9a-f]{64}$')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load_all():
    sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
    import robustness_gate as gate
    g = gate.load()
    return {'reg': y('tools', 'ai', 'model-cards.yaml'), 'robustness': g['reg'], 'inv': g['inv'], 'privacy': g['privacy'],
            'records': y('infra', 'inventory', 'applications.yaml')['models'],
            'catalog': {e['id']: e for e in y('tools', 'ai', 'catalog.yaml')['entries']},
            'integrity': y('infra', 'pipeline', 'model-integrity.yaml'),
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read(),
            'gate': gate}


def check(d):
    reg, errors = d['reg'], []
    rob = d['robustness']
    tests = {a['id'] for a in rob['suites']['evasion']['attacks']} | {c['id'] for c in rob['suites']['ood']['conditions']}
    cards = reg.get('cards') or {}

    # (1) Coverage.
    for m in rob['modalities']:
        if m not in cards:
            errors.append(f'(1) {m}: no model card entry')
    for m, c in cards.items():
        rec = d['records'].get(m)
        if not rec or rec.get('origin') != 'first-party' or c.get('assets') != rec.get('assets'):
            errors.append(f"(1) {m}: names the first-party Assets record {rec.get('assets') if rec else 'that does not exist'}")
        # (2) The reviewed half.
        if not c.get('intended_use') or not c.get('out_of_scope') or not c.get('considerations'):
            errors.append(f'(2) {m}: states its intended use, the uses it is unfit for, and its considerations')
        if not c.get('failure_modes'):
            errors.append(f'(2) {m}: names at least one known failure mode')
        for f in c.get('failure_modes') or []:
            if not f.get('tested_by') or set(f['tested_by']) - tests:
                errors.append(f"(2) {m}: the failure mode '{f.get('text')}' names the suite attacks or conditions that test it")
        # (3) The envelope.
        e = c.get('envelope') or {}
        if not e.get('architecture') or 'hyperparameter-baseline' not in str(e.get('hyperparameters')):
            errors.append(f'(3) {m}: the envelope names its architecture and hyperparameter baseline')
        for s in e.get('data_sources') or ['none']:
            ent = d['catalog'].get(s)
            if not ent or ent['category'] != 'dataset' or ent['status'] != 'approved' or m not in (ent.get('used_by') or []):
                errors.append(f'(3) {m}: data source {s} is not an approved catalog dataset the model relies on')

    # (4) Reviewers and publication.
    r = reg.get('reviewers') or {}
    if set(r) != {'owner', 'security', 'privacy'} or 'ISSO' not in str(r.get('security')) or 'privacy officer' not in str(r.get('privacy')):
        errors.append('(4) the reviewers are the model owner, an ISSO, and the privacy officer')
    p = reg.get('publication') or {}
    if not str(p.get('attestation', '')).startswith('https://kestrel.mil/attestations/') or 'offline package' not in str(p.get('offline')):
        errors.append('(4) publication attests the card to the artifact and carries it in the offline package')
    if 'model-card' not in (d['integrity'].get('offline_packages') or {}).get('required_members', []):
        errors.append('(4) the offline package must carry a model-card member')

    # (5) Versions.
    for v in reg.get('versions') or []:
        vid = f"{v.get('model')} {v.get('run')}"
        if v.get('model') not in cards or not v.get('run') or '@sha256:' not in str(v.get('artifact')) or not SHA256.match(str(v.get('card_sha256'))):
            errors.append(f'(5) {vid}: names its model, run, artifact by digest, and card digest')
            continue
        roles = ['owner', 'security'] + (['privacy'] if d['gate'].privacy_categories(d['privacy'], d['inv'], v['model']) else [])
        reviews = {x.get('role'): x for x in v.get('reviews') or []}
        returned = any(x.get('decision') == 'returned' for x in reviews.values())
        approved = all((reviews.get(role) or {}).get('decision') == 'approved' and reviews[role].get('reviewer') for role in roles)
        if v.get('published') and (returned or not approved or not v.get('page')):
            errors.append(f"(5) {vid}: published without approval from {', '.join(roles)}, or with no page")

    # (6) Pointers.
    sec3 = d['aisp'].split('## 3.', 1)[1].split('\n## ', 1)[0]
    for need in ('tools/ai/model-cards.yaml', 'infra/pipeline/scripts/model_card.py'):
        if need not in sec3:
            errors.append(f'(6) AISP Section 3 does not point to {need}')
    return errors


if __name__ == '__main__':
    d = load_all()
    if len(sys.argv) > 1:
        d['reg'] = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errs = check(d)
    if errs:
        sys.exit('Model card check failed:\n  ' + '\n  '.join(errs))
    print(f"{len(d['reg']['cards'])} model card entries with reviewed statements tied to tested conditions, and {len(d['reg'].get('versions') or [])} versions")
