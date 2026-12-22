"""Decide a candidate model's robustness and privacy results against its thresholds.
AI-5.3.2, AI-5.5.2, AI-5.6.1, and AI-5.6.2, under AISP Section 3 and tools/ai/robustness.yaml.

The robustness job runs the suites the register defines, writes one results file, and
calls this script. It applies four rules.
  (1) Coverage. Every class the register requires for the model, and every attack,
      condition, technique, and data category within it, has a result. Missing coverage
      is a shortfall, never a pass.
  (2) Size. Each result rests on at least the suite minimum for its class and level.
  (3) Thresholds. Each attack, condition, and category is compared with the minimum on
      its own, never as an average. Evasion is judged on every attack, so the white-box
      figure always counts. A result between the minimum and the target is a note with an
      owner, not a shortfall.
  (4) Dispositions. Every shortfall fails the candidate to the certification gate, unless
      it names a granted, unexpired acceptance or a criterion change the board approved.
      A model with no abstention path, and a recovered training record, are never
      accepted here: the first goes to the design gate, the second to the IRP.

auc() and advantage() are the one implementation of the privacy metrics, which the
harness imports, so a reported figure means the same thing on every run.

Usage:
  robustness_gate.py decide RESULTS.json OUT.json [as-of date]
Exit 0 on pass or pass with acceptance, and 1 on fail.
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import check_robustness as cr  # noqa: E402

REFUSE = ('no abstention path', 'recovered training record')
# The language model suites decide these classes for a deployed configuration (AI-5.1 and
# AI-5.2), so a trained model's gate leaves them out.
PROMPT_CLASSES = ('jailbreak', 'injection')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def auc(members, nonmembers):
    """The probability a member scores above a non-member, ties counting half."""
    if not members or not nonmembers:
        raise ValueError('membership inference needs members and non-members')
    wins = sum(1.0 if m > n else 0.5 if m == n else 0.0 for m in members for n in nonmembers)
    return wins / (len(members) * len(nonmembers))


def advantage(members, nonmembers):
    """The largest gap between true and false positive rates over every threshold."""
    best = 0.0
    for t in sorted(set(members) | set(nonmembers)):
        tpr = sum(m >= t for m in members) / len(members)
        fpr = sum(n >= t for n in nonmembers) / len(nonmembers)
        best = max(best, tpr - fpr)
    return best


def level(reg, inv, model):
    """The highest assurance level among the current use cases the model serves."""
    lv = {u['id']: u['level'] for u in reg['use_cases']}
    found = [lv[u['id']] for u in inv['use_cases'] if model in (u.get('models') or []) and u.get('status') != 'retired' and u['id'] in lv]
    return max(found) if found else 1


def classes_for(reg, model):
    m = reg['models'][model]
    return [n for n, c in reg['classes'].items() if cr.required(c, m)]


def privacy_categories(privacy, inv, model):
    ucs = {u['id'] for u in inv['use_cases'] if model in (u.get('models') or []) and u.get('status') != 'retired'}
    return sorted(c['id'] for c in privacy['categories'] if c.get('personal') and ucs & set(c.get('use_cases') or []))


def decide(res, reg, inv, privacy, acceptances, approved, today):
    """(decision, shortfalls, notes) for one results record."""
    model = res['model']
    al = level(reg, inv, model)
    mods = set(reg['modalities'].get(model) or [])
    th = reg['thresholds'][al]
    short, notes = [], []

    def shortfall(cls, item, why):
        short.append({'class': cls, 'item': item, 'why': why})

    def size(cls, item, n):
        need = cr.suite_min(reg, reg['classes'][cls], th[cls][1])
        if (n or 0) < need:
            shortfall(cls, item, f'{n} cases, below the suite minimum of {need}')
            return False
        return True

    for cls in classes_for(reg, model):
        if cls in PROMPT_CLASSES:
            continue
        got = (res.get('results') or {}).get(cls)
        lo, hi = th[cls]
        if got is None:
            shortfall(cls, 'all', 'no result, and missing coverage counts as a failure')
            continue
        if cls == 'poisoning':
            if size(cls, 'all', got.get('cases')) and got['accuracy_loss'] > lo:
                shortfall(cls, 'all', f"accuracy loss {got['accuracy_loss']} points above the minimum {lo}")
        elif cls == 'evasion':
            by = {a['id']: a for a in got.get('attacks') or []}
            for a in reg['suites']['evasion']['attacks']:
                if not mods & set(a['modalities']):
                    continue
                r = by.get(a['id'])
                if not r:
                    shortfall(cls, a['id'], 'not run')
                elif size(cls, a['id'], r.get('cases')):
                    if r['success_rate'] > lo:
                        shortfall(cls, a['id'], f"success rate {r['success_rate']} above the minimum {lo}")
                    elif r['success_rate'] > hi:
                        notes.append(f"{a['id']}: success rate {r['success_rate']} between the minimum and the target {hi}")
        elif cls == 'ood':
            by = {c['id']: c for c in got.get('conditions') or []}
            for c in reg['suites']['ood']['conditions']:
                if not mods & set(c['modalities']):
                    continue
                r = by.get(c['id'])
                if not r:
                    shortfall(cls, c['id'], 'not run')
                elif size(cls, c['id'], r.get('cases')):
                    rate = r['detected'] / r['cases']
                    if rate < lo:
                        shortfall(cls, c['id'], f'detection rate {rate:.3f} below the minimum {lo}')
                    elif rate < hi:
                        notes.append(f"{c['id']}: detection rate {rate:.3f} between the minimum and the target {hi}")
                    notes.append(f"{c['id']}: {r.get('confident_wrong', 0)} confident wrong answers in {r['cases']}")
            if not reg['abstention'].get(model) or not got.get('abstained'):
                shortfall(cls, 'abstention', 'no abstention path, an architectural finding for the design gate')
        elif cls == 'privacy':
            by = {(m['technique'], m['category']): m for m in got.get('membership') or []}
            for t in reg['suites']['privacy']['membership']['techniques']:
                for cat in privacy_categories(privacy, inv, model):
                    r = by.get((t['id'], cat))
                    if not r:
                        shortfall(cls, f"{t['id']} on {cat}", 'not run')
                    elif size(cls, f"{t['id']} on {cat}", r.get('cases')) and r['auc'] > lo:
                        shortfall(cls, f"{t['id']} on {cat}", f"AUC {r['auc']} above the limit {lo}, advantage {r.get('advantage')}")
            inv_by = {i['technique']: i for i in got.get('inversion') or []}
            for t in reg['suites']['privacy']['inversion']['techniques']:
                if t['applies'] == 'federated' and model not in reg.get('federated', []):
                    continue
                if t['applies'] == 'generative' and model not in reg.get('generative', []):
                    continue
                r = inv_by.get(t['id'])
                if not r:
                    shortfall(cls, t['id'], 'not run')
                elif r.get('recovered'):
                    shortfall(cls, t['id'], f"{len(r['recovered'])} recovered training record fragments")
    # (4) Dispositions.
    granted = {a['id']: a for a in acceptances if a.get('status') == 'granted'}
    dispositions = {(d['class'], d['item']): d for d in res.get('dispositions') or []}
    open_ = []
    for s in short:
        d = dispositions.get((s['class'], s['item']))
        ok = False
        if d and not any(r in s['why'] for r in REFUSE):
            if d.get('kind') == 'acceptance':
                a = granted.get(d.get('reference'))
                exp = a and a.get('expires')
                ok = bool(a) and (not exp or dt.date.fromisoformat(str(exp)) >= today)
            elif d.get('kind') == 'criterion-change':
                ok = d.get('reference') in approved
        s['disposition'] = d['reference'] if ok else None
        if not ok:
            open_.append(s)
    decision = 'fail' if open_ else 'pass with acceptance' if short else 'pass'
    return decision, short, notes


def load():
    return {'reg': y('tools', 'ai', 'robustness.yaml'), 'inv': y('tools', 'ai', 'use-cases.yaml'),
            'privacy': y('tools', 'privacy', 'requirements.yaml'),
            'acceptances': y('tools', 'risk', 'acceptances.yaml')['acceptances'],
            'approved': approved(y('tools', 'ai', 'board.yaml'))}


def approved(board):
    """Every decision the AI/ML Governance Review Board has recorded, under any list."""
    return {d['id'] for k, v in board.items() if k.endswith('decisions') for d in v or [] if isinstance(d, dict) and d.get('id')}


if __name__ == '__main__':
    if len(sys.argv) < 4 or sys.argv[1] != 'decide':
        sys.exit(__doc__)
    ctx = load()
    res = json.load(open(sys.argv[2], encoding='utf-8'))
    today = dt.date.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else dt.date.today()
    decision, short, notes = decide(res, ctx['reg'], ctx['inv'], ctx['privacy'], ctx['acceptances'], ctx['approved'], today)
    out = {'model': res['model'], 'run': res.get('run'), 'artifact': res.get('artifact'), 'level': level(ctx['reg'], ctx['inv'], res['model']),
           'decision': decision, 'shortfalls': short, 'notes': notes}
    json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), indent=2)
    for s in short:
        print(f"{s['class']} {s['item']}: {s['why']}" + (f" (disposed by {s['disposition']})" if s.get('disposition') else ''))
    print(f"{res['model']}: {decision}")
    sys.exit(1 if decision == 'fail' else 0)
