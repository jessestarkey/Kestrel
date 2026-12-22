"""Generate a model version's card from its pipeline evidence, and gate its publication.
AI-5.8.1 and AI-5.8.2, under AISP Section 3 and tools/ai/model-cards.yaml.

generate builds the card from four files the pipeline already holds: the run record, the
AI-BOM, the robustness results, and the robustness gate's decision. It adds the reviewed
prose from the register beside them, under its own heading, so a reader can tell what the
evidence says from what people wrote. Tested conditions come from the results, and a
condition below its target becomes a stated limit. Every shortfall and gate note becomes a
generated failure mode beside the reviewed ones. Nothing is typed by hand.

ready refuses to publish a card unless (1) the register records a version entry for its
model, run, and card digest, (2) every required role approved it, and (3) none returned
it. The privacy officer is required where the model's use cases touch personal data.

Usage:
  model_card.py generate MODEL RUN_RECORD AI_BOM RESULTS DECISION ARTIFACT OUT_DIR
  model_card.py ready CARD_JSON [register]
"""
import hashlib, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import robustness_gate as gate  # noqa: E402


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def generated(run, bom, results, decision, artifact, robustness):
    """The half of the card that comes only from pipeline evidence."""
    res = results.get('results') or {}
    conditions = {c['id']: c for c in robustness['suites']['ood']['conditions']}
    level = decision.get('level')
    target = robustness['thresholds'][level]['ood'][1] if level in robustness['thresholds'] else None
    tested, limits = [], []
    for c in (res.get('ood') or {}).get('conditions') or []:
        rate = c['detected'] / c['cases'] if c.get('cases') else 0
        ctx = conditions.get(c['id'], {}).get('context', c['id'])
        tested.append({'id': c['id'], 'context': ctx, 'cases': c['cases'], 'detection_rate': round(rate, 4),
                       'confident_wrong': c.get('confident_wrong', 0)})
        if target is not None and rate < target:
            limits.append(f"{c['id']} ({ctx}): detection rate {rate:.3f}, below the target {target}")
    return {
        'model': run['model']['name'], 'run': run['run_id'], 'artifact': artifact,
        'weights_sha256': run['model'].get('sha256'),
        'training': {'experiment': run.get('experiment'), 'code_revision': run.get('code_revision'), 'approach': run.get('approach'),
                     'task': run.get('task'), 'base_model': run.get('base_model'),
                     'snapshots': [{'id': s['id'], 'content_hash': s.get('content_hash'), 'zone': s.get('zone')} for s in run['snapshots']]},
        'metrics': run.get('metrics') or {},
        'components': sorted(c['name'] for c in bom.get('components', []) if c['type'] in ('data', 'machine-learning-model')),
        'libraries': sum(1 for c in bom.get('components', []) if c['type'] == 'library'),
        'robustness': {'level': level, 'decision': decision['decision'],
                       'evasion': (res.get('evasion') or {}).get('attacks') or [],
                       'privacy': res.get('privacy') or {}, 'shortfalls': decision.get('shortfalls') or []},
        'tested_conditions': tested,
        'limits': limits,
        'failure_modes': [f"{s['class']} {s['item']}: {s['why']}" for s in decision.get('shortfalls') or []]
                         + [n for n in decision.get('notes') or [] if 'confident wrong' not in n],
    }


def card(model, run, bom, results, decision, artifact, register, robustness):
    entry = register['cards'][model]
    return {'assets': entry['assets'], 'generated': generated(run, bom, results, decision, artifact, robustness),
            'reviewed': {k: entry[k] for k in ('intended_use', 'out_of_scope', 'considerations', 'failure_modes', 'envelope')}}


