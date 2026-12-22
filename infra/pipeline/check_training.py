"""Check the training pipeline against its register. AI-4.1 to AI-4.9 and AI-4.12 to AI-4.19.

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
  (11) The cluster scales to zero as TR-10 requires, images are Artifactory repositories
       named by digest, and the entry point checks the node and wipes it.
  (12) Every group or workload reaching the training spoke is justified in the access
       register or listed as a finding with its remedy and due date, and the custom roles
       read, or submit jobs, and nothing more.
  (13) What reaches the training subnet, by the generated NSG rules, and what it reaches,
       by the rule base, match the register, and the egress detection watches the subnet.
  (14) Weights are admitted only as safetensors, and both the training and the serving
       entrance verify the intake's scan attestation.
  (15) The template checks the lock file and the Dockerfile, and the baseline sits where
       the signed manifest covers it.
  (16) The ML runner holds the signing key, the sign job binds every annotation and
       verifies its signature, serving and the AI-BOM job verify against the run, and the
       KMP records the signing identity.
  (17) The run record holds every field the register lists, which covers every field the
       AI-BOM needs, and the sign job assembles it from the run before it signs. AI-3.2.1.
  (18) The hyperparameter baseline sits where the signed manifest covers it, the job gate
       requires it, its halt names cover sampling weights, class balancing, and
       augmentation, and the hyperparameter-diff job decides again with the job's tags
       and its failures are kept and raised in Splunk. AI-4.18.
  (19) The platform tests run GitLab API Fuzzing and the authorization matrix on a
       platform upgrade, the matrix covers each operation as an unauthenticated caller
       and from outside the owning team, and each substitution names an operation that
       takes it, and every run records each permitted case. AI-4.10.
  (20) Every audit event class names its Azure Machine Learning table and how it is tied
       to a person, no training administrator holds a Splunk role beyond search, the sign
       job attests the run record to the model, and the ISSO reviews weekly. AI-4.16.
  (21) The privileged change detection watches every operation the register lists, the
       threshold report watches every threshold file, which exists, and every alerting
       job is kept by the heavy forwarders. AI-4.17.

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
    errors += check_platform(reg, tpl)
    return errors


def clock_date():
    import json
    return dt.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of'])


def check_platform(reg, tpl):
    """Rules (11) to (16): the environment, access, network, model intake, pins, and signing."""
    errors = []
    # (11) Ephemeral environments.
    env = reg['environments']
    if env.get('min_nodes') != 0 or not isinstance(env.get('max_idle_seconds_before_scale_down'), int):
        errors.append('the training cluster keeps no idle node, so min_nodes is 0 with a scale-down ceiling in seconds')
    elif f"<= {env['max_idle_seconds_before_scale_down']}" not in read('infra', 'policy', 'opa', 'training.rego'):
        errors.append('TR-10 in training.rego must hold the register\'s scale-down ceiling')
    if any(not i.startswith('artifactory.kestrel.mil/') or '@' in i or ':' in i.split('/')[-1] for i in env['images']):
        errors.append('approved training images are Artifactory repositories, which jobs name by digest')
    if env.get('sharing') != 'whole-node':
        errors.append('a run takes whole nodes, so no device is shared between runs')
    entry = read(*env['entrypoint_script'].split('/'))
    for need in ('node_problems', 'wipe(', 'training_env.compare'):
        if need not in entry:
            errors.append(f"{env['entrypoint_script']}: must contain {need}")

    # (12) Access to the training platform.
    acc = reg['access']
    roles = yaml.safe_load(read('infra', 'identity', 'roles.yaml'))['groups']
    workloads = yaml.safe_load(read('infra', 'identity', 'workloads.yaml'))['identities']
    spoke = reg['network']['spoke']
    reaching = {g['group'] for g in roles if any(s in (f'spoke:{spoke}', f'cluster:{spoke}') for s in g['surfaces'])}
    reaching |= {w['name'] for w in workloads if any(r['spoke'] == spoke for r in w.get('azure_roles', []))}
    reaching.add(reg['credentials']['identity'])
    # The evaluation cluster's identity reaches the spoke through its container roles too. AI-7.3.2.
    reaching.add(yaml.safe_load(read('infra', 'pipeline', 'retraining.yaml'))['evaluation']['identity'])
    listed = {g['holder'] for g in acc['grants']} | {f['holder'] for f in acc.get('findings') or []}
    for h in sorted(reaching - listed):
        errors.append(f'{h}: reaches {spoke}, so the training access register must justify it or list it as a finding')
    for h in sorted(listed - reaching):
        errors.append(f'{h}: listed in the training access register, but holds nothing on {spoke}')
    for g in acc['grants']:
        if not g.get('scope') or not g.get('justification'):
            errors.append(f"{g['holder']}: a grant needs its scope and justification")
    for f in acc.get('findings') or []:
        if not f.get('problem') or not f.get('remedy') or not f.get('owner') or not isinstance(f.get('due'), dt.date):
            errors.append(f"{f['holder']}: a finding needs its problem, remedy, owner, and due date")
        elif f['due'] < clock_date():
            errors.append(f"{f['holder']}: the finding was due {f['due']}, so its grant must be removed or the finding re-decided")
    for role in acc['custom_roles']:
        for a in role['actions']:
            if '*' in a or not a.startswith('Microsoft.MachineLearningServices/workspaces/'):
                errors.append(f"{role['name']}: {a} is wider than one workspace operation")
            elif not (a.endswith('/read') or a in ('Microsoft.MachineLearningServices/workspaces/jobs/write',
                                                    'Microsoft.MachineLearningServices/workspaces/experiments/runs/submit/action')):
                errors.append(f"{role['name']}: {a} changes more than a job")
            elif 'Reader' in role['name'] and not a.endswith('/read'):
                errors.append(f"{role['name']}: a reader role only reads")
    if acc['review'].get('cadence') != 'Periodic (Semi-Annual)':
        errors.append('the training platform access review runs twice a year')

    # (13) The training subnet's boundary.
    net = reg['network']
    import ipaddress
    tfvars = read('infra', 'landing-zone', 'spokes', f"{spoke}.tfvars")
    m = re.search(rf'^\s*{net["subnet"]}\s*=\s*"([\d./]+)"', tfvars, re.M)
    subnet = ipaddress.ip_network(m.group(1)) if m else None
    nsg = yaml.safe_load(read('infra', 'network', 'nsg-rules.yaml'))[spoke]
    inbound = {r['cites'] for r in nsg if r.get('access', 'Allow') == 'Allow' and subnet and any(
        d == '*' or (d[0].isdigit() and ipaddress.ip_network(d).overlaps(subnet)) for d in r['destinations'])}
    want = {i['cites'] for i in net['inbound']}
    for c in sorted(inbound - want):
        errors.append(f'{c}: reaches the training subnet, but the register does not admit it')
    for c in sorted(want - inbound):
        errors.append(f'{c}: admitted by the register, but no NSG rule carries it')
    rb = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
    addr = rb['addresses']
    egress = {}
    for r in rb['rules']:
        if r['action'] == 'allow' and spoke in r['from'] and ('any' in r['source'] or any(
                s in addr and subnet and subnet.subnet_of(ipaddress.ip_network(addr[s])) for s in r['source'])):
            egress[r['name']] = r['destination']
    reg_egress = {e['rule']: e for e in net['egress']}
    if set(egress) != set(reg_egress):
        errors.append(f'the training subnet reaches {sorted(egress)} through the rule base, but the register lists {sorted(reg_egress)}')
    for name, e in reg_egress.items():
        if name in egress and sorted(egress[name]) != sorted(e['destinations']):
            errors.append(f'{name}: its destinations differ from the rule base')
        if e.get('direction') not in ('pull', 'push') or not isinstance(e.get('max_out_mib_per_hour'), int):
            errors.append(f'{name}: each destination needs its direction and an outbound volume')
    det = read(*net['detections'].split('/'))
    if subnet and f'"{subnet}"' not in det:
        errors.append(f'{net["detections"]}: must watch the training subnet, {subnet}')
    for name, e in reg_egress.items():
        for d in e['destinations']:
            if f'cidrmatch("{addr.get(d)}", dest_ip)' not in det or f"{e.get('max_out_mib_per_hour')} * 1048576" not in det:
                errors.append(f'{d}: the egress detection must hold it to {e.get("max_out_mib_per_hour")} MiB an hour')

    # (14) Model intake.
    ms = reg['model_scanning']
    serving = read('infra', 'pipeline', 'templates', 'model-admission.gitlab-ci.yml')
    if ms.get('approved_formats') != ['safetensors']:
        errors.append('KESTREL admits model weights only as safetensors')
    for need in ('model_intake.py admit', 'modelscan -p', 'model_intake.py convert', f"MODEL_SCAN_TYPE: {ms['attestation_type']}"):
        if need not in tpl:
            errors.append(f'the training template must contain {need}')
    for where, text in (('the training submit job', tpl.split('.training-submit:')[1].split('\ntraining-drift:')[0]), ('the serving entrance', serving)):
        if 'cosign verify-attestation' not in text or '--type "$MODEL_SCAN_TYPE"' not in text:
            errors.append(f'{where} must verify the scan attestation')
    if f"MODEL_SCAN_TYPE: {ms['attestation_type']}" not in serving:
        errors.append('the serving entrance must verify the registered attestation type')
    for e in ms.get('format_decisions') or []:
        if not e.get('format') or not e.get('decision') or not e.get('approved_by'):
            errors.append(f"{e.get('format')}: an unapproved format needs a recorded decision and approver")

    # (15) Reproducibility.
    rp = reg['reproducibility']
    for need in (f"training_env.py lock {rp['lock']}", f"training_env.py dockerfile {rp['dockerfile']}"):
        if need not in tpl:
            errors.append(f'the training template must run {need}')
    if not rp['baseline'].startswith(reg['scanned_set']['definitions_dir'] + '/'):
        errors.append('the environment baseline sits under the definitions directory, so the signed manifest covers it')
    suffixes = re.search(r"DEFINITION_SUFFIXES = \((.*?)\)", read('infra', 'pipeline', 'scripts', 'training_definition.py')).group(1)
    if f"'{os.path.splitext(rp['baseline'])[1]}'" not in suffixes:
        errors.append('the signed definition manifest must cover the baseline\'s file type')
    if rp.get('on_mismatch') != 'halt' or '--require-hashes' not in rp['install'] or '--no-deps' not in rp['install']:
        errors.append('the environment installs with hash checking and no resolution, and a mismatch halts the run')

    # (16) Artifact signing.
    sg = reg['artifact_signing']
    signer = next((w for w in workloads if w['name'] == sg['signer']), None)
    if not signer or not any(g['name'] == sg['key'] and g['kind'] == 'key' for g in signer.get('vault_grants', [])):
        errors.append(f"{sg['signer']}: must hold the {sg['key']} key in the workload register")
    sign = tpl.split('.model-sign:')[1].split('\n.ai-bom:')[0] if '.model-sign:' in tpl else ''
    if 'cosign sign --key "$DEVTEST_SIGNING_KEY"' not in sign or f"--key {sg['public_key']}" not in sign:
        errors.append('the sign job must sign with the dev/test key and verify its own signature')
    for a in sg['annotations']:
        if f'-a "{a}=' not in sign:
            errors.append(f'the sign job must bind {a} in the signature')
    if '-a "kestrel.run-id=' not in serving or '-a "kestrel.run-id=' not in tpl.split('.ai-bom:')[1]:
        errors.append('serving and the AI-BOM job must verify the signature against the run')
    if '**Model artifact signing.**' not in read('tools', 'github', 'wiki', 'Key-Management-Plan.md'):
        errors.append('KMP Section 3 must record the model artifact signing identity')

    # (17) The run record.
    rr = reg.get('run_record') or {}
    scripts = os.path.join(HERE, 'scripts')
    sys.path.insert(0, scripts)
    import ai_bom, run_record  # noqa: E401,E402
    if list(rr.get('fields') or {}) != run_record.SCHEMA:
        errors.append('the run record fields in the register must be run_record.py\'s SCHEMA, in order')
    for f in ai_bom.REQUIRED_RUN:
        if f not in (rr.get('fields') or {}):
            errors.append(f'the AI-BOM requires {f}, which the run record does not hold')
    for need in ('run_record.py metrics', 'run_record.py assemble'):
        if need not in sign:
            errors.append(f'the sign job must run {need} before it signs')
    if sign and 'run_record.py assemble' in sign and sign.index('run_record.py assemble') > sign.find('cosign sign'):
        errors.append('the sign job must assemble the run record before it signs')
    if 'run-record.json' not in tpl.split('.ai-bom:')[0].split('.model-sign:')[-1].split('artifacts:')[-1]:
        errors.append('the sign job must keep the run record as an artifact for the AI-BOM job')
    if "'started': now()" not in entry or "ended=now()" not in entry:
        errors.append('the entry point must record when the run started and ended')
    if '**Experiment tracking.**' not in read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'):
        errors.append('AISP Section 6 must state the run record standard')

    sys.path.insert(0, os.path.join(INFRA, 'splunk'))
    from render import KEPT_JOBS
    kept = lambda job: any(re.fullmatch(k, job) for k in KEPT_JOBS)  # noqa: E731
    detections = lambda rel: read(*rel.split('/'))  # noqa: E731

    # (18) Hyperparameters.
    hp = reg.get('hyperparameters') or {}
    if not str(hp.get('baseline', '')).startswith(reg['scanned_set']['definitions_dir'].rstrip('/') + '/'):
        errors.append('the hyperparameter baseline must sit under the definitions directory, so the signed manifest covers it')
    gate = read('infra', 'pipeline', 'scripts', 'training_job_gate.py')
    if "reg['hyperparameters']['baseline']" not in gate or 'HP_ENTRY not in command' not in gate:
        errors.append('the job gate must require the hyperparameter baseline in every job')
    for p in ('sample_weights', 'class_balance', 'augmentation'):
        if not any(h.startswith(p) for h in hp.get('halt_on') or []):
            errors.append(f'the hyperparameter halt names must cover {p}')
    if set(hp.get('alert_to') or []) != {'ML Team', 'PMO ISSE'}:
        errors.append('a hyperparameter alert goes to the ML Team and the PMO ISSE')
    hpd = tpl.split('.hyperparameter-diff:')[1].split('\n# ')[0] if '.hyperparameter-diff:' in tpl else ''
    if f"hyperparameters.py redecide {hp.get('baseline')}" not in hpd or 'submitted.json' not in hpd:
        errors.append("the hyperparameter-diff job must decide again on the run's diff with the job's tags")
    if not kept('hyperparameter-diff') or 'build_name="hyperparameter-diff" build_status=failed' not in detections('infra/splunk/detections/training-config.yaml'):
        errors.append("the hyperparameter-diff job's failures must be kept and raised in Splunk")

    # (19) Platform interface tests.
    api = reg.get('api_tests') or {}
    ptpl = read(*api.get('template', 'missing').split('/')) if api.get('template') and os.path.exists(os.path.join(ROOT, api['template'])) else ''
    fz = api.get('fuzzing') or {}
    for need in (f"template: {fz.get('include')}", f"{fz.get('job')}:", f"FUZZAPI_PROFILE: {fz.get('profile')}", 'FUZZAPI_OPENAPI:',
                 f"python3 {api.get('script')} matrix", f"python3 {api.get('script')} judge", '$TRAINING_PLATFORM_UPGRADE == "true"'):
        if need not in ptpl:
            errors.append(f'the platform test template must contain {need}')
    callers = {c['id']: c for c in api.get('callers') or []}
    if (callers.get('owner') or {}).get('expect') != 'allow' or not {'unauthenticated', 'outside-team'} <= set(callers):
        errors.append('the authorization matrix must run as the owner, unauthenticated, and from outside the owning team')
    refs = {r for op in api.get('operations') or [] for r in op.get('references') or []}
    for s in api.get('substitutions') or []:
        if s.get('reference') not in refs:
            errors.append(f"the substitution of {s.get('reference')} names no operation that takes it")
    for r in api.get('runs') or []:
        if not r.get('date') or not r.get('trigger') or 'permitted' not in r:
            errors.append('each authorization matrix run records its date, trigger, and every permitted case')
        for c in r.get('permitted') or []:
            if not c.get('finding') or not c.get('owner'):
                errors.append(f"the permitted case {c.get('case')} has no finding or owner")
    if not kept('training-authz') or 'build_name="training-authz"' not in detections('infra/splunk/detections/training-config.yaml'):
        errors.append("the authorization matrix job's failures must be kept and raised in Splunk")

    # (20) Training job audit.
    au = reg.get('audit') or {}
    src = next((x for x in yaml.safe_load(read('infra', 'splunk', 'sources.yaml'))['sources'] if x['id'] == 'training-platform'), {})
    tables = set(src.get('cloud') or [])
    for e in au.get('events') or []:
        if not e.get('identity') or not e.get('tables'):
            errors.append(f"the audit event {e.get('event')} must name its tables and how it is tied to a person")
        for t in e.get('tables') or []:
            if t != 'AzureActivity' and t not in tables:
                errors.append(f"the audit event {e.get('event')} reads {t}, which the training-platform source does not collect")
    need = {'submission', 'configuration', 'data mount', 'completion', 'failure', 'cancellation'}
    if need - {e.get('event') for e in au.get('events') or []}:
        errors.append(f"the audit must record {', '.join(sorted(need - {e.get('event') for e in au.get('events') or []}))}")
    roles = yaml.safe_load(read('infra', 'identity', 'roles.yaml'))
    for g in roles.get('groups') or []:
        if g.get('group') in (au.get('administrators') or []) and any(str(x).startswith('splunk/') and x != 'splunk/user' for x in g.get('roles') or []):
            errors.append(f"{g['group']} administers training and must hold no Splunk role beyond search")
    if f"--type \"$TRAINING_AUDIT_TYPE\" --predicate run-record.json" not in sign or f"TRAINING_AUDIT_TYPE: {(au.get('retention') or {}).get('attestation_type')}" not in tpl:
        errors.append('the sign job must attest the run record to the model, so the audit record lasts its service life')
    if (au.get('review') or {}).get('reader') != 'ISSO' or (au.get('review') or {}).get('cadence') != 'weekly':
        errors.append('the ISSO reviews training job audit records each week')
    if 'name: Training job audit weekly review' not in detections(au.get('detections', 'missing')):
        errors.append('the weekly audit review must be a scheduled detection')

    # (21) Privileged configuration and threshold changes.
    pc = reg.get('privileged_changes') or {}
    cfg = detections(pc.get('detections', 'missing'))
    for op in pc.get('operations') or []:
        if f'"{op.upper()}"' not in cfg:
            errors.append(f'the privileged change detection must watch {op}')
    gtc = ptpl.split('.gate-threshold-change:')[1] if '.gate-threshold-change:' in ptpl else ''
    for f in pc.get('threshold_files') or []:
        if not os.path.exists(os.path.join(ROOT, f)):
            errors.append(f'the threshold file {f} does not exist')
        if gtc.count(f) < 2:
            errors.append(f'the gate threshold report must watch and show {f}')
    if not kept('gate-threshold-change'):
        errors.append("the gate threshold report's events must be kept")
    if 'no request' not in (pc.get('dispositions') or []) or 'IRP' not in str(pc.get('escalate')):
        errors.append('a change with no request must be escalated under the IRP')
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
