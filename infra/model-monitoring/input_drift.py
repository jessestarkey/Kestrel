"""Decide one model's input window against its certified reference. AI-9.2.1 and AI-9.2.2,
under AISP Section 7 and infra/model-monitoring/input-drift.yaml.

The monitoring job summarizes each window as histograms over the reference's fixed bins,
one per structured feature and one per embedding component, and calls decide(). It
applies four rules.
  (1) The reference is the one recorded with the version now serving, by digest. A
      reference that does not match is refused, so no finding can be cleared by
      recomputing the reference from recent data.
  (2) The window excludes canary and test traffic and holds at least the minimum
      samples, or no decision is made.
  (3) In a declared season, the window is compared with that season's reference.
  (4) A structured feature drifts when its Jensen-Shannon distance exceeds the feature
      threshold. Unstructured inputs drift when the share of components over that
      threshold reaches the component share. Any drift is a finding.

Usage:
  input_drift.py decide MODEL REFERENCE.json WINDOW.json OUT.json
Exit 0 with no finding, 1 with a finding, and 2 when no decision can be made.
"""
import json, math, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EPS = 1e-9


def register():
    return yaml.safe_load(open(os.path.join(HERE, 'input-drift.yaml'), encoding='utf-8'))


def js_distance(p, q):
    """The Jensen-Shannon distance in base 2, between 0 and 1, of two histograms on the same bins."""
    if len(p) != len(q) or not p:
        raise ValueError('histograms must share their bins')
    sp, sq = sum(p) or 1, sum(q) or 1
    p = [x / sp + EPS for x in p]
    q = [x / sq + EPS for x in q]
    m = [(a + b) / 2 for a, b in zip(p, q)]
    kl = lambda a, b: sum(x * math.log2(x / y) for x, y in zip(a, b))  # noqa: E731
    return math.sqrt(max(0.0, (kl(p, m) + kl(q, m)) / 2))


def settings(reg, model):
    return {**reg['defaults'], **{k: v for k, v in reg['models'][model].items() if k in reg['defaults']}}


def decide(model, ref, win, reg):
    """('finding' | 'none' | 'undecided', detail) for one window."""
    cfg, s = reg['models'][model], settings(reg, model)
    # (1)
    if ref.get('version_digest') != win.get('serving_digest'):
        return 'undecided', ['the reference is not the one recorded with the serving version']
    # (2)
    if set(reg['excluded_traffic']) - set(win.get('excluded') or []):
        return 'undecided', ['the window does not exclude canary and test traffic']
    if (win.get('samples') or 0) < s['min_samples']:
        return 'undecided', [f"{win.get('samples')} samples, below the minimum {s['min_samples']}"]
    # (3)
    base = ref['distributions']['training']
    for season in cfg.get('seasons') or []:
        if win.get('month') in season['months']:
            seasonal = (ref['distributions'].get('seasons') or {}).get(season['name'])
            if not seasonal:
                return 'undecided', [f"the {season['name']} reference was declared but never recorded"]
            base = seasonal
    # (4)
    drifted = []
    for f, hist in (win.get('features') or {}).items():
        d = js_distance(base['features'][f], hist)
        if d > s['feature_threshold']:
            drifted.append({'feature': f, 'distance': round(d, 4)})
    comps = win.get('components') or []
    if comps:
        over = [i for i, h in enumerate(comps) if js_distance(base['components'][i], h) > s['feature_threshold']]
        share = len(over) / len(comps)
        if share >= s['component_share']:
            drifted.append({'components': over, 'share': round(share, 3)})
    if cfg['kind'] in ('structured', 'both') and set(cfg.get('features') or []) - set(win.get('features') or {}):
        return 'undecided', ['the window is missing a structured feature the register names']
    return ('finding' if drifted else 'none'), drifted


if __name__ == '__main__':
    if len(sys.argv) != 6 or sys.argv[1] != 'decide':
        sys.exit(__doc__)
    ref, win = (json.load(open(f, encoding='utf-8')) for f in sys.argv[3:5])
    out, detail = decide(sys.argv[2], ref, win, register())
    json.dump({'model': sys.argv[2], 'decision': out, 'detail': detail, 'serving_digest': win.get('serving_digest')},
              open(sys.argv[5], 'w', encoding='utf-8'), indent=2)
    print(f'{sys.argv[2]}: {out}' + ''.join(f'\n  {x}' for x in detail))
    sys.exit({'none': 0, 'finding': 1}.get(out, 2))
