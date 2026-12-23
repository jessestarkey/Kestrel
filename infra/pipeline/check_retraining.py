"""Check the retraining pipeline register. AI-7.1 to AI-7.3, and AI-9.3.

The rules:
  (1) Every role the design names (orchestrator, runner image, scheduler, registry,
      feature store, and feedback ingestion) has a component, and each component is
      assessed by Xray, ACAS, or its provider's advisories. An Xray component names an
      image in Artifactory, a provider component names a provider in
      tools/inherited/providers.yaml, and components the program did not author are
      listed too.
  (2) The assessment runs monthly, on a fixed day of the month, as the ConMon field sets.
  (3) Only images the program builds are rebuilt, each rebuild names its project, the
      framework packages go to the dependency policy, and escalation comes before the
      deadline.
  (4) The evaluation environment has its own cluster and its own managed identity in the
      workload register, uses only training images, and reaches no production spoke. Its
      partitions are not training datastores, the training identity's grant names none of
      them, the evaluation identity's grant names each of them and no training store, and
      the holdout share and quarterly re-attestation are set.
  (5) The integrity check covers the whole surface the design names, its detections
      exist, and the template runs every script with the suspension.
  (6) The VPMP and the AISP carry the plan text.
  (7) Every format a feedback class sends for a model is validated by a schema written for
      one model version, with a label vocabulary and known field types, and a failing
      record is rejected. The retraining screen runs at each window's close, no looser on
      class shift than the poisoning screen, reuses that screen and its quarantine, and is
      adjudicated with drift detection. AI-7.2.1 and AI-7.2.2.

Run from the repository root: python infra/pipeline/check_retraining.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROLES = {'orchestrator', 'runner-image', 'scheduler', 'registry', 'feature-store', 'feedback-ingestion'}
FIELD_TYPES = {'id', 'version', 'enum', 'label', 'number', 'integer', 'box', 'tensors'}
SURFACE = {'schedule', 'trigger', 'datastore bindings', 'feature-store repository', 'compute', 'identity', 'promotion target'}


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')


def check(reg):
    errors = []
    training = yaml.safe_load(read('infra', 'pipeline', 'training.yaml'))
    providers = yaml.safe_load(read('tools', 'inherited', 'providers.yaml'))['providers']
    workloads = {w['name']: w for w in yaml.safe_load(read('infra', 'identity', 'workloads.yaml'))['identities']}

    # (1)
    a = reg['assessment']
    comps = a['components']
    ids = [c['id'] for c in comps]
    if len(set(ids)) != len(ids):
        errors.append('assessment: component IDs must be unique')
    for role in sorted(ROLES - {c['role'] for c in comps}):
        errors.append(f'assessment: no component fills the {role} role')
    for c in comps:
        if c['scan'] not in ('xray', 'acas', 'provider'):
            errors.append(f"{c['id']}: assessed by {c['scan']}, not xray, acas, or provider")
        if c['scan'] == 'xray' and not str(c.get('image', '')).startswith('artifactory.kestrel.mil/'):
            errors.append(f"{c['id']}: an Xray component names its image in Artifactory")
        if c['scan'] == 'provider' and c.get('provider') not in providers:
            errors.append(f"{c['id']}: names provider {c.get('provider')}, which tools/inherited/providers.yaml does not hold")
        if c['scan'] == 'acas' and not c.get('hosts'):
            errors.append(f"{c['id']}: an ACAS component names its hosts")
    if all(c.get('authored', True) for c in comps):
        errors.append('assessment: list the components the program did not author too')
    # (2)
    if a.get('cadence') != 'Periodic (Monthly)' or not re.fullmatch(r'\d+ \d+ \d+ \* \*', str(a.get('schedule', ''))):
        errors.append('assessment: must run monthly on a fixed day, Periodic (Monthly)')
    # (3)
    p = reg['patching']
    byid = {c['id']: c for c in comps}
    projects = {x['component'] for x in p.get('projects') or []}
    for cid in p['rebuilds']:
        c = byid.get(cid)
        if not c or c['scan'] != 'xray' or not c.get('authored'):
            errors.append(f'patching: {cid} is rebuilt, so it must be an image the program builds')
        if cid not in projects:
            errors.append(f'patching: {cid} names no project whose image pipeline rebuilds it')
    for need in ('torch', 'torchvision'):
        if need not in p['framework_packages']:
            errors.append(f'patching: {need} is a framework package, so its bump goes through the dependency policy')
    if not 0 < float(p['escalate_at']) < 1:
        errors.append('patching: escalate before the deadline, at a share between 0 and 1')
    # (4)
    ev = reg['evaluation']
    env = training['environments']
    acc = training['access']
    if ev['cluster'] == env['cluster']:
        errors.append('evaluation: must run on its own cluster, not the training cluster')
    if ev['identity'] == training['credentials']['identity']:
        errors.append('evaluation: must run as its own identity, not the training identity')
    w = workloads.get(ev['identity'])
    if not w or w['mechanism'] != 'user-assigned-managed-identity' or w['spoke'] != training['network']['spoke']:
        errors.append(f"evaluation: {ev['identity']} must be a user-assigned managed identity in {training['network']['spoke']}")
    if set(ev['images']) - set(env['images']):
        errors.append('evaluation: images must be approved training images')
    if ev['subnet'] != training['network']['subnet'] or ev['min_nodes'] != 0 or ev['max_idle_seconds_before_scale_down'] > env['max_idle_seconds_before_scale_down'] \
            or ev['sharing'] != 'whole-node' or ev['entrypoint'] != env['entrypoint']:
        errors.append('evaluation: must sit in the training subnet, scale to zero as fast, take whole nodes, and run through the training entry point')
    parts = [x['datastore'] for x in ev['partitions']]
    train_stores = set(acc['snapshot_datastores']) | {acc['output_datastore']}
    if set(parts) & train_stores or ev['output_datastore'] in train_stores:
        errors.append('evaluation: its partitions and results must not be training datastores')
    grants = {g['holder']: g['scope'] for g in acc['grants']}
    tscope = grants.get(training['credentials']['identity'], '')
    for d in parts:
        if d in tscope:
            errors.append(f"evaluation: the training identity's grant names {d}")
    escope = grants.get(ev['identity'])
    if escope is None:
        errors.append(f"evaluation: {ev['identity']} has no grant in the training access register")
    else:
        for d in parts + [ev['output_datastore']]:
            if d not in escope:
                errors.append(f"evaluation: {ev['identity']}'s grant must name {d}")
        for d in train_stores:
            if d in escope:
                errors.append(f"evaluation: {ev['identity']}'s grant names the training store {d}")
    if not 0 < float(ev['assignment']['holdout_share']) <= 0.5 or not os.path.isfile(os.path.join(ROOT, ev['assignment']['script'])):
        errors.append('evaluation: the assignment rule needs its script and a holdout share above 0 and at most 0.5')
    if ev['attestation']['cadence'] != 'Periodic (Quarterly)':
        errors.append('evaluation: both halves of the separation are re-attested quarterly')
    # (5)
    it = reg['integrity']
    for s in sorted(SURFACE - set(it['surface'])):
        errors.append(f'integrity: the surface must include {s}')
    if not it.get('at_cycle_start') or not re.fullmatch(r'\d+ \d+ \* \* \d', str(it.get('schedule', ''))):
        errors.append('integrity: runs at every cycle start and weekly between cycles')
    if not os.path.isfile(os.path.join(ROOT, it['detections'])):
        errors.append(f"integrity: {it['detections']} does not exist")
    tpl = read(*reg['template'].split('/'))
    for need in ('retraining_scan.py', 'retraining_patch.py', 'retraining_integrity.py gate', 'retraining_integrity.py compare',
                 'retraining_live.py', 'az ml schedule disable', 'evaluation_gate.py', 'cosign verify-blob'):
        if need not in tpl:
            errors.append(f'template: must run {need}')
    for s in (a['script'], p['script'], it['script']):
        if not os.path.isfile(os.path.join(ROOT, s)):
            errors.append(f'{s}: does not exist')
    # (6)
    if '**AI retraining pipeline, from Phase 3.**' not in read('tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'):
        errors.append('VPMP: Section 1 must carry the retraining pipeline paragraph')
    aisp = read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')
    for h in ('**Retraining pipeline.**', '**Evaluation environment.**', '**Retraining integrity.**'):
        if h not in aisp:
            errors.append(f'AISP: Section 6 must carry {h}')
    # (7)
    errors += check_integrity_screens(reg, tpl, aisp)
    return errors


def check_integrity_screens(reg, tpl, aisp):
    errors = []
    feedback = yaml.safe_load(read('infra', 'pipeline', 'feedback.yaml'))
    poisoning = yaml.safe_load(read('infra', 'catalog', 'poisoning.yaml'))
    cv = reg.get('content_validation') or {}
    if cv.get('on_failure') != 'reject':
        errors.append('content validation: a failing record is rejected, never coerced')
    covered = set()
    for s in cv.get('schemas') or []:
        if not re.fullmatch(r'\d+\.\d+\.\d+', str(s.get('model_version', ''))):
            errors.append(f"content validation: {s['id']} names the one model version it was written for")
        for name, f in (s.get('fields') or {}).items():
            if f.get('type') not in FIELD_TYPES:
                errors.append(f"content validation: {s['id']} field {name} has an unknown type {f.get('type')}")
        types = {f.get('type') for f in (s.get('fields') or {}).values()}
        if 'label' in types and (not s.get('labels') or len(set(s['labels'])) != len(s['labels'])):
            errors.append(f"content validation: {s['id']} needs a label vocabulary without repeats")
        if 'tensors' in types and not s.get('manifest'):
            errors.append(f"content validation: {s['id']} checks tensors against the certified model's manifest")
        if 'model_version' not in (s.get('fields') or {}):
            errors.append(f"content validation: {s['id']} must read each record's model version")
        covered |= {(s['model'], f) for f in s.get('formats') or []}
    for sub in feedback['submitters']:
        for m in sub['models']:
            for f in sub['formats']:
                if (m, f) not in covered:
                    errors.append(f"content validation: {sub['id']} sends {f} for {m}, which no schema validates")
    ps = reg.get('poisoning_screen') or {}
    if ps.get('cadence') != 'Periodic (Event-Driven)' or 'close of each retraining window' not in str(ps.get('runs_on', '')):
        errors.append('retraining screen: runs at the close of each retraining window, Periodic (Event-Driven)')
    if not 0 < float(ps.get('max_psi', 0)) <= 0.5:
        errors.append('retraining screen: max_psi must lie above 0 and at most 0.5')
    if not 0 < float(ps.get('max_class_shift', 1)) <= float(poisoning['screen']['max_class_shift']):
        errors.append("retraining screen: max_class_shift may be no looser than the poisoning screen's")
    if not float(ps.get('label_sigma', 0)) > 0:
        errors.append('retraining screen: label_sigma must be set')
    if ps.get('reuses') != 'infra/catalog/poison_screen.py' or ps.get('quarantine') != 'infra/catalog/poisoning.yaml':
        errors.append("retraining screen: reuses the poisoning screen and holds flagged records in its quarantine")
    if ps.get('adjudicated_with') != 'AI-9.2.2':
        errors.append('retraining screen: adjudicated with the drift finding, AI-9.2.2')
    for s in (cv.get('script'), ps.get('script')):
        if not s or not os.path.isfile(os.path.join(ROOT, s)):
            errors.append(f'{s}: does not exist')
    for need in ('retraining_validate.py', 'retraining_screen.py', 'poison_screen.py mark'):
        if need not in tpl:
            errors.append(f'template: must run {need}')
    if '**Retraining data integrity.**' not in aisp:
        errors.append('AISP: Section 6 must carry **Retraining data integrity.**')
    return errors


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'retraining.yaml')
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    errors = check(reg)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f"{len(reg['assessment']['components'])} retraining components assessed monthly, an evaluation cluster under its own "
          f"identity with {len(reg['evaluation']['partitions'])} partitions, and the fielded pipeline checked against its record")
