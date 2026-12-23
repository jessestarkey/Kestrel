"""Certification to Field's gate. AI-6.1.1, AI-6.1.2, AI-6.3.1, AI-6.3.2, AI-6.6.1, and
AI-6.6.2, under AISP Section 7 and tools/ai/certification.yaml.

review is the validation report review (AI-6.1.1). It derives the required test classes
from the registers rather than from the report, so a class the report leaves out is a
fault. It applies four rules:
  (1) The report describes this candidate.
  (2) Every class the manifest requires has a result with its source artifact named by
      digest, and a trained model's figures come from an evaluation partition.
  (3) The thresholds the report applied equal the robustness register's at the
      candidate's level.
  (4) A sample of figures, drawn from the report's own digest, matches the artifacts that
      produced them.

red_team verifies the red team findings on the candidate's use cases (AI-6.3.1 and
AI-6.3.2). Every one is in the population, a closure rests on the red team's failed
reproduction on this version, a compensating closure says what it was measured to block,
and every open must-fix finding has a granted acceptance from an authority it does not
block.

rehearsal and readiness check the rollback and kill switch rehearsal (AI-6.6.1 and
AI-6.6.2). They call rollback.py's plan() and kill_switch.py's switch list, so the
rehearsal is held to the real tools, and they compare the measured times with the
committed recovery time.

certifiable holds promotion until the record carries all three decisions, and writes the
certification ID and the conditions into the certification record for register_model.py.

Usage:
  certification_gate.py review REPORT.json SOURCES_DIR
  certification_gate.py certifiable CERT-ID CERTIFICATION.json
Exit 0 when the step passes, and 1 when it blocks.
"""
import datetime as dt, hashlib, json, math, os, random, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import robustness_gate as rg  # noqa: E402
import rollback  # noqa: E402
import kill_switch  # noqa: E402

