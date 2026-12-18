"""Check the training pipeline against its register. AI-4.4 to AI-4.6, AI-4.8, AI-4.9, AI-4.12, AI-4.15, and AI-4.19.

The rules:
  (1) Every repository is the ML Team's, and the template's usage includes each shared
      template the register relies on, so training code uses the same scanners.
  (2) The template exports notebooks before SAST, runs the job gate on every definition,
      and skips the same paths as the shared SAST and IaC templates.
  (3) The training rules file and ruleset are current, carry every strict rule, and turn
      none of them off. Each tuning entry has its reason, approver, and review date.
  (4) Each ML secret rule exists in the program's Gitleaks rules with a sample, and every
      sweep finding has a verdict, with a real credential rotated.
  (5) The pin clock repeats VPMP Section 1's table for AI training dependencies, over
      the tiers the VPMP's tiering uses.
  (6) Every plan rule appears in training.rego and its tests, the admission rule's
      namespaces match, AISP Section 6 lists every rule, and each deviation expires
      within 180 days of approval.
  (7) Every fuzz target's loader is a registered repository, and every finding has a
      reproducer, an owner, and the due date its priority sets.
  (8) The template signs definitions with the registered key, verifies before it submits,
      allows only the registered overrides, and the drift job's failures are kept and
      raised in Splunk.
  (9) The AI-BOM job generates from the run and attests to the model by digest.
  (10) The training identity is in the workload register as a managed identity, and no
       training job or the template holds a vault secret the register does not list.

Run from the repository root: python infra/pipeline/check_training.py [training.yaml] [findings.yaml]
"""
import datetime as dt, os, re, subprocess, sys, tomllib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
SHARED = ['sast', 'iac-scanning', 'dependency-review', 'container-scanning', 'image-signing', 'sbom', 'policy-gate']
PRIORITY_ORDER = ['critical', 'high', 'moderate', 'low']


def read(*parts):
    return open(os.path.join(ROOT, *parts), encoding='utf-8').read().replace('\r\n', '\n')


