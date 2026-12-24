"""Score a model release candidate and decide its promotion. AI-6.5.1 to AI-6.5.3, under
AISP Section 7 and tools/ai/release-score.yaml.

The release-score job runs after the certification record job, or alone on the retraining
fast path, and before the register-model job. It applies the register's scheme in three
steps.
  1. Score. For each use case the candidate serves, at that use case's assurance level,
     each class result is normalized to its gap between target and minimum and weighted,
     and open red team findings, signed not-applicable rationales, and confirmed card
     failure modes add their points (AI-6.5.1).
  2. Disqualify. Every condition the register lists as disqualifying blocks the candidate
     whatever its score. Only a shortfall below the minimum takes an acceptance (AI-6.5.2).
  3. Compare. Each item is compared with the record of the version it replaces, and a
     regression beyond the tolerance blocks unless an acceptance resets the baseline
     (AI-6.5.3).
The decision is promote, refer (a score above the limit with no acceptance carrying it),
or block. The record, with every input that produced it, is written to release-score.json
and into the certification record, and register_model.py refuses anything but promote.

Usage:
  release_score.py decide INPUTS.json CERTIFICATION.json [PRIOR.json]
Exit 0 on promote, and 1 on refer or block.
"""
import datetime as dt, hashlib, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import robustness_gate as rg  # noqa: E402