def markdown(c):
    g, r = c['generated'], c['reviewed']
    out = [f"# Model card: {g['model']}, run {g['run']}", '', f"Assets record {c['assets']}. Artifact {g['artifact']}.", '',
           '## Reviewed statements', '', f"**Intended use.** {r['intended_use']}.", '', '**Not fit for:**', '']
    out += [f'- {x}' for x in r['out_of_scope']] + ['', f"**Considerations.** {r['considerations']}.", '', '**Known failure modes:**', '']
    out += [f"- {f['text']} (tested by {', '.join(f['tested_by'])})" for f in r['failure_modes']]
    e = r['envelope']
    out += ['', f"**Retraining envelope.** Architecture: {e['architecture']}. Data sources: {', '.join(e['data_sources'])}. "
                f"Hyperparameters: {e['hyperparameters']}.", '', '## Generated from pipeline evidence', '',
            f"Robustness decision: {g['robustness']['decision']}, at assurance level {g['robustness']['level']}.", '',
            '| Condition | Cases | Detection rate | Confident wrong |', '|---|---|---|---|']
    out += [f"| {t['id']} ({t['context']}) | {t['cases']} | {t['detection_rate']} | {t['confident_wrong']} |" for t in g['tested_conditions']]
    out += ['', '| Attack | Cases | Success rate |', '|---|---|---|']
    out += [f"| {a['id']} | {a['cases']} | {a['success_rate']} |" for a in g['robustness']['evasion']]
    out += ['', '**Limits found in testing:**', ''] + ([f'- {x}' for x in g['limits']] or ['- None below target'])
    out += ['', '**Failure modes found in testing:**', ''] + ([f'- {x}' for x in g['failure_modes']] or ['- None'])
    out += ['', f"**Training.** Experiment {g['training']['experiment']}, commit {g['training']['code_revision']}, "
                f"snapshots {', '.join(s['id'] for s in g['training']['snapshots'])}. "
                f"The AI-BOM lists {g['libraries']} libraries.", '']
    return '\n'.join(out)


def digest(c):
    return hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()


def required_roles(model, register):
    ctx = gate.load()
    roles = ['owner', 'security']
    if gate.privacy_categories(ctx['privacy'], ctx['inv'], model):
        roles.append('privacy')
    return roles


def ready(c, register):
    """The problems that stop the card's publication, or none."""
    model, run, sha = c['generated']['model'], c['generated']['run'], digest(c)
    key = next((k for k, v in register['cards'].items() if v['assets'] == c['assets']), None)
    v = next((v for v in register.get('versions') or [] if v.get('model') == key and v.get('run') == run and v.get('card_sha256') == sha), None)
    if not v:
        return [f'{model} {run}: the register records no version with this card digest {sha}']
    errs = []
    reviews = {r['role']: r for r in v.get('reviews') or []}
    for role in required_roles(key, register):
        r = reviews.get(role)
        if not r or r.get('decision') != 'approved' or not r.get('reviewer') or not r.get('date'):
            errs.append(f'{model} {run}: the {role} reviewer has not approved it')
    if any(r.get('decision') == 'returned' for r in reviews.values()):
        errs.append(f'{model} {run}: a reviewer returned it, so it is regenerated or rewritten and reviewed again')
    return errs


if __name__ == '__main__':
    if len(sys.argv) >= 9 and sys.argv[1] == 'generate':
        model, files, artifact, out = sys.argv[2], sys.argv[3:7], sys.argv[7], sys.argv[8]
        run, bom, results, decision = (json.load(open(f, encoding='utf-8')) for f in files)
        c = card(model, run, bom, results, decision, artifact, y('tools', 'ai', 'model-cards.yaml'), y('tools', 'ai', 'robustness.yaml'))
        os.makedirs(out, exist_ok=True)
        json.dump(c, open(os.path.join(out, 'model-card.json'), 'w', encoding='utf-8'), indent=2, sort_keys=True)
        open(os.path.join(out, 'model-card.md'), 'w', encoding='utf-8').write(markdown(c))
        print(digest(c))
    elif len(sys.argv) >= 3 and sys.argv[1] == 'ready':
        reg = yaml.safe_load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, 'tools', 'ai', 'model-cards.yaml'), encoding='utf-8'))
        errs = ready(json.load(open(sys.argv[2], encoding='utf-8')), reg)
        if errs:
            sys.exit('\n'.join(errs))
        print('approved by every required reviewer')
    else:
        sys.exit(__doc__)
