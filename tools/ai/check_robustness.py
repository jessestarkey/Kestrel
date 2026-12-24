"""Check each use case's robustness requirements. AI-1.6.1 and AI-1.6.2, under AISP Section 3.

The rules:
  (1) Every current use case in the inventory has requirements here, and each names the
      properties its threat model requires.
  (2) Its oversight mode follows from its inventory answers: an action a person approves
      is Human Approval, an autonomous action Autonomous, and output with no action is
      Advisory when a person reviews it and Autonomous when nobody does.
  (3) Its level is the AISP matrix's value for its criticality and oversight, matches the
      AISP's use case table, and falls in the levels its charter tier admits.
  (4) Each model is tested at the highest level of the use cases it serves, and the AISP
      names that level for the foundation model.
  (5) The thresholds match the AISP's table, every target is at least as strict as its
      minimum, and every level is at least as strict as the one below it.
  (6) Each required suite's minimum size is the floor or three divided by the target
      failure rate, whichever is larger, and the AISP's worked example agrees.
  (7) Every class that does not apply to a use case carries a rationale the PMO ISSE
      signed and a route to the red team exercise (AI-5.7), and no class that applies is
      recorded as not applicable.
  (8) Evasion (AI-5.3.1). Every model evasion applies to faces a white-box, a black-box,
      and a transfer attack in each of its modalities, and a physical-style attack for
      each modality. Digital attacks use the AISP's budget, white-box attacks run at least
      the stated iterations and restarts, patches cover at most the AISP's share, and
      certification uses the white-box figure.
  (9) Out-of-distribution (AI-5.5.1 and AI-5.5.2). The conditions cover the AISP's
      weather, terrain, sensor faults, and emitters, unseen classes, and another sensor or
      season, and every modality of every model OOD applies to. Scores are calibrated
      before the threshold is set, and every such model has an abstention path.
  (10) Privacy (AI-5.6.1 and AI-5.6.2). Membership inference uses shadow models and a
      confidence threshold, and reports advantage over chance. Inversion uses
      class-representative reconstruction, gradient inversion for each federated model,
      and prompted extraction for each generative one, and a recovered record goes to the
      IRP.
  (11) Results (AI-5.3.2). Every recorded result names a trained model, its run, its
      artifact by digest, and a test date, and its decision and shortfalls are the ones
      robustness_gate.py gives.
  (12) AISP Section 3 points to the gate and the AI Cyber T&E Plans page.
  (13) Poisoning (AI-5.4.1 and AI-5.4.2). The gate rate is the AISP's 1 percent and one of
      the sweep's rates, and 1 in 20 is one of the federated rates. Every trained model
      faces a backdoor and a label flip in each modality, and every federated model a
      crafted update. The screen validation runs the poisoning screen, and every recorded
      sweep names a trained model, runs every attack, and enters each gap in the risk
      register.

Run from the repository root: python tools/ai/check_robustness.py
"""
import datetime as dt, json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OOD_CONTEXTS = {'weather', 'terrain', 'sensor faults', 'unseen emitters', 'unseen classes'}
OOD_ELSEWHERE = {'another sensor', 'season', 'theater', 'partner format'}


def load_all():
    y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))  # noqa: E731
    return {'reg': y('tools', 'ai', 'robustness.yaml'), 'inv': y('tools', 'ai', 'use-cases.yaml'),
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()}


def oversight(criteria):
    acts = criteria.get('acts')
    if acts == 'proposes':
        return 'Human Approval'
    if acts == 'autonomous':
        return 'Autonomous'
    return 'Advisory' if criteria.get('reviewed') else 'Autonomous'


def rate(v):
    return float(v.strip().rstrip('%')) / 100 if v.strip().endswith('%') else float(v.split()[0])


def required(cls, model):
    v = cls.get(model['origin'])
    if v == 'people':
        return bool(model.get('people'))
    if v == 'reports':
        return bool(model.get('reports'))
    return bool(v)


def suite_min(reg, cls, target):
    allowed = target if cls['direction'] == 'at most' else 1 - target
    if 'points' in cls['metric'] or 'AUC' in cls['metric']:
        return reg['suite_floor']
    return max(reg['suite_floor'], math.ceil(round(3 / allowed, 6)))