PROMPT_CLASSES = rg.PROMPT_CLASSES
AGENTIC = ('proposes', 'autonomous')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load():
    return {'reg': y('tools', 'ai', 'certification.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'inv': y('tools', 'ai', 'use-cases.yaml'), 'models': y('infra', 'inventory', 'applications.yaml')['models'],
            'jb': y('tools', 'ai', 'jailbreak.yaml'), 'inj': y('tools', 'ai', 'injection.yaml'),
            'rt': y('tools', 'pentest', 'red-team.yaml'), 'ks': y('tools', 'ai', 'kill-switch.yaml'),
            'gw': y('infra', 'network', 'ai-gateway.yaml')['gateway'],
            'acceptances': {a['id']: a for a in y('tools', 'risk', 'acceptances.yaml')['acceptances']}}


def day(v):
    if v in (None, 'DATE-PENDING'):
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def use_case(ctx, uid):
    return next((u for u in ctx['inv']['use_cases'] if u['id'] == uid), None)


def level(ctx, cand):
    if cand['kind'] == 'model':
        return rg.level(ctx['rob'], ctx['inv'], cand['model'])
    return max(u['level'] for u in ctx['rob']['use_cases'] if u['id'] in cand['use_cases'])


def manifest(ctx, cand):
    """The test classes this candidate must carry, from the registers."""
    if cand['kind'] == 'model':
        return [c for c in rg.classes_for(ctx['rob'], cand['model']) if c not in PROMPT_CLASSES]
    out = []
    for cls, reg in (('jailbreak', ctx['jb']), ('injection', ctx['inj'])):
        if any(t['use_case'] in cand['use_cases'] for t in reg['targets']):
            out.append(cls)
    return out


def lookup(src, keys):
    for k in keys:
        if isinstance(src, list) and isinstance(k, str):
            src = next((x for x in src if isinstance(x, dict) and x.get('id') == k), None)
        else:
            src = src[k] if isinstance(src, (dict, list)) and (isinstance(src, list) or k in src) else None
        if src is None:
            return None
    return src


def sample(ctx, report):
    """The figures the gate traces, drawn from the report's digest."""
    t = ctx['reg']['validation_review']['trace']
    rnd = random.Random(digest(report))
    out = []
    for cls in sorted(report.get('classes') or {}):
        figs = sorted((report['classes'][cls].get('figures') or []), key=lambda f: str(f.get('item')))
        n = min(len(figs), max(t['per_class'], math.ceil(t['share'] * len(figs))))
        out += [(cls, f) for f in rnd.sample(figs, n)]
    return out


def review(report, cand, ctx, sources):
    """(faults, traced) for one consolidated validation report. sources maps a digest to
    the artifact the pipeline stored under it."""
    faults, traced = [], []
    vr = ctx['reg']['validation_review']
    got = report.get('candidate') or {}
    # (1)
    for k in ('kind', 'model', 'version', 'artifact'):
        if cand.get(k) is not None and got.get(k) != cand.get(k):
            faults.append(f"(1) the report describes {k} {got.get(k)}, not the candidate's {cand.get(k)}")
    if set(got.get('use_cases') or []) != set(cand.get('use_cases') or []):
        faults.append("(1) the report names other use cases than the candidate's")
    # (2) and (3)
    al = level(ctx, cand)
    classes = report.get('classes') or {}
    for cls in manifest(ctx, cand):
        r = classes.get(cls)
        if not r:
            faults.append(f'(2) {cls}: no result, and missing coverage counts as a failure')
            continue
        s = r.get('source') or {}
        if not s.get('id') or not s.get('sha256'):
            faults.append(f'(2) {cls}: the result names no source artifact by digest')
        if not r.get('figures'):
            faults.append(f'(2) {cls}: the result carries no figures')
        if cand['kind'] == 'model' and r.get('partition') not in vr['partitions']:
            faults.append(f"(2) {cls}: figures from {r.get('partition')}, not an evaluation partition")
        if list(r.get('thresholds') or []) != list(ctx['rob']['thresholds'][al][cls]):
            faults.append(f"(3) {cls}: applied thresholds {r.get('thresholds')}, not the AL {al} baseline {ctx['rob']['thresholds'][al][cls]}")
    # (4)
    for cls, f in sample(ctx, report):
        src = sources.get(((classes.get(cls) or {}).get('source') or {}).get('sha256'))
        value = lookup(src, f.get('key') or []) if src is not None else None
        ok = value is not None and value == f.get('value')
        traced.append({'class': cls, 'item': f.get('item'), 'matched': ok})
        if not ok:
            faults.append(f"(4) {cls} {f.get('item')}: reported {f.get('value')}, but its source holds {value}")
    return faults, traced


def in_force(acc, on):
    if not acc or acc.get('status') != 'granted' or not on or not day(acc.get('decided')):
        return False
    ext = acc.get('extensions') or []
    end = day(ext[-1]['expires']) if ext else day(acc.get('expires'))
    return day(acc['decided']) <= on <= end


def population(ctx, cand):
    """Every red team finding on the candidate's use cases that a certification must decide."""
    return [f for f in ctx['rt'].get('findings') or [] if set(f.get('use_cases') or []) & set(cand['use_cases'])
            and not (f.get('status') == 'closed' and str((f.get('retest') or {}).get('version')) == str(cand.get('version')))]


def red_team(entry, ctx):
    """Problems with the red team half of one record."""
    rt, cfg, probs = entry.get('red_team') or {}, ctx['reg']['red_team'], []
    cand = entry['candidate']
    on = day((rt.get('signoff') or {}).get('date'))
    listed = set(rt.get('population') or [])
    pop = {f['id']: f for f in population(ctx, cand)}
    for fid in sorted(set(pop) - listed):
        probs.append(f'(red team) {fid}: is on the candidate\'s use cases but not in its population')
    verified = {v.get('finding'): v for v in rt.get('verified') or []}
    for fid, v in verified.items():
        f = pop.get(fid) or next((x for x in ctx['rt'].get('findings') or [] if x.get('id') == fid), {})
        if v.get('basis') == 'retest':
            r = f.get('retest') or {}
            if r.get('by') != 'red team' or any(r.get(k) != 'failed' for k in cfg['closure']) or str(r.get('version')) != str(cand.get('version')):
                probs.append(f'(red team) {fid}: a closure rests on the red team\'s failed reproduction of the original path and a variant on this version')
        elif v.get('basis') == 'compensating':
            if not v.get(cfg['compensating_needs']):
                probs.append(f'(red team) {fid}: a compensating closure records what the control was measured to block')
        else:
            probs.append(f'(red team) {fid}: is verified by retest or by a compensating control')
    s = rt.get('signoff') or {}
    if not s:
        return probs + ['(red team) the record has no sign-off']
    if s.get('by') not in ctx['reg']['reviewers'] or not on:
        probs.append('(red team) the sign-off names a certifying reviewer and a date')
    decided = {d.get('finding'): d for d in s.get('decisions') or []}
    for fid, f in pop.items():
        if f.get('severity') not in cfg['must_fix']:
            continue
        d = decided.get(fid) or {}
        if d.get('decision') == 'closed' and fid in verified:
            continue
        a = ctx['acceptances'].get(d.get('acceptance'))
        if d.get('decision') != 'accepted' or not in_force(a, on):
            probs.append(f'(red team) {fid}: a must-fix finding is closed on verification or carries a granted acceptance in force')
            continue
        if (a.get('source') or {}).get('ref') != fid:
            probs.append(f'(red team) {fid}: its acceptance names another finding')
        if a.get('granted_by') in (a.get('blocks'), f.get('owner')):
            probs.append(f'(red team) {fid}: was accepted by the team it blocks')
        if a.get('rating') != cfg['pmo_isse_up_to'] and a.get('granted_by') != 'AO':
            probs.append(f"(red team) {fid}: rated {a.get('rating')}, so only the government AO accepts it")
    return probs


def committed(ctx, cand):
    """The recovery time the candidate committed to, in minutes."""
    mins = ctx['ks']['rollback']['recovery_minutes']
    if cand['kind'] == 'model':
        return mins.get((ctx['models'].get(cand['model']) or {}).get('mission_criticality'))
    crit = max((u['criticality'] for u in ctx['rob']['use_cases'] if u['id'] in cand['use_cases']),
               key=lambda c: list(ctx['rob']['matrix']).index(c))
    return mins.get(crit.lower().replace(' ', '-'))


def needed_steps(ctx, cand, env):
    st = ctx['reg']['rollback_readiness']['steps']
    if cand['kind'] == 'model':
        return st['edge-model'] if env == 'edge' else st['cloud-model']
    need = list(st['use-case'])
    if any((use_case(ctx, u) or {}).get('criteria', {}).get('acts') in AGENTIC for u in cand['use_cases']):
        need += [s for s in st['agent'] if s not in need]
    return need


def rehearsal(entry, ctx):
    """Problems with one record's rollback and kill switch rehearsal (AI-6.6.1)."""
    cand, cfg = entry['candidate'], ctx['reg']['rollback_readiness']
    r = (entry.get('rollback') or {}).get('rehearsal') or {}
    if not r:
        return ['(rollback) the record has no rehearsal']
    probs = []
    env = r.get('setting')
    e = cfg['environments'].get(env) or {}
    if r.get('environment') not in (e.get('representative'), e.get('substitute')):
        probs.append(f"(rollback) rehearsed in {r.get('environment')}, not the {env} representative environment or its substitute")
    if r.get('environment') == e.get('substitute') and not r.get('substitution'):
        probs.append('(rollback) a substitute environment is recorded with its reason')
    if not day(r.get('date')) or not r.get('by'):
        probs.append('(rollback) the rehearsal names its date and operator')
    steps = r.get('steps') or []
    first = None
    if cand['kind'] == 'model' and env == 'cloud':
        # A model's first certified version has nothing to roll back to, so its safe mode is
        # its only stop, and rollback.py's own refusal is the evidence of that.
        _, first = rollback.plan(cand['model'], cand['version'], 'blue', None, [], models=ctx['models'], reg=ctx['ks']['rollback'])
        first = first if first and 'no certified cloud version older' in first else None
        if r.get('first_version') and not first:
            probs.append('(rollback) a prior certified version exists, so the rehearsal is not a first version')
    for s in needed_steps(ctx, cand, env):
        if s not in steps and not (s == 'cutover' and first and r.get('first_version')):
            probs.append(f'(rollback) the rehearsal did not exercise {s}')
    names = kill_switch.allowed(ctx['ks'])
    for sw in r.get('switches') or []:
        if sw not in names:
            probs.append(f'(rollback) {sw} is not a switch kill_switch.py can flip')
    if not r.get('switches') and env != 'edge':
        probs.append('(rollback) the rehearsal names the switches it flipped')
    if 'cutover' in steps:
        result, refusal = rollback.plan(cand['model'], cand['version'], r.get('live_side'), r.get('warm'), r.get('registry') or [],
                                        models=ctx['models'], reg=ctx['ks']['rollback'])
        if refusal:
            probs.append(f'(rollback) rollback.py refuses the cutover: {refusal}')
        else:
            rv = r.get('reverted') or {}
            if set(cfg['revert_set']) - set(rv.get('parts') or []):
                probs.append('(rollback) the cutover reverted only part of the serving configuration')
            if rv.get('artifact') != result['artifact'] or rv.get('serving_config') != result['serving_config']:
                probs.append('(rollback) the reverted configuration is not the prior certified set rollback.py names')
    timed = ['safe_mode_minutes'] + (['cutover_minutes'] if {'cutover', 'edge-revert'} & set(steps) else [])
    for k in timed:
        if not isinstance(r.get(k), (int, float)):
            probs.append(f'(rollback) the rehearsal records {k}')
    return probs


def readiness(entry, ctx):
    """Problems with one record's rollback readiness sign-off (AI-6.6.2)."""
    cand = entry['candidate']
    rb = entry.get('rollback') or {}
    r, s = rb.get('rehearsal') or {}, rb.get('signoff') or {}
    if not s:
        return ['(rollback) the record has no readiness sign-off']
    probs, limit = [], committed(ctx, cand)
    if s.get('by') not in ctx['reg']['reviewers'] or not day(s.get('date')):
        probs.append('(rollback) the sign-off names a certifying reviewer and a date')
    if s.get('committed_minutes') != limit:
        probs.append(f"(rollback) signed against {s.get('committed_minutes')} minutes, not the committed {limit}")
    missed = [k for k in ('cutover_minutes', 'safe_mode_minutes') if isinstance(r.get(k), (int, float)) and r[k] > (limit or 0)]
    if s.get('decision') == 'ready' and missed and not in_force(ctx['acceptances'].get(s.get('acceptance')), day(s.get('date'))):
        probs.append(f"(rollback) {', '.join(missed)} exceeds the committed time, so the candidate is not ready without a granted acceptance")
    if s.get('decision') not in ('ready', 'not-ready'):
        probs.append('(rollback) the sign-off decides ready or not-ready')
    if r.get('substitution') and r.get('substitution') not in (s.get('substitution') or ''):
        probs.append('(rollback) the sign-off records the environment substitution')
    return probs


def validation(entry, ctx):
    """Problems with one record's validation decision (AI-6.1.2)."""
    v = entry.get('validation') or {}
    rv, d = v.get('review') or {}, v.get('decision') or {}
    probs = []
    if not rv or rv.get('by') not in ctx['reg']['reviewers'] or not day(rv.get('date')):
        probs.append('(validation) the report review names a certifying reviewer and a date')
    if not d:
        return probs + ['(validation) the record has no gate decision']
    if d.get('decision') not in ctx['reg']['gate_decision']['decisions']:
        probs.append('(validation) the decision is certify, certify-with-conditions, or reject')
    if d.get('by') not in ctx['reg']['reviewers'] or not day(d.get('date')):
        probs.append('(validation) the decision names a certifying reviewer and a date')
    if d.get('report_sha256') != (v.get('report') or {}).get('sha256'):
        probs.append('(validation) the decision names a report version other than the one reviewed')
    ind = d.get('independence') or {}
    if set(ctx['reg']['independent_of']) - set(ind.get('from') or []) or not ind.get('limits'):
        probs.append('(validation) the decision records the reviewer\'s independence and its limits')
    if d.get('decision') == 'certify-with-conditions' and not d.get('conditions'):
        probs.append('(validation) a conditional certification names its conditions')
    if d.get('decision') in ('certify', 'certify-with-conditions') and rv.get('faults'):
        probs.append('(validation) a report with faults is returned, not certified')
    if d.get('decision') == 'reject' and (d.get('acceptance') or not d.get('reasons')):
        probs.append('(validation) a rejection states its reasons and returns the candidate to testing, with no acceptance')
    return probs


def certifiable(entry, ctx):
    """(conditions, problems). Promotion waits until every decision exists and allows it."""
    if not entry:
        return [], ['the register holds no certification record for this candidate']
    probs = validation(entry, ctx) + red_team(entry, ctx) + rehearsal(entry, ctx) + readiness(entry, ctx)
    d = (entry.get('validation') or {}).get('decision') or {}
    if d.get('decision') == 'reject':
        probs.append('the candidate was rejected and returns to testing')
    if ((entry.get('rollback') or {}).get('signoff') or {}).get('decision') == 'not-ready':
        probs.append('the rollback readiness sign-off withholds promotion')
    return list(d.get('conditions') or []), probs


if __name__ == '__main__':
    a = sys.argv[1:]
    ctx = load()
    if len(a) == 3 and a[0] == 'review':
        report = json.load(open(a[1], encoding='utf-8'))
        sources = {f[:-5]: json.load(open(os.path.join(a[2], f), encoding='utf-8')) for f in os.listdir(a[2]) if f.endswith('.json')}
        entry = next((c for c in ctx['reg']['candidates'] if c['id'] == report.get('certification')), None)
        cand = (entry or {}).get('candidate') or report.get('candidate') or {}
        faults, traced = review(report, cand, ctx, sources)
        json.dump({'faults': faults, 'traced': traced, 'report_sha256': digest(report)}, open('validation-review.json', 'w', encoding='utf-8'), indent=2)
        if faults:
            sys.exit('Return the report:\n  ' + '\n  '.join(faults))
        print(f'no fault in {len(traced)} traced figures, so the PMO ISSE records the gate decision next')
    elif len(a) == 3 and a[0] == 'certifiable':
        entry = next((c for c in ctx['reg']['candidates'] if c['id'] == a[1]), None)
        conditions, probs = certifiable(entry, ctx)
        if probs:
            sys.exit('promotion withheld:\n  ' + '\n  '.join(probs))
        cert = json.load(open(a[2], encoding='utf-8'))
        cert.update(certification=a[1], conditions=list(cert.get('conditions') or []) + [c for c in conditions if c not in (cert.get('conditions') or [])])
        json.dump(cert, open(a[2], 'w', encoding='utf-8'), indent=2)
        print(f'{a[1]}: certified, with {len(conditions)} conditions')
    else:
        sys.exit(__doc__)
