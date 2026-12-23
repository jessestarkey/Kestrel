"""Check output drift monitoring. AI-9.1.1 to AI-9.1.3, under AISP Section 7.

The rules:
  (1) Output drift watches exactly the targets input drift watches: every first-party
      model and every current language model use case. Each names its metrics, its
      segments, where its summaries come from, and where its ground truth returns.
  (2) A first-party model's limits are its model card's, and a use case's are set here.
      Every metric it watches has an alert and a critical limit, the critical one further
      out, and alerts need at least two windows in a row.
  (3) The reference is the certified version's, kept as summaries and never outputs, and
      changes only with a new certified version. The canary identity and tag are excluded.
  (4) An alert opens a retraining cycle and a critical level also trips the kill switch,
      through tools/ai/kill_switch.py with the canary register's switches and the job's
      own token. Each first-party model's retraining project is a training repository that
      trains it, and each use case's is its canary rollback project. The kill-switch
      register names this monitor as a trigger. Drift coinciding with an attack routes to a
      runbook the IRP holds, and each finding it correlates with is a defined detection.
  (5) The template runs the output-drift job, KEPT_JOBS keeps its events, a detection
      raises a failed run, and the logging schema defines the record each window writes.
  (6) The dashboard exists with the register's id, is limited to its readers' role, and
      keys its trends to the serving version.
  (7) AISP Section 7 points to the register.

Run from the repository root: python infra/model-monitoring/check_output_drift.py
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DISTANCE_OUT = {'recall_floor'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    dets = [d for p in sorted(glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml')))
            for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']]
    return {'reg': y('infra', 'model-monitoring', 'output-drift.yaml'), 'input': y('infra', 'model-monitoring', 'input-drift.yaml'),
            'cards': y('tools', 'ai', 'model-cards.yaml'), 'canaries': y('infra', 'model-monitoring', 'canaries.yaml'),
            'training': y('infra', 'pipeline', 'training.yaml'), 'ks': y('tools', 'ai', 'kill-switch.yaml'),
            'runbooks': y('infra', 'response', 'runbooks.yaml')['runbooks'], 'schema': y('infra', 'logging', 'schema.yaml'),
            'dashboard': y('infra', 'splunk', 'dashboards', 'model-health.yaml'), 'detections': dets,
            'template': text('infra', 'pipeline', 'templates', 'model-monitoring.gitlab-ci.yml'),
            'render': text('infra', 'splunk', 'render.py'), 'aisp': text('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')}


def check(d):
    errors, reg = [], d['reg']
    models = reg.get('models') or {}
    # (1)
    want = set(d['input']['models'])
    for t in sorted(want ^ set(models)):
        errors.append(f'(1) {t}: input drift and output drift must watch the same targets')
    for t, m in models.items():
        if not m.get('metrics') or not m.get('segments') or not m.get('collected') or not m.get('ground_truth'):
            errors.append(f'(1) {t}: names its metrics, segments, summaries, and ground truth')
    # (2)
    cards = d['cards']['cards']
    for t, m in models.items():
        if m.get('limits_from') == 'card':
            lim = (cards.get(t) or {}).get('drift_limits')
            if not lim:
                errors.append(f'(2) {t}: a first-party model takes its limits from its model card, which sets none')
                continue
        elif m.get('limits_from') == 'here' and t not in cards:
            lim = m.get('limits') or {}
        else:
            errors.append(f'(2) {t}: a first-party model takes its limits from its card, and a use case sets them here')
            continue
        for metric in m.get('metrics') or []:
            v = lim.get(metric) or {}
            a, c = v.get('alert'), v.get('critical')
            if not isinstance(a, (int, float)) or not isinstance(c, (int, float)) or (c >= a if metric in DISTANCE_OUT else c <= a):
                errors.append(f'(2) {t}: {metric} needs an alert and a critical limit, the critical one further out')
        if (lim.get('persistence_windows') or 0) < 2:
            errors.append(f'(2) {t}: an alert needs at least two windows in a row')
    # (3)
    ref = reg.get('reference') or {}
    if ref.get('changes_only_with') != ['a new certified version'] or 'never outputs' not in str(ref.get('retention')) or 'certified artifact' not in str(ref.get('stored_as')):
        errors.append('(3) the reference is the certified version\'s, from summaries, and changes only with a new certified version')
    if not {d['canaries'].get('identity'), d['canaries'].get('traffic_tag')} <= set(reg.get('excluded_traffic') or []):
        errors.append('(3) output drift excludes the canary identity and tag')
    # (4)
    acts = reg.get('actions') or {}
    if 'open-retraining' not in (acts.get('alert') or []) or not {'open-retraining', 'kill-switch'} <= set(acts.get('critical') or []):
        errors.append('(4) an alert opens a retraining cycle, and a critical level also trips the kill switch')
    rt = acts.get('retraining') or {}
    if rt.get('token') != 'CI_JOB_TOKEN' or 'trigger/pipeline' not in str(rt.get('api')):
        errors.append('(4) retraining starts through the pipeline trigger API with the job token')
    repos = {r['project']: r for r in d['training']['repositories']}
    rollbacks = {t['id']: (t.get('rollback') or {}).get('project') for t in d['canaries']['targets']}
    for t, m in models.items():
        proj = (rt.get('projects') or {}).get(t)
        if m.get('limits_from') == 'card' and t not in (repos.get(proj) or {}).get('models', []):
            errors.append(f'(4) {t}: its retraining project {proj} is not a training repository that trains it')
        if m.get('limits_from') == 'here' and proj != rollbacks.get(t):
            errors.append(f'(4) {t}: its retraining project {proj} is not its canary rollback project')
    kl = acts.get('kill') or {}
    if kl.get('tool') != 'tools/ai/kill_switch.py' or kl.get('switches_from') != 'infra/model-monitoring/canaries.yaml' or kl.get('identity') != d['canaries'].get('identity'):
        errors.append('(4) a kill goes through tools/ai/kill_switch.py, with the canary register\'s switches and identity')
    if not any(tr.get('monitor') == 'AI-9.1.1' for tr in d['ks']['switches'].get('monitor_triggers') or []):
        errors.append('(4) the kill-switch register does not name the output drift monitor as a trigger')
    sr = acts.get('security_route') or {}
    names = {x['name'] for x in d['detections']}
    if sr.get('runbook') not in {r['id'] for r in d['runbooks']}:
        errors.append(f"(4) drift with an attack routes to {sr.get('runbook')}, which is not a runbook")
    for w in sr.get('with') or []:
        if not any(n == w or n.startswith(w) for n in names):
            errors.append(f'(4) drift is correlated with "{w}", which no detection raises')
    # (5)
    if '\noutput-drift:' not in d['template'] or 'output_drift.py decide' not in d['template']:
        errors.append('(5) the template has no output-drift job running output_drift.py')
    kept = re.search(r'^KEPT_JOBS = \[(.*)\]$', d['render'], re.M)
    if not kept or "'output-drift'" not in kept.group(1):
        errors.append('(5) KEPT_JOBS does not keep output-drift')
    if not any('build_name="output-drift"' in x['search'] for x in d['detections']):
        errors.append('(5) no detection raises a failed output-drift job')
    rec = (reg.get('dashboard') or {}).get('record') or {}
    if rec.get('action') not in ((d['schema'].get('classes') or {}).get(rec.get('class')) or {}).get('actions', []):
        errors.append('(5) the logging schema does not define the record each window writes')
    # (6)
    db, dr = d['dashboard'], reg.get('dashboard') or {}
    if db.get('id') != dr.get('id') or dr.get('role') not in (db.get('readers') or []) or set(db.get('readers') or []) - {'admin', dr.get('role')}:
        errors.append('(6) the model health dashboard carries the register\'s id and only its readers\' role')
    first = db['rows'][0][0]['search'] if db.get('rows') else ''
    if 'object' not in first or 'model' not in first:
        errors.append('(6) the drift trend is keyed to the model and its serving version')
    # (7)
    sec7 = d['aisp'].split('## 7.', 1)[1].split('\n## ', 1)[0]
    if 'infra/model-monitoring/output-drift.yaml' not in sec7:
        errors.append('(7) AISP Section 7 does not point to infra/model-monitoring/output-drift.yaml')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('Output drift check failed:\n  ' + '\n  '.join(errs))
    print(f"Output drift: {len(d['reg']['models'])} targets with limits, a retraining trigger, and a kill switch path, "
          f"on the {d['dashboard']['label']} dashboard")