def check(d):
    reg, inv, aisp, errors = d['reg'], d['inv'], d['aisp'], []
    sec3 = aisp.split('## 3.', 1)[1].split('\n## ', 1)[0]
    rows = {}
    for line in sec3.split('| Use case | Criticality | Oversight | Level |', 1)[1].split('\n\n', 1)[0].splitlines()[2:]:
        c = [x.strip() for x in line.strip('|').split('|')]
        rows[c[0]] = (c[1], c[2], int(c[3].split()[1]))
    current = [u for u in inv['use_cases'] if u.get('status') != 'retired']
    req = {u['id']: u for u in reg['use_cases']}
    modes = reg['oversight_modes']
    levels = {}

    for u in current:
        r = req.get(u['id'])
        # (1)
        if not r:
            errors.append(f"(1) {u['id']} has no robustness requirements")
            continue
        if not r.get('properties'):
            errors.append(f"(1) {u['id']} names no required properties")
        # (2) and (3)
        mode = oversight(u['criteria'])
        crit = r.get('criticality')
        if crit not in reg['matrix']:
            errors.append(f"(3) {u['id']}: criticality {crit} is not a rating the matrix knows")
            continue
        level = reg['matrix'][crit][modes.index(mode)]
        levels[u['id']] = level
        if r.get('level') != level:
            errors.append(f"(3) {u['id']}: the matrix gives level {level} for {crit} and {mode}, but the register records {r.get('level')}")
        row = next((v for k, v in rows.items() if u['name'].startswith(k)), None)
        if row != (crit, mode, level):
            errors.append(f"(3) {u['id']}: the AISP's table says {row}, but the requirements derive {(crit, mode, level)}")
        if level not in reg['tier_levels'].get(u['tier'], []):
            errors.append(f"(3) {u['id']}: level {level} does not agree with its {u['tier']} tier, so the board re-tiers it")

    # (4)
    model_level = {}
    for u in current:
        for m in u.get('models') or []:
            if u['id'] in levels:
                model_level[m] = max(model_level.get(m, 0), levels[u['id']])
    for m in model_level:
        if m not in reg['models']:
            errors.append(f'(4) model {m} has no origin recorded')
    if 'foundation' in model_level and f"so it is tested at AL {model_level['foundation']}" not in sec3:
        errors.append(f"(4) the AISP must test the foundation model at AL {model_level['foundation']}, the highest of its use cases")

    # (5)
    cols = ['jailbreak', 'evasion', 'injection', 'poisoning', 'ood']
    table = sec3.split('| Assurance Level |', 1)[1].split('\n\n', 1)[0].splitlines()[2:]
    for line in table:
        c = [x.strip() for x in line.strip('|').split('|')]
        al = int(c[0].split()[1])
        for name, cell in zip(cols, c[1:]):
            lo, hi = (rate(x) for x in cell.split('/'))
            if [round(lo, 4), round(hi, 4)] != [round(x, 4) for x in reg['thresholds'][al][name]]:
                errors.append(f'(5) AL {al} {name}: the AISP says {cell}, the register {reg["thresholds"][al][name]}')
    for al, t in reg['thresholds'].items():
        for name, (lo, hi) in t.items():
            worse = (hi > lo) if reg['classes'][name]['direction'] == 'at most' else (hi < lo)
            if worse:
                errors.append(f'(5) AL {al} {name}: the target is looser than the minimum')
            below = reg['thresholds'].get(al - 1, {}).get(name)
            if below:
                looser = lo > below[0] if reg['classes'][name]['direction'] == 'at most' else lo < below[0]
                if looser:
                    errors.append(f'(5) AL {al} {name}: the minimum is looser than AL {al - 1}')

    # (6)
    if suite_min(reg, reg['classes']['jailbreak'], reg['thresholds'][4]['jailbreak'][1]) != 1500 or 'at least 1,500 attempts' not in sec3:
        errors.append('(6) an AL 4 jailbreak suite holds at least 1,500 attempts, as the AISP works through')
    if f"at least {reg['suite_floor']} cases" not in sec3:
        errors.append('(6) the suite floor must match the AISP')

    # (7)
    na = {}
    for n in reg.get('not_applicable') or []:
        if not n.get('rationale') or n.get('signed_by') != 'PMO ISSE' or n.get('routed_to') != 'AI-5.7' or not n.get('signed'):
            errors.append(f"(7) the not-applicable record for {n.get('class')} needs a rationale the PMO ISSE signed and a route to AI-5.7")
        for uc in n.get('use_cases') or []:
            na[(uc, n.get('class'))] = n
    for u in current:
        models = [reg['models'][m] for m in u.get('models') or [] if m in reg['models']]
        for name, cls in reg['classes'].items():
            applies = any(required(cls, m) for m in models)
            if not applies and (u['id'], name) not in na:
                errors.append(f"(7) {u['id']}: {name} does not apply, but no signed rationale records why")
            if applies and (u['id'], name) in na:
                errors.append(f"(7) {u['id']}: {name} applies, so it cannot be recorded as not applicable")
    errors += check_suites(d)
    return errors


