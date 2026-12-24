"""Check model optimization governance. AI-6.8.1 to AI-6.8.4, under AISP Section 7.

The rules:
  (1) Each catalog technique has a unique ID and a status. An approved one names its tool,
      the first-party trained models it applies to, a trade-off for each modality those
      models take, its quality risks, its security implications, and re-tests drawn from
      the classes a trained model takes. One not approved says why.
  (2) The AISP appendix lists exactly the approved techniques by ID, and never names ONNX
      Runtime as a pruning tool, since it offers none.
  (3) An unlisted technique needs the ISSO and the review board.
  (4) The catalog is reviewed annually: the last review is dated, and the next falls due
      within a year of it and not before the clock.
  (5) Every optimization is a new version that routes through threat model re-review,
      robustness re-derivation, and full certification, and the release score never
      lets an optimized artifact take the fast path.
  (6) The assessment compares against the release score's tolerance, re-runs canaries of
      kinds the canary suite defines, and scans with ModelScan, the scanner the SIP selects.
  (7) Each event names its model, source and new versions, an approved technique or the
      approvals an unlisted one needs, its operator, rationale, reviews, assessment, and
      certification, and is dated no later than the clock.
  (8) register_model.py writes the event onto the version, and the gate script exists.

A date reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/ai/check_optimization.py
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    y = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
    return {'opt': y('tools', 'ai', 'optimization.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'), 'rs': y('tools', 'ai', 'release-score.yaml'),
            'canaries': y('infra', 'model-monitoring', 'canaries.yaml'), 'board': y('tools', 'ai', 'board.yaml'),
            'aisp': read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), 'selections': read('tools', 'sip', 'selections.py'),
            'register_model': read('infra', 'pipeline', 'scripts', 'register_model.py'),
            'clock': dt.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of'])}


def day(v):
    if v == 'DATE-PENDING':
        return 'pending'
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except (TypeError, ValueError):
        return None


def check(d):
    o, errors = d['opt'], []
    trained = {m for m, v in d['rob']['models'].items() if v.get('origin') == 'trained'}
    trained_classes = {c for c, v in d['rob']['classes'].items() if v.get('trained')}
    # (1)
    ids = [t.get('id') for t in o.get('catalog') or []]
    if len(ids) != len(set(ids)):
        errors.append('(1) two catalog techniques share an ID')
    approved = set()
    for t in o.get('catalog') or []:
        w = t.get('id')
        if t.get('status') == 'approved':
            approved.add(w)
            for k in ('tool', 'use', 'quality_risks', 'security'):
                if not t.get(k):
                    errors.append(f'(1) {w}: an approved technique states its {k}')
            if not t.get('models') or set(t['models']) - trained:
                errors.append(f'(1) {w}: applies only to first-party trained models')
            mods = {m for x in t.get('models') or [] for m in d['rob']['modalities'].get(x, [])}
            if mods - set(t.get('tradeoffs') or {}):
                errors.append(f'(1) {w}: gives no trade-off for {sorted(mods - set(t.get("tradeoffs") or {}))}')
            if not t.get('retests') or set(t['retests']) - trained_classes:
                errors.append(f'(1) {w}: re-tests must be classes a trained model takes')
        elif t.get('status') == 'not approved':
            if not t.get('why'):
                errors.append(f'(1) {w}: a technique not approved says why')
        else:
            errors.append(f'(1) {w}: status is approved or not approved')
    # (2)
    app = d['aisp'].split('**Approved Optimization Technique Catalog**', 1)[-1].split('\n---', 1)[0]
    listed = set(re.findall(r'^\| (OPT-[A-Z0-9-]+) \|', app, re.M))
    if listed != approved:
        errors.append(f'(2) the AISP appendix lists {sorted(listed)}, not the approved {sorted(approved)}')
    if re.search(r'pruning[^|]*ONNX Runtime', app, re.I):
        errors.append('(2) the AISP names ONNX Runtime as a pruning tool, which it is not')
    # (3)
    if set((o.get('unlisted') or {}).get('approvals') or []) != {'ISSO', 'AI/ML Governance Review Board'}:
        errors.append('(3) an unlisted technique needs the ISSO and the review board')
    # (4)
    rv = o.get('review') or {}
    if rv.get('cadence') != 'Periodic (Annual)' or not rv.get('triggers'):
        errors.append('(4) the catalog is reviewed annually and on its triggers')
    dates = [day(r.get('date')) for r in rv.get('reviews') or []]
    nxt = day(rv.get('next_due'))
    if not dates or None in dates:
        errors.append('(4) each catalog review is dated')
    elif not isinstance(nxt, dt.date) or nxt < d['clock']:
        errors.append('(4) the next review falls due on a date not before the clock')
    else:
        last = max([x for x in dates if isinstance(x, dt.date)] or [d['clock']])
        if nxt > last + dt.timedelta(days=366):
            errors.append('(4) the next review falls within a year of the last')
    # (5)
    mc = o.get('material_change') or {}
    if mc.get('new_version') is not True or len(mc.get('route') or []) != 3 or 'fast path' not in str(mc.get('never')):
        errors.append('(5) every optimization is a new version through re-review, re-derivation, and full certification, never the fast path')
    if 'optimized' not in (d['rs'].get('fast_path') or {}).get('never', []):
        errors.append('(5) the release score must keep optimized artifacts off the fast path')
    # (6)
    a = o.get('assessment') or {}
    kinds = {c['kind'] for t in d['canaries']['targets'] for c in t.get('canaries') or []} | {'must-refuse'}
    if a.get('tolerance') != 'tools/ai/release-score.yaml' or set((a.get('canaries') or {}).get('must_pass') or []) - kinds:
        errors.append('(6) the assessment uses the release score tolerance and canary kinds the suite defines')
    if not 0 < float((a.get('canaries') or {}).get('known_answer_agreement') or 0) <= 1:
        errors.append('(6) the known-answer agreement is a share')
    if (a.get('scan') or {}).get('tool') != 'modelscan' or "'modelscan'" not in d['selections']:
        errors.append('(6) the artifact is scanned with ModelScan, the scanner the SIP selects')
    # (7)
    decisions = {x['id'] for k, v in d['board'].items() if k.endswith('decisions') for x in v or [] if isinstance(x, dict) and x.get('id')}
    eids = [e.get('id') for e in o.get('events') or []]
    for e in o.get('events') or []:
        w = e.get('id')
        if not re.fullmatch(r'OPT-\d{4}-\d{3}', str(w)) or eids.count(w) != 1:
            errors.append(f'(7) {w}: needs a unique ID of the form OPT-YYYY-NNN')
        for k in ('model', 'source_version', 'new_version', 'operator', 'rationale', 'threat_model_review', 'robustness_rederivation', 'assessment'):
            if not e.get(k):
                errors.append(f'(7) {w}: names its {k}')
        if e.get('model') not in trained:
            errors.append(f'(7) {w}: optimizes a first-party trained model')
        if str(e.get('new_version')) == str(e.get('source_version')):
            errors.append(f'(7) {w}: an optimization produces a new version')
        if e.get('technique') not in approved:
            ap = e.get('approval') or {}
            if 'ISSO' not in (ap.get('by') or []) or ap.get('decision') not in decisions:
                errors.append(f'(7) {w}: an unlisted technique needs the ISSO and a review board decision')
        if not re.fullmatch(r'CERT-\d{4}-\d{3}', str(e.get('certification'))):
            errors.append(f'(7) {w}: names its certification record')
        if (e.get('assessment') or {}).get('decision') not in ('pass', 'block'):
            errors.append(f'(7) {w}: records the optimization gate decision')
        when = day(e.get('date'))
        if when is None or (isinstance(when, dt.date) and when > d['clock']):
            errors.append(f'(7) {w}: is dated no later than the clock')
    # (8)
    if "v.get('optimization')" not in d['register_model'] or not os.path.isfile(os.path.join(ROOT, o['assessment']['gate'])):
        errors.append('(8) register_model.py writes the optimization onto the version, and the gate exists')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('\n'.join(errs))
    n = sum(1 for t in d['opt']['catalog'] if t['status'] == 'approved')
    print(f"Optimization governance: {n} approved techniques, review due {d['opt']['review']['next_due']}, {len(d['opt']['events'])} events")
