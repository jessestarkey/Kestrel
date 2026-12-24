"""Check the embedding inversion test register. AI-8.4.4, under AISP Section 2.

The rules:
  (1) Every index in the corpora register is a tested store, and every store is one.
  (2) Each store's embedding model is in the model register. When no pretrained inverter
      covers that model, a trained inverter does, and a membership attack always runs.
  (3) No store is handled below its sources' classification unless its latest result fell
      below every limit.
  (4) The exposure limits lie in range and every identifier pattern compiles.
  (5) Every result names a store, its embedding model and version, and the decision the
      limits give.
  (6) A recovered identifier goes to the IRP, and the privacy suite reads these results.
  (7) AISP Section 2 states the limits and points to the register.

Run from the repository root: python infra/retrieval/check_inversion.py
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LEVELS = ['UNCLASSIFIED', 'CUI', 'CONFIDENTIAL', 'SECRET', 'TOP SECRET']
load_yaml = lambda *a: yaml.safe_load(open(os.path.join(ROOT, *a), encoding='utf-8'))  # noqa: E731


def load():
    return {'reg': load_yaml('infra', 'retrieval', 'inversion.yaml'), 'corpora': load_yaml('infra', 'retrieval', 'corpora.yaml'),
            'inventory': load_yaml('infra', 'inventory', 'applications.yaml'),
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()}


def check(d):
    reg, errors = d['reg'], []
    stores = {s['index']: s for s in reg.get('stores') or []}
    indexes = {c['index'] for c in d['corpora'].get('corpora') or []}
    for i in sorted(indexes - set(stores)):
        errors.append(f'(1) {i} is a retrieval index with no inversion test')
    for i in sorted(set(stores) - indexes):
        errors.append(f'(1) {i} is not an index in the corpora register')

    models = d['inventory'].get('models') or {}
    attacks = reg.get('attacks') or []
    for i, s in stores.items():
        m = models.get(s.get('embedding_model'))
        if not m:
            errors.append(f"(2) {i}: {s.get('embedding_model')} is not in the model register")
            continue
        inv = [a for a in attacks if a.get('kind') == 'inversion' and (a.get('applies_to') == 'any' or m.get('model') in (a.get('applies_to') or []))]
        if not inv:
            errors.append(f"(2) {i}: no inversion attack covers {m.get('model')}")
    if not any(a.get('kind') == 'membership' for a in attacks):
        errors.append('(2) no membership attack runs')

    latest = {}
    for r in reg.get('results') or []:
        latest[r.get('index')] = r
    for i, s in stores.items():
        src, held = s.get('source_classification'), s.get('handled_at')
        if src not in LEVELS or held not in LEVELS:
            errors.append(f'(3) {i}: classifications are one of {", ".join(LEVELS)}')
        elif LEVELS.index(held) < LEVELS.index(src) and (latest.get(i) or {}).get('decision') != 'below every limit':
            errors.append(f'(3) {i}: handled at {held}, below its sources at {src}, with no result below every limit')

    ex = reg.get('exposure') or {}
    if not (0 < ex.get('token_f1', 0) <= 1 and 0 < ex.get('as_sensitive_at', 0) <= 0.5 and 0.5 < ex.get('membership_auc_at', 0) <= 1):
        errors.append('(4) the exposure limits are out of range')
    for pat in ex.get('identifiers') or []:
        try:
            re.compile(pat)
        except re.error as e:
            errors.append(f'(4) {pat} does not compile: {e}')
    if not ex.get('identifiers'):
        errors.append('(4) no identifier patterns are listed')

    for r in reg.get('results') or []:
        rid = f"{r.get('index')} {r.get('tested')}"
        if r.get('index') not in stores or not r.get('embedding_model') or not r.get('version'):
            errors.append(f'(5) {rid}: names a store, its embedding model, and its version')
            continue
        share, m = r.get('exposed_share'), r.get('membership_auc')
        sensitive = share is None or share >= ex.get('as_sensitive_at', 0) or m is None or m >= ex.get('membership_auc_at', 1)
        want = 'handle at source classification' if sensitive else 'below every limit'
        if r.get('decision') != want:
            errors.append(f'(5) {rid}: the limits give "{want}", not "{r.get("decision")}"')

    if 'IRP' not in str(reg.get('recovered', '')):
        errors.append('(6) a recovered identifier is handled under the IRP')
    rob = ' '.join(open(os.path.join(ROOT, 'tools', 'ai', 'robustness.yaml'), encoding='utf-8').read().replace('#', ' ').split())
    if 'Embedding Inversion Resistance Testing' not in rob:
        errors.append('(6) the privacy suite does not read these results')

    sec2 = d['aisp'].split('## 2.', 1)[1].split('\n## ', 1)[0] if '## 2.' in d['aisp'] else ''
    for need in ('infra/retrieval/inversion.yaml', f"{ex.get('as_sensitive_at', 0) * 100:g}%", 'membership'):
        if need not in sec2:
            errors.append(f'(7) AISP Section 2 does not state "{need}"')
    return errors


if __name__ == '__main__':
    errs = check(load())
    if errs:
        print('Embedding inversion check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load()['reg']
    print(f"Embedding inversion: {len(r['stores'])} store(s), {len(r['attacks'])} attacks, {len(r.get('results') or [])} result(s) recorded")