def check(reg, findings):
    errors = []
    tpl = read(*reg['template'].split('/'))

    # (1) Repositories and the shared templates.
    for r in reg['repositories']:
        if r.get('owner') != 'ML Team' or not r.get('holds'):
            errors.append(f"{r['project']}: must be the ML Team's, and say what it holds")
    for t in SHARED:
        if f'{t}.gitlab-ci.yml' not in tpl.split('variables:')[0]:
            errors.append(f'template: its usage must include {t}.gitlab-ci.yml')
        if not os.path.exists(os.path.join(HERE, 'templates', f'{t}.gitlab-ci.yml')):
            errors.append(f'{t}.gitlab-ci.yml: the register relies on it, but it does not exist')

    # (2) Scanned set.
    s = reg['scanned_set']
    for need in (f"python3 {s['export']} . \"$NOTEBOOK_EXPORT_DIR\"", f"python3 {s['gate']} . \"$job\" \"$SAST_EXCLUDED_PATHS\"",
                 f"NOTEBOOK_EXPORT_DIR: {s['notebook_export_dir']}", f"TRAINING_DEFINITIONS: {s['definitions_dir']}", 'stage: .pre'):
        if need not in tpl:
            errors.append(f'template: must contain {need}')
    iac_tpl = read('infra', 'pipeline', 'templates', 'iac-scanning.gitlab-ci.yml')
    if f'SAST_EXCLUDED_PATHS: "{s["sast_excluded_paths"]}"' not in iac_tpl:
        errors.append('the scanned set must skip the same paths as the shared scanning templates')
    for p in (s['export'], s['gate']):
        if not os.path.exists(os.path.join(ROOT, p)):
            errors.append(f'{p}: missing')

    # (3) SAST rules.
    sast = reg['sast']
    built = subprocess.run([sys.executable, os.path.join(INFRA, 'gitlab', 'training', 'build.py'), '--check'], capture_output=True, text=True)
    if built.returncode:
        errors.append('the training rules or ruleset are out of date with their sources')
    rules = yaml.safe_load(read(*sast['rules'].split('/')))['rules']
    ids = {r['id'] for r in rules}
    ml = {r['id'] for r in yaml.safe_load(read('infra', 'gitlab', 'semgrep', 'ml-training.yml'))['rules']}
    for rid in sorted(set(sast['strict_rules']) - ids):
        errors.append(f'{rid}: a strict rule the training rules file lacks')
    for rid in sorted(ml - set(sast['strict_rules'])):
        errors.append(f'{rid}: every training rule must be strict')
    for r in rules:
        if r['id'] in sast['strict_rules'] and r.get('severity') != 'ERROR':
            errors.append(f"{r['id']}: a strict rule must be ERROR, so the approval policy holds the merge")
    ruleset = tomllib.loads(read(*sast['ruleset'].split('/')))
    for analyzer, body in ruleset.items():
        for p in body.get('passthrough', []):
            if p.get('value') != '.gitlab/kestrel-training-rules.yml':
                errors.append(f'{analyzer}: the training ruleset must pass the training rules file')
        for r in body.get('ruleset', []):
            if r.get('disable') and r['identifier']['value'] in sast['strict_rules']:
                errors.append(f"{r['identifier']['value']}: a strict rule turned off")
    tuning = sast['tuning']
    if tuning.get('review_cycle') != 'Periodic (Quarterly)':
        errors.append('the training ruleset tuning is reviewed each quarter')
    for e in (tuning.get('disabled_rules') or []) + (tuning.get('accepted_findings') or []):
        if e.get('rule') in sast['strict_rules']:
            errors.append(f"{e.get('rule')}: a strict rule cannot be tuned out")
        if not e.get('reason') or not e.get('approved_by') or not isinstance(e.get('review_by'), dt.date):
            errors.append(f"{e.get('rule')}: a tuning entry needs its reason, approver, and review date")

    # (4) Secret detection.
    leaks = tomllib.loads(read('infra', 'gitlab', 'secret-detection', 'gitleaks.toml'))
    settings = yaml.safe_load(read('infra', 'gitlab', 'secret-detection', 'settings.yaml'))
    leak_ids = {r['id'] for r in leaks.get('rules', [])}
    for rid in reg['secret_detection']['ml_rules']:
        if rid not in leak_ids or rid not in settings.get('samples', {}):
            errors.append(f'{rid}: an ML secret rule needs its Gitleaks rule and a sample')
    for sw in reg['secret_detection']['sweeps']:
        if not sw.get('tool') or sw.get('notebooks_scanned') is not True:
            errors.append(f"{sw['repository']}: a sweep names its tool and covers notebooks")
        for f in sw.get('findings') or []:
            if f.get('verdict') not in ('false-positive', 'real'):
                errors.append(f"{sw['repository']}: finding {f.get('rule')} has no verdict")
            if f.get('verdict') == 'real' and f.get('file') not in [x.get('file') for x in sw.get('rotated') or []]:
                errors.append(f"{sw['repository']}: a real credential in {f.get('file')} must be rotated first")

    # (5) The pin clock against the VPMP.
    vpmp = read('tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md')
    table = vpmp.split('**AI training dependencies, from Phase 2.**')[1].split('\n\n', 2)[1]
    rows = {}
    for row in table.splitlines()[2:]:
        cells = [c.strip() for c in row.strip('|').split('|')]
        for tier in re.findall(r'`([\w-]+)`', cells[0]):
            rows[tier] = cells[1]
    clock = reg['pin_clock']
    tiers = list(yaml.safe_load(read('infra', 'vpmp', 'tiers.yaml'))['tiers'])
    if set(clock) != set(tiers) or set(rows) != set(tiers):
        errors.append('the pin clock, the VPMP table, and the VPMP tiers must name the same tiers')
    for tier, rule in clock.items():
        text = rows.get(tier, '')
        if rule.get('stop_new_runs'):
            if 'No new training run' not in text:
                errors.append(f'{tier}: the clock stops new runs, but the VPMP does not')
        elif not re.search(rf"\b{rule.get('days')} days\b", text) or (rule.get('until_refresh') and 'refresh' not in text):
            errors.append(f'{tier}: the clock allows {rule.get("days")} days, which differs from the VPMP')

    # (6) The training platform baseline.
    iac = reg['iac']
    rego = read(*iac['plan_rules'].split('/'))
    tests = read('infra', 'policy', 'opa', 'training_test.rego')
    aisp = read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')
    section6 = aisp.split('## 6. Training Infrastructure Configuration')[1].split('\n## ')[0]
    for r in iac['rules']:
        if r['enforced_by'] == 'plan' and (f'"{r["id"]} ' not in rego or f'"{r["id"]}"' not in tests):
            errors.append(f"{r['id']}: a plan rule needs its deny in training.rego and a test")
        if f"`{r['id']}`" not in section6:
            errors.append(f"{r['id']}: AISP Section 6 must list it")
    constraint = yaml.safe_load(read('infra', 'kubernetes', 'admission', 'policies', 'constraints', 'accelerator-scope.yaml'))
    if constraint['spec']['parameters']['namespaces'] != iac['accelerator_namespaces']:
        errors.append('the accelerator admission rule must allow exactly the register\'s namespaces')
    if 'conftest test plan.json --policy infra/policy/opa' not in read('infra', 'pipeline', 'templates', 'policy-gate.gitlab-ci.yml'):
        errors.append('the policy gate must run the plan rules')
    known = {r['id'] for r in iac['rules']}
    for d in iac.get('deviations') or []:
        try:
            ok = (dt.date.fromisoformat(str(d['expires'])) - dt.date.fromisoformat(str(d['approved']))).days <= 180
        except (KeyError, ValueError):
            ok = False
        if d.get('rule') not in known or not d.get('reason') or not d.get('compensating') or not d.get('approved_by') or not ok:
            errors.append(f"deviation {d.get('rule')}: needs a known rule, a reason, compensating measures, an approver, and an expiry within 180 days")

    # (7) Fuzzing.
    fz = reg['fuzz']
    projects = {r['project'] for r in reg['repositories']}
    targets = {t['id'] for t in fz['targets']}
    for t in fz['targets']:
        if t.get('loader') not in projects or not t.get('engine') or not t.get('input'):
            errors.append(f"{t['id']}: needs its input, a registered loader repository, and an engine")
    if list(fz['triage']) != PRIORITY_ORDER or any(not v.get('days') for v in fz['triage'].values()):
        errors.append('the triage table gives each priority, highest first, its days to a fix')
    for f in findings.get('findings') or []:
        fid = f.get('id', '?')
        if f.get('target') not in targets or f.get('kind') not in ('crash', 'hang', 'sanitizer'):
            errors.append(f'{fid}: needs a known target and a kind')
        if not re.fullmatch(r'[0-9a-f]{64}', str(f.get('reproducer', ''))):
            errors.append(f'{fid}: needs its reproducing input by digest')
        if not f.get('exploitability') or not f.get('owner') or f.get('priority') not in fz['triage']:
            errors.append(f'{fid}: needs an exploitability judgment, an owner, and a priority')
            continue
        want = 'low' if f['kind'] == 'hang' else ('moderate' if not f.get('approved_source_reachable') else None)
        if want and f['priority'] != want:
            errors.append(f"{fid}: priority {f['priority']}, but the triage table gives {want}")
        if f['priority'] in ('critical', 'high') and not f.get('approved_source_reachable'):
            errors.append(f'{fid}: critical and high are for inputs an approved source could deliver')
        try:
            days = (dt.date.fromisoformat(str(f['due'])) - dt.date.fromisoformat(str(f['found']))).days
        except (KeyError, ValueError):
            days = None
        if days is None or days > fz['triage'][f['priority']]['days']:
            errors.append(f'{fid}: its due date must fall within {fz["triage"][f["priority"]]["days"]} days of its finding')
        if f.get('status') == 'closed' and not (f.get('disposition') or {}).get('local_mitigation'):
            errors.append(f'{fid}: closes with its local mitigation recorded')

    # (8) Signed definitions.
    dfn = reg['definitions']
    signing = read('infra', 'pipeline', 'templates', 'image-signing.gitlab-ci.yml')
    if f"/{dfn['signing_key']}" not in signing or '"$DEVTEST_SIGNING_KEY"' not in tpl:
        errors.append('definitions must be signed with the registered dev/test key')
    if not os.path.exists(os.path.join(ROOT, dfn['public_key'])) or f"--key {dfn['public_key']}" not in tpl:
        errors.append('the submit job must verify against the registered public key')
    if f"TRAINING_OVERRIDES: {','.join(dfn['allowed_overrides'])}" not in tpl:
        errors.append('the template\'s allowed overrides must match the register')
    order = [tpl.find(x) for x in ('cosign verify-blob', 'training_definition.py verify', 'training_definition.py overrides', 'training_pins.py', 'az ml job create')]
    if -1 in order or order != sorted(order):
        errors.append('the submit job must verify the signature, the definitions, the overrides, and the pins, in that order, before it submits')
    if 'tags.kestrel.definition_sha384=$DIGEST' not in tpl:
        errors.append('every submitted job must carry its definition digest')
    render = read('infra', 'splunk', 'render.py')
    kept = re.search(r"KEPT_JOBS = \[(.*?)\]", render).group(1)
    det = yaml.safe_load(read(*dfn['detections'].split('/')))['detections']
    if "'training-drift'" not in kept or not any('build_name="training-drift"' in d['search'] for d in det):
        errors.append('the drift job\'s failures must be kept by Splunk and raised')

    # (9) The AI-BOM.
    for need in ('ai_bom.py generate run-record.json', 'cosign attest --key "$DEVTEST_SIGNING_KEY" --type cyclonedx --predicate ai-bom.cdx.json',
                 'artifactory.kestrel.mil/*@sha256:*'):
        if need not in tpl:
            errors.append(f'the AI-BOM job must contain {need}')
    if reg['ai_bom'].get('format') != 'CycloneDX 1.6 JSON':
        errors.append('the AI-BOM format is CycloneDX 1.6 JSON')

    # (10) Credentials.
    cred = reg['credentials']
    workloads = yaml.safe_load(read('infra', 'identity', 'workloads.yaml'))['identities']
    ident = next((w for w in workloads if w['name'] == cred['identity']), None)
    if not ident or ident.get('mechanism') != cred['mechanism'] or ident.get('mechanism') != 'user-assigned-managed-identity':
        errors.append(f"{cred['identity']}: must be a user-assigned managed identity in the workload register")
    elif {g['name'] for g in ident.get('vault_grants', [])} != set(cred.get('vault_secrets') or []):
        errors.append(f"{cred['identity']}: its vault grants must be the register's training secrets")
    if 'vault_secret.py' in tpl:
        errors.append('the training template reads no vault secret')
    return errors


if __name__ == '__main__':
    args = sys.argv[1:] + [None] * 2
    reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'training.yaml'), encoding='utf-8'))
    findings = yaml.safe_load(open(args[1] or os.path.join(HERE, 'fuzz', 'findings.yaml'), encoding='utf-8'))
    found = check(reg, findings)
    if found:
        print('\n'.join(found))
        sys.exit(1)
    print(f"{len(reg['repositories'])} training repositories on the shared templates, {len(reg['sast']['strict_rules'])} strict SAST rules, "
          f"{len(reg['secret_detection']['ml_rules'])} ML secret rules, {len(reg['iac']['rules'])} training platform rules, "
          f"{len(reg['fuzz']['targets'])} fuzz targets, and signed definitions with an AI-BOM per model")