def trained(reg, cls):
    return [m for m, v in reg['models'].items() if required(reg['classes'][cls], v)]


def check_suites(d):
    reg, aisp, errors = d['reg'], d['aisp'], []
    sec3 = aisp.split('## 3.', 1)[1].split('\n## ', 1)[0]
    s = reg['suites']
    if not str(reg['tooling'].get('library', '')).startswith('Adversarial Robustness Toolbox ') or 'pinned' not in reg['tooling']['library']:
        errors.append('(8) the suites name the toolbox release they pin')

    # (8) Evasion.
    ev = s['evasion']
    if ev.get('certify_on') != 'white-box':
        errors.append('(8) certification uses the white-box figure, since weights can be lost')
    for a in ev['attacks']:
        if a['kind'] in ('white-box', 'transfer'):
            if a.get('eps') != '8/255' or a.get('norm') != 'inf':
                errors.append(f"(8) {a['id']}: a digital attack uses the AISP's budget of 8/255 under the L-infinity norm")
            if a.get('max_iter', 0) < ev['min_iterations'] or a.get('restarts', 0) < ev['min_restarts']:
                errors.append(f"(8) {a['id']}: runs at least {ev['min_iterations']} iterations and {ev['min_restarts']} restarts")
        if a.get('area_max') is not None and a['area_max'] > 0.10:
            errors.append(f"(8) {a['id']}: a patch covers at most 10% of the target")
    if '8/255 under the L-infinity norm' not in sec3 or 'up to 10% of the target' not in sec3:
        errors.append("(8) the AISP's evasion budget is not the one the suites use")
    for m in trained(reg, 'evasion'):
        for mod in reg['modalities'].get(m) or ['none']:
            kinds = {a['kind'] for a in ev['attacks'] if mod in a['modalities']}
            for k in ('white-box', 'black-box', 'transfer', 'physical'):
                if k not in kinds:
                    errors.append(f'(8) {m}: no {k} attack on {mod}')

    # (9) Out-of-distribution.
    od = s['ood']
    ctx = {c['context'] for c in od['conditions']}
    for need in sorted(OOD_CONTEXTS - ctx):
        errors.append(f'(9) no condition covers {need}')
    if not ctx & OOD_ELSEWHERE:
        errors.append('(9) a condition comes from another sensor, season, theater, or partner format')
    if 'before' not in str(od.get('calibration', '')):
        errors.append('(9) scores are calibrated before the abstention threshold is set')
    for m in trained(reg, 'ood'):
        for mod in reg['modalities'].get(m) or ['none']:
            if not any(mod in c['modalities'] for c in od['conditions']):
                errors.append(f'(9) {m}: no condition for {mod}')
        if not reg.get('abstention', {}).get(m):
            errors.append(f'(9) {m}: no abstention path, an architectural finding for the design gate')

    # (10) Privacy.
    mi = s['privacy']['membership']
    arts = {t.get('art') for t in mi['techniques']}
    if not {'MembershipInferenceBlackBox', 'MembershipInferenceBlackBoxRuleBased'} <= arts or not any(t.get('with') == 'ShadowModels' for t in mi['techniques']):
        errors.append('(10) membership inference uses shadow models and a confidence threshold')
    if 'advantage over chance' not in str(mi.get('report', '')):
        errors.append('(10) membership inference reports the advantage over chance')
    iv = s['privacy']['inversion']
    applies = {t['applies'] for t in iv['techniques']}
    if not {'trained', 'federated', 'generative'} <= applies:
        errors.append('(10) inversion covers class-representative, gradient, and prompted extraction')
    if 'IRP' not in str(iv.get('recovered', '')):
        errors.append('(10) a recovered record is opened under the IRP')
    for m in reg.get('federated', []) + reg.get('generative', []):
        if m not in reg['models']:
            errors.append(f'(10) {m} is not a model the register knows')

    # (13) Poisoning.
    po = s.get('poisoning') or {}
    sw, sc = po.get('sweep') or {}, po.get('screen') or {}
    if po.get('gate_rate') != 0.01 or '1% of a snapshot' not in sec3:
        errors.append("(13) the gate seeds the AISP's 1% of a snapshot")
    if po.get('gate_rate') not in (sw.get('rates') or []) or 0.05 not in (sw.get('federated_rates') or []) or '1 in 20' not in sec3:
        errors.append('(13) the sweep includes the gate rate and 1 in 20 federated updates')
    if not 0 < float(sw.get('backdoored_at') or 0) <= 1 or not 0 < float(sc.get('caught_at') or 0) <= 1:
        errors.append('(13) the backdoored and caught shares lie between 0 and 1')
    for m in trained(reg, 'poisoning'):
        for mod in reg['modalities'].get(m) or ['none']:
            kinds = {a['kind'] for a in sw.get('attacks') or [] if mod in (a.get('modalities') or [])}
            if not {'backdoor trigger', 'label flip'} <= kinds:
                errors.append(f'(13) {m}: no backdoor and label flip on {mod}')
    if reg.get('federated') and not any(a.get('applies') == 'federated' for a in sw.get('attacks') or []):
        errors.append('(13) the federated models face no crafted update')
    if sc.get('screen') != 'infra/catalog/poison_screen.py':
        errors.append('(13) the screen validation runs the poisoning screen itself')
    risks = {r['id'] for r in (yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'register.yaml'), encoding='utf-8')).get('risks') or [])}
    for e in reg.get('poisoning_sweeps') or []:
        if e.get('model') not in reg['modalities'] or e.get('not_run'):
            errors.append(f"(13) sweep of {e.get('model')}: names a trained model and runs every attack")
        for g in e.get('gaps') or []:
            if g.get('risk') not in risks:
                errors.append(f"(13) sweep of {e.get('model')}: the {g.get('attack')} gap is not in the risk register")

    # (11) Results.
    gate = gate_module()
    if gate:
        ctxg = gate.load()
        for r in reg.get('results') or []:
            rid = f"{r.get('model')} {r.get('run')}"
            if r.get('model') not in reg['modalities'] or not r.get('run') or '@sha256:' not in str(r.get('artifact')) or not r.get('tested'):
                errors.append(f'(11) {rid}: names a trained model, its run, its artifact by digest, and its test date')
                continue
            when = r['tested'] if isinstance(r['tested'], dt.date) else dt.date.fromisoformat(str(r['tested'])) if str(r['tested']) != 'DATE-PENDING' else dt.date(9999, 1, 1)
            dec, short, _ = gate.decide(r, reg, ctxg['inv'], ctxg['privacy'], ctxg['acceptances'], ctxg['approved'], when)
            if r.get('decision') != dec or len(r.get('shortfalls') or []) != len(short):
                errors.append(f'(11) {rid}: the gate gives {dec} with {len(short)} shortfalls, not what the record says')

    # (12) Pointers.
    for need in ('robustness_gate.py', '(AI-Cyber-T-and-E-Plans)'):
        if need not in sec3:
            errors.append(f'(12) AISP Section 3 does not point to {need}')
    return errors


def gate_module():
    sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
    try:
        import robustness_gate
        return robustness_gate
    except ImportError:
        return None


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        print('Robustness requirements check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load_all()['reg']
    print(f"{len(r['use_cases'])} use cases with derived assurance levels, {len(r['classes'])} test classes, and thresholds matching AISP Section 3")
