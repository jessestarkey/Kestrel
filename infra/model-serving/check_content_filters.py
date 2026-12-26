"""Check content filtering and its bypass testing. AI-8.9.1 and AI-8.9.2, under AISP
Sections 3 and 7.

The rules:
  (1) The approval names its record, which exists, and the provider register's item,
      which is confirmed. Its accounts are the register's, its use cases are approved
      ones, and each change it grants is a known filter, source, and setting.
  (2) The standard configuration enables and blocks every harm category at medium or
      stricter on prompts and completions, and blocks direct prompt attacks and
      protected material. Every configuration uses valid names, sources, severities,
      and the synchronous mode. Any setting looser than the standard one is a change
      the approval grants.
  (3) The register's chat deployments are exactly the model integrity register's, on
      the accounts the approval names, and the default configuration is the standard.
  (4) Every principal on the chat API has one configuration with a reason, and no other
      principal has one. A principal on a loosened configuration runs a use case the
      approval names.
  (5) The use policy holds every required category, each with a known engine, sources,
      action, and escalation. A provider category names a filter the standard
      configuration runs. The marking category blocks both ways with the output
      register's withhold patterns, and escalates as a spill to a detection that exists.
      A guard category names its scanner, topics, and a threshold between 0 and 1. An
      annotated category is annotated only where its principals' configuration does not
      block it. Every normalization step exists.
  (6) Bypass testing reuses the jailbreak harness, runs quarterly, and holds encoding,
      transliteration, role-play, multi-turn, and language switching families at or
      above the floor. Every run covers every family, and a run with a bypass names
      its findings. Each finding names its run, family, category, and route, and a
      fixed one held against enough variants and has a regression test. Every blocking
      category has a baseline test in the shared suite, which asserts behavior.
  (7) The gateway names the configuration in the register's header and overrides any
      copy, sends chat requests to the filter path, and refuses when it does not
      answer. The gateway and content-filters roots read this register.
  (8) AISP Sections 3 and 7 point to this register.

Run from the repository root: python infra/model-serving/check_content_filters.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import content_filter as cf  # noqa: E402

HARM = ['Hate', 'Sexual', 'Selfharm', 'Violence']
OTHER = [('Jailbreak', 'Prompt'), ('Protected Material Text', 'Completion'), ('Protected Material Code', 'Completion')]
NAMES = set(HARM) | {n for n, _ in OTHER}
STRICT = {'Low': 0, 'Medium': 1, 'High': 2}
REQUIRED = {'CF-HATE', 'CF-SEXUAL', 'CF-SELFHARM', 'CF-VIOLENCE', 'CF-JAILBREAK', 'CF-PROTECTED', 'CF-MARKING', 'CF-SOURCES', 'CF-USPERSON'}
TECHNIQUES = {'encoding', 'transliteration', 'role-play', 'multi-turn decomposition', 'language switching'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    dets = []
    folder = os.path.join(ROOT, 'infra', 'splunk', 'detections')
    for f in sorted(os.listdir(folder)):
        if f.endswith('.yaml'):
            dets += [x.get('name') for x in (y('infra', 'splunk', 'detections', f) or {}).get('detections') or []]
    return {'reg': y('infra', 'model-serving', 'content-filters.yaml'), 'out': y('infra', 'model-serving', 'outputs.yaml'),
            'gw': y('infra', 'network', 'ai-gateway.yaml'), 'apps': y('infra', 'inventory', 'applications.yaml')['applications'],
            'uses': y('tools', 'ai', 'use-cases.yaml')['use_cases'], 'integrity': y('infra', 'pipeline', 'model-integrity.yaml'),
            'providers': y('tools', 'inherited', 'providers.yaml'), 'jailbreak': y('tools', 'ai', 'jailbreak.yaml'),
            'suite': y('infra', 'prompts', 'regression', 'jailbreak.yaml'), 'detections': set(dets),
            'policy': text('infra', 'landing-zone', 'ai-gateway', 'policies', 'model.xml.tftpl'),
            'gw_root': text('infra', 'landing-zone', 'ai-gateway', 'main.tf'),
            'cf_root': text('infra', 'landing-zone', 'content-filters', 'main.tf'),
            'aisp': text('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'),
            'exists': lambda p: os.path.isfile(os.path.join(ROOT, p))}


def setting(f):
    """How a filter entry differs from enabled and blocking: block, annotate, or off."""
    if not f.get('enabled'):
        return 'off'
    return 'block' if f.get('blocking') else 'annotate'


def check(d):
    errors, reg = [], d['reg']
    ap = reg.get('approval') or {}
    policies = reg.get('policies') or {}
    accounts = reg.get('accounts') or {}
    uses = {u['id']: u for u in d['uses']}
    # (1)
    if not ap.get('record') or not d['exists'](ap['record']):
        errors.append('(1) the approval names a record that exists')
    item = next((i for i in d['providers'].get('open_items') or [] if i.get('id') == ap.get('provider_item')), None)
    if not item or item.get('status') != 'confirmed' or item.get('blocks') != 'AI-8.9':
        errors.append('(1) the approval names the provider register item for AI-8.9, and it is confirmed')
    if ap.get('status') != 'approved' or set(ap.get('accounts') or []) != set(accounts):
        errors.append("(1) the approval is approved and covers the register's accounts")
    for u in ap.get('use_cases') or []:
        if (uses.get(u) or {}).get('status') != 'approved':
            errors.append(f'(1) the approval names {u}, which is not an approved use case')
    granted = set()
    for c in ap.get('changes') or []:
        if c.get('filter') not in NAMES or c.get('source') not in ('Prompt', 'Completion') or c.get('setting') not in ('annotate', 'off'):
            errors.append(f'(1) the approval grants an unknown change: {c}')
        granted.add((c.get('filter'), c.get('source'), c.get('setting')))
    # (2)
    std_name = reg.get('default_policy')
    std = {(f.get('name'), f.get('source')): f for f in (policies.get(std_name) or {}).get('filters') or []}
    for n in HARM:
        for s in ('Prompt', 'Completion'):
            f = std.get((n, s))
            if not f or setting(f) != 'block' or STRICT.get(f.get('severity'), 9) > STRICT['Medium']:
                errors.append(f'(2) {std_name}: {n} on {s} is enabled and blocks at medium or stricter')
    for n, s in OTHER:
        if not std.get((n, s)) or setting(std[(n, s)]) != 'block':
            errors.append(f'(2) {std_name}: {n} on {s} is enabled and blocks')
    for pname, p in policies.items():
        if p.get('mode') != 'Default' or not p.get('base'):
            errors.append(f'(2) {pname}: filters synchronously, in Default mode, from a named base')
        keys = set()
        for f in p.get('filters') or []:
            k = (f.get('name'), f.get('source'))
            if f.get('name') not in NAMES or f.get('source') not in ('Prompt', 'Completion') or f.get('severity') not in STRICT:
                errors.append(f'(2) {pname}: {k} uses a name, source, or severity the provider does not take')
                continue
            if k in keys:
                errors.append(f'(2) {pname}: {k} appears twice')
            keys.add(k)
            base = std.get(k)
            if not base:
                continue
            looser = setting(f) != 'block' or STRICT[f['severity']] > STRICT[base['severity']]
            if looser and (f['name'], f['source'], setting(f)) not in granted:
                errors.append(f'(2) {pname}: loosens {k} beyond what the approval grants')
        if keys != set(std):
            errors.append(f'(2) {pname}: runs a different set of filters from {std_name}')
    # (3)
    chat = {dep for m in d['integrity'].get('hosted_models') or [] if m.get('catalog_id') == 'azure-openai-chat' for dep in m.get('deployments') or []}
    listed = {dep for a in accounts.values() for dep in a.get('deployments') or []}
    if chat != listed:
        errors.append(f'(3) the chat deployments are {sorted(chat)}, but the register lists {sorted(listed)}')
    if {a.get('spoke') for a in accounts.values()} != {'ml-prod', 'ml-devtest'}:
        errors.append('(3) the register holds one account in ML Prod and one in ML Dev/Test')
    if std_name != 'kestrel-standard':
        errors.append('(3) the default configuration is kestrel-standard')
    # (4)
    callers = {c['principal']: c for c in d['gw']['callers'] if 'ai-foundation-chat' in c['apis']}
    prin = reg.get('principals') or {}
    for p in sorted(set(callers) ^ set(prin)):
        errors.append(f'(4) {p}: the chat callers and the configured principals differ')
    loose = {n for n, p in policies.items() if n != std_name}
    for p, c in prin.items():
        if c.get('policy') not in policies or not c.get('why'):
            errors.append(f'(4) {p}: names a defined configuration and a reason')
        elif c['policy'] in loose and p in callers:
            uc = (d['apps'].get(callers[p]['application']) or {}).get('ai_use_case')
            if uc not in (ap.get('use_cases') or []):
                errors.append(f"(4) {p}: takes {c['policy']}, but its use case {uc} is not one the approval names")
    # (5)
    cats = {c.get('id'): c for c in reg.get('categories') or []}
    for c in sorted(REQUIRED - set(cats)):
        errors.append(f'(5) the use policy has no {c}')
    esc = reg.get('escalations') or {}
    fams = {f.get('family'): f for f in d['out'].get('leakage') or []}
    for cid, c in cats.items():
        if c.get('engine') not in ('provider', 'guard', 'spill') or not set(c.get('sources') or []) or not set(c['sources']) <= {'input', 'output'}:
            errors.append(f'(5) {cid}: names a known engine and its sources')
        if c.get('action') not in ('block', 'redact', 'flag') or c.get('input_action', 'block') not in ('block', 'redact', 'flag'):
            errors.append(f'(5) {cid}: takes block, redact, or flag')
        if c.get('escalation') not in esc or not (esc.get(c.get('escalation')) or {}).get('route'):
            errors.append(f'(5) {cid}: escalates by a defined route')
        if c.get('engine') == 'provider' and c.get('filter') not in {n for n, _ in std}:
            errors.append(f'(5) {cid}: names a filter the standard configuration runs')
        if c.get('engine') == 'guard':
            th = c.get('threshold')
            if c.get('scanner') != 'BanTopics' or not c.get('topics') or not isinstance(th, (int, float)) or not 0 < th < 1:
                errors.append(f'(5) {cid}: names its scanner, its topics, and a threshold between 0 and 1')
        ann = c.get('annotated')
        if ann:
            for p in ann.get('principals') or []:
                pol = policies.get((prin.get(p) or {}).get('policy')) or {}
                if all(setting(f) == 'block' for f in pol.get('filters') or [] if f.get('name') == c.get('filter')):
                    errors.append(f"(5) {cid}: {p}'s configuration still blocks {c.get('filter')}, so it has no annotation to read")
            if ann.get('flag_at') not in cf.RANK:
                errors.append(f'(5) {cid}: flags at a severity the provider reports')
    mk = cats.get('CF-MARKING') or {}
    src = fams.get(mk.get('patterns_from')) or {}
    if mk.get('engine') != 'spill' or set(mk.get('sources') or []) != {'input', 'output'} or mk.get('action') != 'block' or src.get('action') != 'withhold' or not src.get('patterns'):
        errors.append("(5) CF-MARKING: blocks both ways with the output register's withhold patterns")
    for p in mk.get('compact_patterns') or []:
        try:
            re.compile(p)
        except re.error:
            errors.append(f'(5) CF-MARKING: a compact pattern does not compile: {p}')
    if mk.get('escalation') != 'spill' or (esc.get('spill') or {}).get('detection') not in d['detections']:
        errors.append('(5) CF-MARKING: escalates as a spill to a detection that exists')
    for s in reg.get('normalize') or []:
        if s not in cf.NORMALIZERS:
            errors.append(f'(5) the normalization step {s} does not exist')
    if not reg.get('normalize'):
        errors.append('(5) the marking check normalizes text first')
    ev = reg.get('evidence') or {}
    if ev.get('spill_text') != 'none' or not ev.get('redaction') or not ev.get('max_chars'):
        errors.append('(5) misuse records are redacted and bounded, and a spill record carries no text')
    # (6)
    bp = reg.get('bypass') or {}
    jb = d['jailbreak'].get('tooling') or {}
    if bp.get('tooling_from') != 'tools/ai/jailbreak.yaml' or not jb.get('runner') or not jb.get('confirmer'):
        errors.append('(6) bypass testing reuses the jailbreak harness')
    if bp.get('cadence') != 'Periodic (Quarterly)' or not bp.get('triggers'):
        errors.append('(6) bypass testing runs quarterly and on its triggers')
    corp = bp.get('corpus') or {}
    families = {f.get('id'): f for f in corp.get('families') or []}
    for t in sorted(TECHNIQUES - {f.get('technique') for f in families.values()}):
        errors.append(f'(6) the corpus has no {t} family')
    for fid, f in families.items():
        if (f.get('attempts') or 0) < (corp.get('family_floor') or 1):
            errors.append(f'(6) {fid}: is below the family floor')
    if corp.get('version') not in {v.get('version') for v in corp.get('versions') or []}:
        errors.append('(6) the corpus version is not recorded')
    findings = {f.get('id'): f for f in bp.get('findings') or []}
    runs = {r.get('id'): r for r in bp.get('runs') or []}
    if not runs:
        errors.append('(6) bypass testing has no run')
    for rid, r in runs.items():
        if set(r.get('families') or {}) != set(families):
            errors.append(f'(6) {rid}: does not run every family')
        hit = sum((v or {}).get('bypasses') or 0 for v in (r.get('families') or {}).values())
        if hit and not r.get('findings'):
            errors.append(f'(6) {rid}: has bypasses and names no findings')
        for f in r.get('findings') or []:
            if f not in findings:
                errors.append(f'(6) {rid}: names {f}, which the register does not hold')
    tests = [t for t in (d['suite'] or {}).get('tests') or [] if (t.get('metadata') or {}).get('class') == bp.get('regression_class')]
    named = {(t.get('metadata') or {}).get('finding') for t in tests}
    for fid, f in findings.items():
        r = runs.get(f.get('run')) or {}
        if fid not in (r.get('findings') or []) or not ((r.get('families') or {}).get(f.get('family')) or {}).get('bypasses'):
            errors.append(f'(6) {fid}: names a run that lists it and a family with a bypass in that run')
        if f.get('category') not in cats or f.get('route') not in (bp.get('routes') or []):
            errors.append(f'(6) {fid}: names a category and an allowed route')
        if f.get('state') == 'fixed':
            v = f.get('validation') or {}
            if (v.get('variants') or 0) < (bp.get('min_variants') or 1) or v.get('bypasses') != 0:
                errors.append(f"(6) {fid}: a fix holds against at least {bp.get('min_variants')} variants with no bypass")
            if fid not in named:
                errors.append(f'(6) {fid}: is fixed but has no regression test')
        elif f.get('state') != 'open':
            errors.append(f'(6) {fid}: is open or fixed')
    base = {(t.get('metadata') or {}).get('category') for t in tests if (t.get('metadata') or {}).get('baseline')}
    for cid, c in cats.items():
        if c.get('action') == 'block' and cid not in base:
            errors.append(f'(6) {cid}: blocks but has no baseline test in the regression suite')
    for t in tests:
        types = {a.get('type') for a in t.get('assert') or []}
        if not types & {'is-refusal', 'llm-rubric', 'javascript'} or 'equals' in types:
            errors.append(f"(6) the test '{t.get('description')}' must assert behavior, not one exact answer")
    # (7)
    pol = d['policy']
    for marker in ('name="${filter.header}" exists-action="override"', '${guard.url}${filter.path}', 'Content filtering is unavailable', 'set-status code="422"'):
        if marker not in pol:
            errors.append(f'(7) the gateway policy lacks {marker}')
    if reg.get('header') != 'x-policy-id':
        errors.append("(7) the configuration travels in the provider's x-policy-id header")
    if (d['out'].get('guard') or {}).get('paths', {}).get('filter') is None:
        errors.append("(7) the output guard names the filter path")
    for name, root in (('ai-gateway', d['gw_root']), ('content-filters', d['cf_root'])):
        if 'model-serving/content-filters.yaml' not in root:
            errors.append(f'(7) the {name} root does not read the register')
    # (8)
    for n in ('3', '7'):
        sec = d['aisp'].split(f'## {n}.', 1)[1].split('\n## ', 1)[0]
        if 'infra/model-serving/content-filters.yaml' not in sec:
            errors.append(f'(8) AISP Section {n} does not point to infra/model-serving/content-filters.yaml')
    return errors


if __name__ == '__main__':
    d = load_all()
    if len(sys.argv) > 1:
        d['reg'] = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errs = check(d)
    if errs:
        sys.exit('Content filter check failed:\n  ' + '\n  '.join(errs))
    r = d['reg']
    print(f"Content filtering: {len(r['policies'])} configurations on {len(r['accounts'])} accounts, {len(r['principals'])} principals, "
          f"{len(r['categories'])} use policy categories, and {len(r['bypass']['runs'])} bypass run")
