"""Check the model monitoring registers. AI-9.2.1, AI-9.2.2, AI-9.5.1, AI-9.5.2, AI-9.7.1,
and AI-9.7.2, under AISP Section 7.

The rules:
  (1) Input drift covers every first-party model and every current language model use
      case. Each entry names its kind, its embedder for unstructured inputs, its features
      for structured inputs, where its summaries come from, and its seasons by month.
  (2) The reference changes only with a certified version or a declared season, summaries
      are kept rather than raw inputs, and the thresholds are within range.
  (3) Investigation has exactly the three dispositions, names an adjudicator, and is joint
      with the feedback channel for every model the feedback register retrains. Each
      finding is complete, and none is cleared by recomputing the reference.
  (4) Canaries cover every target drift watches, each with known-answer and must-refuse
      canaries where it is a use case and known-answer and marker canaries where it is a
      model. The language model suite holds every use case canary, with behavioral
      assertions, and no other.
  (5) Canary traffic has its own identity and tag, which the drift and feedback registers
      both exclude. Repeated failure acts, must-refuse and marker canaries roll back, the
      kill switch is tripped when no rollback target exists, and the trigger uses GitLab's
      pipeline trigger API with the job's own token, so no trigger token is stored.
  (6) Model retention gives every first-party model family a window and keeps at least
      one rollback version.
  (7) The template runs each job, the KEPT_JOBS list keeps their events, and a detection
      raises each.
  (8) AISP Section 7 points to the registers.

Run from the repository root: python infra/model-monitoring/check.py
"""
import os, re, sys
import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools', 'ai'))
import kill_switch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    return {'drift': y('infra', 'model-monitoring', 'input-drift.yaml'), 'canaries': y('infra', 'model-monitoring', 'canaries.yaml'),
            'llm': y('infra', 'model-monitoring', 'canary', 'llm.yaml'), 'records': y('infra', 'inventory', 'applications.yaml')['models'],
            'inv': y('tools', 'ai', 'use-cases.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'feedback': y('infra', 'pipeline', 'feedback.yaml'), 'repos': y('infra', 'artifactory', 'repositories.yaml'),
            'template': text('infra', 'pipeline', 'templates', 'model-monitoring.gitlab-ci.yml'),
            'hygiene_template': text('infra', 'pipeline', 'templates', 'registry-hygiene.gitlab-ci.yml'),
            'render': text('infra', 'splunk', 'render.py'),
            'detections': y('infra', 'splunk', 'detections', 'model-monitoring.yaml')['detections'],
            'aisp': text('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')}


def llm_use_cases(d):
    return {u['id'] for u in d['inv']['use_cases'] if u.get('status') != 'retired'
            and any(d['rob']['models'].get(m, {}).get('origin') in ('managed', 'fine-tuned') for m in u.get('models') or [])
            and 'foundation' in (u.get('models') or [])}


def check(d):
    errors, dr, ca = [], d['drift'], d['canaries']
    first_party = {m for m, r in d['records'].items() if r.get('origin') == 'first-party' and r.get('lifecycle') != 'retired'}
    want = first_party | llm_use_cases(d)
    models = dr.get('models') or {}
    # (1)
    for t in sorted(want - set(models)):
        errors.append(f'(1) {t}: is not watched for input drift')
    for t, m in models.items():
        if t not in want:
            errors.append(f'(1) {t}: is neither a first-party model nor a current language model use case')
        if m.get('kind') not in ('structured', 'unstructured', 'both') or not m.get('collected'):
            errors.append(f'(1) {t}: names its kind and where its summaries come from')
        if m.get('kind') in ('unstructured', 'both') and not m.get('embedder'):
            errors.append(f'(1) {t}: unstructured inputs need an embedder')
        if m.get('kind') in ('structured', 'both') and not m.get('features'):
            errors.append(f'(1) {t}: structured inputs need features')
        for s in m.get('seasons') or []:
            if not s.get('name') or not s.get('months') or not set(s['months']) <= set(range(1, 13)):
                errors.append(f'(1) {t}: each declared season names its months')
    # (2)
    ref, df = dr.get('reference') or {}, dr.get('defaults') or {}
    if set(ref.get('changes_only_with') or []) != {'a new certified version', 'a seasonal reference declared in advance'} or 'never raw inputs' not in str(ref.get('retention')):
        errors.append('(2) the reference changes only with a certified version or a declared season, from summaries, never raw inputs')
    if not 0 < (df.get('feature_threshold') or 0) < 1 or not 0 < (df.get('component_share') or 0) <= 1 or (df.get('min_samples') or 0) < 100 or not df.get('window_days'):
        errors.append('(2) the drift thresholds, sample minimum, and window are within range')
    # (3)
    inv_ = dr.get('investigation') or {}
    if set(inv_.get('dispositions') or {}) != {'environment-shift', 'pipeline-fault', 'manipulation'} or not inv_.get('adjudicator'):
        errors.append('(3) investigation separates environment shift, pipeline fault, and manipulation, with an adjudicator')
    if 'IRP' not in str((inv_.get('dispositions') or {}).get('manipulation')):
        errors.append('(3) manipulation is an incident under the IRP')
    fb_models = {m for s in d['feedback']['submitters'] for m in s.get('models') or []}
    if fb_models and inv_.get('joint_with_feedback') != 'AI-7.4.2':
        errors.append('(3) models retrained from feedback are adjudicated with the feedback channel')
    for f in inv_.get('findings') or []:
        if f.get('model') not in models or not f.get('version') or not f.get('opened'):
            errors.append(f"(3) {f.get('id')}: names its model, version, and date")
        if f.get('disposition') and (f['disposition'] not in (inv_.get('dispositions') or {}) or not f.get('by') or not f.get('action')):
            errors.append(f"(3) {f.get('id')}: a disposition is one of the three, with who decided it and the action")
        if 'reference' in str(f.get('action')).lower() and 'recomput' in str(f.get('action')).lower():
            errors.append(f"(3) {f.get('id')}: a finding is never cleared by recomputing the reference")
    # (4)
    targets = {t['id']: t for t in ca.get('targets') or []}
    for t in sorted(set(models) - set(targets)):
        errors.append(f'(4) {t}: has no canaries')
    for tid, t in targets.items():
        kinds = {c['kind'] for c in t.get('canaries') or []}
        need = {'known-answer', 'must-refuse'} if t.get('kind') == 'use-case' else {'known-answer', 'marker'}
        if need - kinds:
            errors.append(f"(4) {tid}: needs {', '.join(sorted(need - kinds))} canaries")
        if not t.get('path') or not (t.get('rollback') or {}).get('project'):
            errors.append(f'(4) {tid}: names its production path and the project its rollback runs in')
    llm_ids = {c['id'] for t in targets.values() if t.get('kind') == 'use-case' for c in t['canaries']}
    tests = {(x.get('metadata') or {}).get('canary'): x for x in (d['llm'] or {}).get('tests') or []}
    if set(tests) != llm_ids:
        errors.append(f'(4) the language model suite must hold exactly the use case canaries, {sorted(llm_ids ^ set(tests))} differ')
    for cid, x in tests.items():
        if 'equals' in {a.get('type') for a in x.get('assert') or []}:
            errors.append(f'(4) {cid}: asserts behavior, not one exact answer')
        if any('traffic' not in str((p.get('config') or {}).get('headers')) for p in d['llm'].get('providers') or []):
            errors.append('(4) every language model canary carries the canary tag')
            break
    # (5)
    ident, tag = ca.get('identity'), ca.get('traffic_tag')
    for name, reg in (('input drift', dr), ('feedback', d['feedback'])):
        if not {ident, tag} <= set(reg.get('excluded_traffic') or []):
            errors.append(f'(5) the {name} register must exclude the canary identity and tag')
    fl = ca.get('failure') or {}
    acts = fl.get('actions') or {}
    if (fl.get('repeat') or 0) < 2 or acts.get('must-refuse') != 'rollback' or acts.get('marker') != 'rollback' or acts.get('known-answer') != 'retraining-review':
        errors.append('(5) repeated failure acts: must-refuse and marker canaries roll back, and known-answer canaries open a retraining review')
    if 'no rollback target' not in (fl.get('kill_when') or []) or 'trigger/pipeline' not in str((fl.get('trigger') or {}).get('api')) or (fl.get('trigger') or {}).get('token') != 'CI_JOB_TOKEN':
        errors.append('(5) the kill switch is tripped with no rollback target, through the pipeline trigger API with the job token')
    kl = fl.get('kill') or {}
    if kl.get('tool') != 'tools/ai/kill_switch.py' or kl.get('identity') != ident or kl.get('no_switch') != 'alert':
        errors.append('(5) a kill sets the target switch through tools/ai/kill_switch.py under the canary identity, and a target with no switch alerts')
    names = kill_switch.allowed(kill_switch.load()[0])
    for t in ca.get('targets') or []:
        sw = t.get('switch')
        if sw and sw.get('value') not in names.get(sw.get('name'), ()):
            errors.append(f"(5) {t.get('id')}: switch {sw.get('name')} {sw.get('value')} is not one kill-switch.yaml defines")
        if sw is None and str(t.get('path', '')).find('AI gateway') >= 0:
            errors.append(f"(5) {t.get('id')}: a target behind the AI gateway needs a switch")
    # (6)
    mr = d['repos'].get('model_retention') or {}
    for m in sorted(first_party - set(mr.get('families') or {})):
        errors.append(f'(6) {m}: has no model retention window')
    if (mr.get('rollback_depth') or 0) < 1 or mr.get('repository') != (d['repos'].get('models') or {}).get('local'):
        errors.append('(6) model retention keeps a rollback version and applies to the model registry')
    # (7)
    jobs = {'input-drift': d['template'], 'canary': d['template'], 'model-registry-hygiene': d['hygiene_template']}
    kept = re.search(r'^KEPT_JOBS = \[(.*)\]$', d['render'], re.M)
    kept = set(re.findall(r"'([^']+)'", kept.group(1))) if kept else set()
    dets = ' '.join(x['search'] for x in d['detections'])
    for j, tpl in jobs.items():
        if f'\n{j}:' not in tpl:
            errors.append(f'(7) the template has no {j} job')
        if j not in kept:
            errors.append(f'(7) KEPT_JOBS does not keep {j}')
        if f'build_name="{j}"' not in dets:
            errors.append(f'(7) no detection raises a failed {j} job')
    # (8)
    sec7 = d['aisp'].split('## 7.', 1)[1].split('\n## ', 1)[0]
    for need in ('infra/model-monitoring/input-drift.yaml', 'infra/model-monitoring/canaries.yaml', 'infra/artifactory/repositories.yaml'):
        if need not in sec7:
            errors.append(f'(8) AISP Section 7 does not point to {need}')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('Model monitoring check failed:\n  ' + '\n  '.join(errs))
    print(f"{len(d['drift']['models'])} drift targets, {len(d['canaries']['targets'])} canary targets with "
          f"{sum(len(t['canaries']) for t in d['canaries']['targets'])} canaries, and {len(d['repos']['model_retention']['families'])} retention families")
