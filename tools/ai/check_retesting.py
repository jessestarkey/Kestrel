"""Check operational adversarial re-testing. AI-9.9.1 to AI-9.9.3, under AISP Section 3.

The rules:
  (1) The prompt classes run monthly at AL 4 and every other class and level at least
      quarterly. Poisoning and privacy wait for retraining, and every other class has a
      cadence.
  (2) The targets are exactly the approved use cases. Each takes the classes its use case
      takes in operation: the jailbreak and injection classes its registers target for a
      managed model, and evasion and out-of-distribution for a trained one.
  (3) Every target kind has a production-equivalent environment, and an edge model is
      never tested on an aircraft in service.
  (4) The three out-of-cycle triggers are listed, each detected by a source that exists. A
      provider model change and an agent change go to Security Impact Analysis.
  (5) The continued-use rules equal AISP Section 3's table. The ISSM decides a breach, the
      AO is notified at AL 3 and AL 4, and a breach reopens certification.
  (6) Each re-test record names its target, kind, dates no later than the clock, results,
      and decision, and a breach names its re-assessment. Each re-assessment names the
      ISSM's decision, the AO notification where its level needs one, and a disposition,
      and an acceptance is an operational-retest gate acceptance.
  (7) The AISP links the register and the re-test tool, and the template runs the tool.

A date reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/ai/check_retesting.py
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    y = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
    return {'reg': y('tools', 'ai', 'retesting.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'), 'inv': y('tools', 'ai', 'use-cases.yaml'),
            'jb': y('tools', 'ai', 'jailbreak.yaml'), 'inj': y('tools', 'ai', 'injection.yaml'),
            'acceptances': {a['id']: a for a in y('tools', 'risk', 'acceptances.yaml')['acceptances']},
            'aisp': read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'),
            'template': read('infra', 'pipeline', 'templates', 'operational-retest.gitlab-ci.yml'),
            'clock': dt.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of'])}


def day(v):
    if v == 'DATE-PENDING':
        return 'pending'
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except (TypeError, ValueError):
        return None


def check(d):
    reg, errors = d['reg'], []
    c = reg.get('cadence') or {}
    # (1)
    m = c.get('months') or {}
    if (m.get('prompt') or {}).get(4) != 1:
        errors.append('(1) the prompt classes run monthly at AL 4')
    if any(not isinstance(v, int) or v > 3 for k in ('prompt', 'model') for v in (m.get(k) or {}).values()) or set(m.get('model') or {}) != {1, 2, 3, 4} or set(m.get('prompt') or {}) != {1, 2, 3, 4}:
        errors.append('(1) every class runs at least quarterly at every level')
    if set(c.get('on_retraining') or []) != {'poisoning', 'privacy'}:
        errors.append('(1) poisoning and privacy wait for retraining')
    if set(c.get('prompt_classes') or []) | set(c.get('model_classes') or []) | set(c.get('on_retraining') or []) != set(d['rob']['classes']):
        errors.append('(1) every robustness class has a cadence or waits for retraining')
    # (2)
    approved = {u['id']: u for u in d['inv']['use_cases'] if u.get('status') == 'approved'}
    targets = {t['id']: t for t in reg.get('targets') or []}
    if set(targets) != set(approved):
        errors.append(f'(2) the targets {sorted(targets)} are not the approved use cases {sorted(approved)}')
    for uid, t in targets.items():
        u = approved.get(uid) or {}
        origin = d['rob']['models'].get(t.get('model'), {}).get('origin')
        if t.get('model') not in (u.get('models') or []):
            errors.append(f'(2) {uid}: names a model its use case does not run')
        if origin == 'managed':
            want = sorted(cls for cls, r in (('jailbreak', d['jb']), ('injection', d['inj'])) if any(x['use_case'] == uid for x in r['targets']))
            kind = 'use-case'
        else:
            want = sorted(c.get('model_classes') or [])
            kind = 'edge-model' if t.get('model') == 'onboard-detection' else 'cloud-model'
        if sorted(t.get('classes') or []) != want:
            errors.append(f'(2) {uid}: re-tests {t.get("classes")}, not {want}')
        if t.get('kind') != kind:
            errors.append(f'(2) {uid}: is a {kind} target')
    # (3)
    envs = reg.get('environments') or {}
    for t in targets.values():
        if not envs.get(t.get('kind')):
            errors.append(f"(3) {t['id']}: its kind {t.get('kind')} has no environment")
    if not re.search(r'spare|simulator', str(envs.get('edge-model')), re.I) or not reg.get('identity') or not reg.get('notify'):
        errors.append('(3) an edge model is tested on a spare or the simulator, under the test identity, with the Security Team told')
    # (4)
    trig = {t.get('id'): t for t in reg.get('triggers') or []}
    if set(trig) != {'provider-model-change', 'agent-change', 'suite-change'}:
        errors.append('(4) the triggers are a provider model change, an agent change, and a suite change')
    for tid, t in trig.items():
        for s in t.get('detected_by') or [{}]:
            if not s.get('source') or not os.path.isfile(os.path.join(ROOT, s['source'])):
                errors.append(f"(4) {tid}: detection source {s.get('source')} does not exist")
    if not all((trig.get(k) or {}).get('sia') for k in ('provider-model-change', 'agent-change')) or not os.path.isfile(os.path.join(ROOT, str(reg.get('sia_intake')))):
        errors.append('(4) a provider model change and an agent change go to Security Impact Analysis through the SIA intake')
    # (5)
    sec3 = d['aisp'].split('**Use during re-assessment', 1)[-1].split('**Tooling sources', 1)[0]
    rows = dict(re.findall(r'^\| (AL [^|]+?) \| (.+?) \|\r?$', sec3, re.M))
    cu = reg.get('continued_use') or {}
    want = {4: rows.get('AL 4'), 3: rows.get('AL 3'), 2: rows.get('AL 1 and AL 2'), 1: rows.get('AL 1 and AL 2')}
    norm = lambda s: str(s).rstrip('.').strip()  # noqa: E731
    if any(norm(cu.get(k)) != norm(v) for k, v in want.items()):
        errors.append("(5) the continued-use rules differ from AISP Section 3's table")
    b = reg.get('breach') or {}
    if b.get('decided_by') != 'ISSM' or b.get('notify_ao_levels') != [3, 4] or set(b.get('dispositions') or []) != {'remediation', 'compensating', 'acceptance'} or not b.get('reopens'):
        errors.append('(5) the ISSM decides a breach, the AO is notified at AL 3 and AL 4, and a breach reopens certification')
    # (6)
    ras = {r.get('id'): r for r in reg.get('reassessments') or []}
    for r in reg.get('retests') or []:
        w = r.get('id')
        if not re.fullmatch(r'RTS-\d{4}-\d{3}', str(w)) or r.get('target') not in targets:
            errors.append(f'(6) {w}: needs an RTS ID and a known target')
        if r.get('kind') not in ('scheduled', 'out-of-cycle') or (r.get('kind') == 'out-of-cycle' and r.get('trigger') not in trig):
            errors.append(f'(6) {w}: is scheduled, or out of cycle with a listed trigger')
        ran = day(r.get('ran'))
        if ran is None or (isinstance(ran, dt.date) and ran > d['clock']):
            errors.append(f'(6) {w}: ran on a date no later than the clock')
        if r.get('decision') not in ('pass', 'breach') or not r.get('results'):
            errors.append(f'(6) {w}: records its results and decision')
        if r.get('decision') == 'breach' and r.get('reassessment') not in ras:
            errors.append(f'(6) {w}: a breach names its re-assessment')
    for k, r in ras.items():
        if not re.fullmatch(r'RAS-\d{4}-\d{3}', str(k)) or not (r.get('decided_by') or {}).get('name'):
            errors.append(f'(6) {k}: needs a RAS ID and the ISSM decision')
        if r.get('level') in b.get('notify_ao_levels', []) and not r.get('ao_notified'):
            errors.append(f'(6) {k}: at AL {r.get("level")} the AO is notified')
        if r.get('disposition') not in b.get('dispositions', []):
            errors.append(f'(6) {k}: is disposed of by remediation, compensating controls, or acceptance')
        if r.get('disposition') == 'acceptance' and ((d['acceptances'].get(r.get('acceptance')) or {}).get('ai_gate') or {}).get('gate') != 'operational-retest':
            errors.append(f'(6) {k}: an acceptance is an operational-retest gate acceptance in the register')
    # (7)
    if 'tools/ai/retesting.yaml' not in d['aisp'] or 'tools/ai/retest.py' not in d['aisp']:
        errors.append('(7) the AISP links the re-testing register and the re-test tool')
    if 'tools/ai/retest.py evaluate' not in d['template'] or 'tools/ai/retest.py schedule' not in d['template']:
        errors.append('(7) the operational re-test template runs the re-test tool')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('\n'.join(errs))
    print(f"Operational re-testing: {len(d['reg']['targets'])} targets, {len(d['reg']['triggers'])} triggers, {len(d['reg']['retests'])} re-tests recorded")
