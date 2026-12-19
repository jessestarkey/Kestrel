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

Run from the repository root: python tools/ai/check_robustness.py
"""
import math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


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
    return errors


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        print('Robustness requirements check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load_all()['reg']
    print(f"{len(r['use_cases'])} use cases with derived assurance levels, {len(r['classes'])} test classes, and thresholds matching AISP Section 3")