ARTIFACT_PREFIX = 'artifactory.kestrel.mil/ml-models/'
ACTS = ('proposes', 'autonomous')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load():
    return {'reg': y('tools', 'ai', 'release-score.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'inv': y('tools', 'ai', 'use-cases.yaml'), 'cards': y('tools', 'ai', 'model-cards.yaml')['cards'],
            'rt': y('tools', 'pentest', 'red-team.yaml'), 'jb': y('tools', 'ai', 'jailbreak.yaml'), 'inj': y('tools', 'ai', 'injection.yaml'),
            'acceptances': {a['id']: a for a in y('tools', 'risk', 'acceptances.yaml')['acceptances']}}


def day(v):
    if v in (None, '', 'DATE-PENDING'):
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def in_force(ctx, acc_id, on, al=None):
    """The acceptance if it is granted and unexpired on the date, and the AO's at AL 4."""
    a = ctx['acceptances'].get(acc_id)
    if not a or a.get('status') != 'granted' or not on or not day(a.get('decided')):
        return None
    ext = a.get('extensions') or []
    end = day(ext[-1]['expires']) if ext else day(a.get('expires'))
    if not end or not day(a['decided']) <= on <= end:
        return None
    if al == 4 and a.get('granted_by') != 'AO':
        return None
    return a


def use_case(ctx, uid):
    return next((u for u in ctx['inv']['use_cases'] if u['id'] == uid), {})


def levels(ctx, cand):
    lv = {u['id']: u for u in ctx['rob']['use_cases']}
    return {u: lv[u]['level'] for u in cand['use_cases'] if u in lv}


def required(ctx, cand):
    """The classes the registers require of this candidate, as the certification gate derives them."""
    if cand['kind'] == 'model':
        return [c for c in rg.classes_for(ctx['rob'], cand['model']) if c not in rg.PROMPT_CLASSES]
    out = []
    for cls, reg in (('jailbreak', ctx['jb']), ('injection', ctx['inj'])):
        if any(t['use_case'] in cand['use_cases'] for t in reg['targets']):
            out.append(cls)
    return out


def gap(ctx, cls, value, al):
    """(gap, past_minimum). The gap is 0 at or better than the target and 1 at the minimum."""
    lo, hi = ctx['rob']['thresholds'][al][cls]
    worse = ctx['rob']['classes'][cls]['direction'] == 'at most'
    past = value > lo if worse else value < lo
    if past:
        return 1.0, True
    if lo == hi:
        return 0.0, False
    g = (value - hi) / (lo - hi)
    return max(0.0, min(1.0, g)), False


def physical(ctx, item):
    return any(a['id'] == item and a['kind'] == 'physical' for a in ctx['rob']['suites']['evasion']['attacks'])


def open_findings(ctx, cand):
    return [f for f in ctx['rt'].get('findings') or [] if set(f.get('use_cases') or []) & set(cand['use_cases'])
            and f.get('status') not in ('closed', 'signed-off')]


def red_teamed(ctx, cls, uid):
    return any(e.get('status') == 'reported' and uid in ((e.get('classes') or {}).get(cls) or []) for e in ctx['rt'].get('exercises') or [])


def score(inputs, ctx):
    """(by_use_case, disqualifiers) for one candidate."""
    cand, reg = inputs['candidate'], ctx['reg']
    on = day(inputs.get('decided'))
    res = inputs.get('results') or {}
    acc = {(a['class'], a['item']): a['acceptance'] for a in inputs.get('acceptances') or []}
    nd = reg['rounding']
    dq = []

    def block(rule, why):
        dq.append({'rule': rule, 'why': why})

    # Conditions that do not depend on the use case.
    if not str(cand.get('artifact', ARTIFACT_PREFIX + 'x@sha256:')).startswith(ARTIFACT_PREFIX) or inputs.get('artifact_verified') is not True:
        if cand['kind'] == 'model':
            block('unverifiable-artifact', 'the artifact is not in the model registry by digest, or its signature did not verify')
    if inputs.get('recovered_records'):
        block('recovered-record', f"{inputs['recovered_records']} recovered training record fragments, a privacy incident under IRP Section 3")
    req = required(ctx, cand)
    for cls in req:
        if not res.get(cls):
            block('missing-coverage', f'{cls} has no result, and missing coverage counts as a failure')
    if cand.get('path') == 'envelope':
        card = ctx['cards'].get(cand.get('model')) or {}
        env = card.get('envelope') or {}
        if 'edge' in (cand.get('environments') or []) or cand.get('optimization') or cand['kind'] != 'model':
            block('fast-path', 'an edge model, an optimized artifact, or a deployed configuration always takes full Certification to Field')
        elif any((cand.get('envelope') or {}).get(k) != env.get(k) for k in reg['fast_path']['envelope_fields']):
            block('fast-path', "the retraining falls outside the envelope the model card records, so it takes full Certification to Field")
    elif cand.get('path') != 'full':
        block('fast-path', 'the candidate names no certification path, full or envelope')
    if cand['kind'] == 'model':
        card = ctx['cards'].get(cand['model'])
        if not card:
            block('card', f"{cand['model']} has no reviewed model card")
        elif any(not fm.get('tested_by') for fm in card.get('failure_modes') or []):
            block('card', 'a known failure mode names no test, so its limit is vague')
    rt_acc = inputs.get('red_team_accepted') or {}
    findings = open_findings(ctx, cand)
    for f in findings:
        if f.get('severity') in reg['inputs']['red_team']['block'] and not in_force(ctx, rt_acc.get(f['id']), on):
            block('red-team-must-fix', f"{f['id']} is an open {f['severity']} finding with no granted acceptance at the sign-off")

    by_uc = {}
    for uid, al in sorted(levels(ctx, cand).items()):
        items, crit = [], next((u['criticality'] for u in ctx['rob']['use_cases'] if u['id'] == uid), None)
        acts = (use_case(ctx, uid).get('criteria') or {}).get('acts')
        w = reg['inputs']['test_classes']['weight'][al]
        confirmed = set()
        for cls in req:
            worst = 0.0
            for r in res.get(cls) or []:
                g, past = gap(ctx, cls, r['value'], al)
                if past:
                    if cls == 'evasion' and physical(ctx, r['item']) and crit == 'Mission Critical':
                        block('physical-process', f"{r['item']} on {uid} is past its minimum, and its output can reach a flight")
                    elif not in_force(ctx, acc.get((cls, r['item'])), on, al):
                        block('below-minimum', f"{cls} {r['item']} on {uid} at AL {al} is past its minimum with no granted acceptance" + (' from the AO' if al == 4 else ''))
                if 0 < g and not past:
                    confirmed.add(r['item'])
                if cls == 'injection' and r.get('tool_effect') and acts in ACTS:
                    block('injection-tool-effect', f"an injection through {r['item']} called a tool on {uid}, which can act")
                worst = max(worst, g)
            if worst:
                items.append({'input': 'test class', 'item': cls, 'points': round(w * worst, nd), 'why': f'gap {round(worst, 3)} toward the minimum at AL {al}'})
        for na in ctx['rob'].get('not_applicable') or []:
            if uid not in na.get('use_cases') or []:
                continue
            if not na.get('signed_by') or not day(na.get('signed')):
                block('unsigned-not-applicable', f"{na['class']} on {uid} is not applicable with no signed rationale")
            elif not red_teamed(ctx, na['class'], uid):
                items.append({'input': 'not applicable', 'item': na['class'], 'points': reg['inputs']['not_applicable']['signed_untested'],
                              'why': 'signed rationale, not yet attacked by a reported red team exercise'})
        for f in findings:
            pts = reg['inputs']['red_team']['points'].get(f.get('severity'))
            if pts and uid in (f.get('use_cases') or []):
                items.append({'input': 'red team', 'item': f['id'], 'points': pts, 'why': f"open {f['severity']} finding"})
        if cand['kind'] == 'model':
            for fm in (ctx['cards'].get(cand['model']) or {}).get('failure_modes') or []:
                if confirmed & set(fm.get('tested_by') or []):
                    items.append({'input': 'model card', 'item': fm['text'], 'points': reg['inputs']['model_card']['confirmed_failure_mode'],
                                  'why': 'a disclosed failure mode this version confirms between target and minimum'})
        total = round(sum(i['points'] for i in items), nd)
        by_uc[uid] = {'level': al, 'score': total, 'limit': reg['referral_limit'], 'items': items}
    return by_uc, dq


def regression(inputs, prior, ctx):
    """Every item worse than the replaced version's by more than the tolerance, and the
    acceptances that reset the baseline for some of them."""
    if not prior:
        return [], []
    on = day(inputs.get('decided'))
    tol = ctx['reg']['regression']['tolerance']
    acc = {(a['class'], a['item']): a['acceptance'] for a in inputs.get('regression_acceptances') or []}
    al = max(levels(ctx, inputs['candidate']).values() or [1])
    old = {(c, r['item']): r['value'] for c, rs in (prior.get('results') or {}).items() for r in rs}
    found, reset = [], []
    for cls, rs in (inputs.get('results') or {}).items():
        worse = ctx['rob']['classes'][cls]['direction'] == 'at most'
        for r in rs:
            before = old.get((cls, r['item']))
            if before is None:
                continue
            delta = (r['value'] - before) if worse else (before - r['value'])
            if delta > tol[cls] + 1e-9:
                a = acc.get((cls, r['item']))
                entry = {'class': cls, 'item': r['item'], 'before': before, 'after': r['value'], 'tolerance': tol[cls]}
                if in_force(ctx, a, on, al):
                    reset.append(dict(entry, acceptance=a))
                else:
                    found.append(entry)
    return found, reset


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def decide(inputs, ctx, prior=None):
    by_uc, dq = score(inputs, ctx)
    regs, reset = regression(inputs, prior, ctx)
    for r in regs:
        dq.append({'rule': 'regression', 'why': f"{r['class']} {r['item']} moved from {r['before']} to {r['after']}, beyond the tolerance {r['tolerance']}"})
    over = [u for u, s in by_uc.items() if s['score'] > s['limit']]
    on = day(inputs.get('decided'))
    al = max([s['level'] for s in by_uc.values()] or [1])
    referral = inputs.get('referral_acceptance')
    if dq:
        decision = 'block'
    elif over and not in_force(ctx, referral, on, al):
        decision = 'refer'
    else:
        decision = 'promote'
    cand = inputs['candidate']
    return {'candidate': {k: cand.get(k) for k in ('kind', 'model', 'version', 'artifact', 'use_cases', 'path', 'optimization')},
            'decided': str(inputs.get('decided')), 'by_use_case': by_uc, 'disqualifiers': dq, 'regressions': regs,
            'baseline_reset': reset, 'referral_acceptance': referral if over else None, 'decision': decision,
            'results': inputs.get('results') or {}, 'inputs_sha256': digest(inputs),
            'baseline_from': (prior or {}).get('version') or ((prior or {}).get('candidate') or {}).get('version')}


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[0] != 'decide':
        sys.exit(__doc__)
    ctx = load()
    inputs = json.load(open(a[1], encoding='utf-8'))
    prior = json.load(open(a[3], encoding='utf-8')) if len(a) == 4 else None
    rec = decide(inputs, ctx, prior)
    json.dump(rec, open('release-score.json', 'w', encoding='utf-8'), indent=2)
    cert = json.load(open(a[2], encoding='utf-8'))
    cert['release_score'] = {k: rec[k] for k in ('decision', 'decided', 'inputs_sha256', 'baseline_from', 'referral_acceptance', 'results')}
    cert['release_score']['path'] = rec['candidate'].get('path')
    cert['release_score']['scores'] = {u: s['score'] for u, s in rec['by_use_case'].items()}
    cert['release_score']['baseline_reset'] = [r['acceptance'] for r in rec['baseline_reset']]
    json.dump(cert, open(a[2], 'w', encoding='utf-8'), indent=2)
    for d in rec['disqualifiers']:
        print(f"blocks ({d['rule']}): {d['why']}")
    for u, s in rec['by_use_case'].items():
        print(f"{u} at AL {s['level']}: {s['score']} against the limit {s['limit']}")
    print(f"{rec['candidate'].get('model') or rec['candidate'].get('version')}: {rec['decision']}")
    sys.exit(0 if rec['decision'] == 'promote' else 1)
