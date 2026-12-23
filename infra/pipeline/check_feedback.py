"""Check the feedback channel register. AI-7.4.1 and AI-7.4.2, under AISP Section 6.

The rules:
  (1) Anonymous feedback is refused, and implicit application signals and logging
      pipelines feed no retraining, each decided explicitly.
  (2) Every submitter class names its kind, how it authenticates, its formats, its models,
      and what each record is bound to. A person class names entitlement bundles that
      exist and binds the inference and session. A system class names its identity and
      binds the release record. A device class names a real certificate profile, robust
      aggregation that rejects outlying updates, and onboard training against a copy.
  (3) Each class with an annotation source matches that source, and each annotation
      source that feeds corrections has a class.
  (4) Canary and test traffic is excluded, and the endpoint writes the logging schema's
      feedback class.
  (5) The monitoring thresholds are share-based, the cap equals the poisoning screen's
      submitter share, and each detection uses feedback.yaml's values.
  (6) AISP Section 6 points to the register.

Run from the repository root: python infra/pipeline/check_feedback.py [feedback.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load_all():
    return {'reg': y('infra', 'pipeline', 'feedback.yaml'),
            'sources': {s['id']: s for s in y('infra', 'catalog', 'annotation-sources.yaml')['sources']},
            'poisoning': y('infra', 'catalog', 'poisoning.yaml'),
            'schema': y('infra', 'logging', 'schema.yaml'),
            'profiles': {p['id'] for p in y('infra', 'crypto', 'pki', 'certificate-profiles.yaml')['profiles']},
            'entra': open(os.path.join(ROOT, 'infra', 'identity', 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read(),
            'detections': y('infra', 'splunk', 'detections', 'feedback-channel.yaml')['detections'],
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()}


def check(d):
    reg, errors = d['reg'], []
    # (1)
    if reg.get('anonymous') != 'refused' or reg.get('application_signals') != 'none' or reg.get('logging_pipelines') != 'none':
        errors.append('(1) anonymous feedback is refused, and application signals and logging pipelines feed no retraining')
    # (2)
    bundles = set(re.findall(r'^\s+([\w-]+)\s*=\s*\[', d['entra'].split('sso_bundle_groups', 1)[-1].split('}', 1)[0], re.M))
    for s in reg.get('submitters') or []:
        sid = s.get('id')
        if s.get('kind') not in ('person', 'system', 'device') or not s.get('authenticated_by') or not s.get('formats') or not s.get('models') or not s.get('binds'):
            errors.append(f'(2) {sid}: names its kind, authentication, formats, models, and bindings')
            continue
        if s['kind'] == 'person' and (not s.get('bundles') or set(s['bundles']) - bundles or not {'inference_id', 'session_id'} <= set(s['binds'])):
            errors.append(f'(2) {sid}: a person class names existing bundles and binds the inference and the session')
        if s['kind'] == 'system' and (not s.get('identity') or 'release_record' not in s['binds']):
            errors.append(f'(2) {sid}: a system class names its identity and binds the release record')
        if s['kind'] == 'device':
            agg = s.get('aggregation') or {}
            if s.get('certificate_profile') not in d['profiles']:
                errors.append(f'(2) {sid}: names a certificate profile the PKI does not issue')
            if agg.get('strategy') not in ('FedTrimmedAvg', 'FedMedian', 'Krum', 'Bulyan') or not agg.get('reject_norm_above'):
                errors.append(f'(2) {sid}: aggregation is robust and rejects outlying updates')
            if 'copy' not in str(s.get('onboard')):
                errors.append(f'(2) {sid}: onboard training runs against a copy of the certified model')
            for c in s.get('clients') or []:
                if not c.get('tail_number') or not c.get('certificate'):
                    errors.append(f'(2) {sid}: each client names its tail number and certificate')
    # (3)
    classes = {s.get('source'): s for s in reg.get('submitters') or [] if s.get('source')}
    for src, s in classes.items():
        a = d['sources'].get(src)
        if not a:
            errors.append(f"(3) {s['id']}: names annotation source {src}, which does not exist")
    for src, a in d['sources'].items():
        if a.get('feed') in ('analyst-reports', 'il6-releases') and src not in classes:
            errors.append(f'(3) annotation source {src} sends corrections but has no submitter class')
    # (4)
    if not {'canary', 'kestrel-ai-test'} <= set(reg.get('excluded_traffic') or []):
        errors.append('(4) canary and test traffic is excluded')
    if (reg.get('endpoint') or {}).get('log_class') not in d['schema']['classes']:
        errors.append('(4) the endpoint writes a class the logging schema defines')
    # (5)
    m = reg.get('monitoring') or {}
    if m.get('cap') != d['poisoning']['screen']['max_submitter_share']:
        errors.append('(5) the submitter cap must equal the poisoning screen\'s max_submitter_share')
    sh, co, bu = m.get('submitter_share') or {}, m.get('cohort') or {}, m.get('burst') or {}
    if not 0 < (sh.get('alert_at') or 0) < m.get('cap', 0) or not 0 < (co.get('alert_at') or 0) < 1:
        errors.append('(5) the share alerts fire below the cap')
    dets = {x['name']: x['search'] + ' ' + x['earliest'] for x in d['detections']}
    want = {
        'Burst of feedback submissions for one model': [f"count >= {bu.get('min_count')}", f"mean + {bu.get('sigma')} * sd", f"-{m.get('baseline_days')}d"],
        'One submitter holds a large share of a model\'s retraining window': [f"share >= {sh.get('alert_at'):.2f}", f"window >= {sh.get('min_window')}", f"-{m.get('window_days')}d"],
        'New submitters together hold a large share of a retraining window': [f"share >= {co.get('alert_at'):.2f}", f"window >= {co.get('min_window')}", f"-{co.get('new_days')}d", f"-{m.get('window_days')}d"],
    }
    for name, parts in want.items():
        if name not in dets:
            errors.append(f'(5) missing the detection: {name}')
            continue
        for p in parts:
            if p not in dets[name]:
                errors.append(f'(5) {name}: does not use {p} from feedback.yaml')
    for x in d['detections']:
        if 'class=feedback' not in x['search'] or 'sourcetype="kestrel:app"' not in x['search']:
            errors.append(f"(5) {x['name']}: reads the feedback records on the applications source")
    # (6)
    sec6 = d['aisp'].split('## 6.', 1)[1].split('\n## ', 1)[0]
    if 'infra/pipeline/feedback.yaml' not in sec6:
        errors.append('(6) AISP Section 6 does not point to infra/pipeline/feedback.yaml')
    return errors


if __name__ == '__main__':
    d = load_all()
    if len(sys.argv) > 1:
        d['reg'] = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errs = check(d)
    if errs:
        sys.exit('Feedback channel check failed:\n  ' + '\n  '.join(errs))
    print(f"{len(d['reg']['submitters'])} feedback submitter classes, no anonymous feedback, and {len(d['detections'])} channel detections")
