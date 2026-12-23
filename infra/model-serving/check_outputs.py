"""Check output validation and AI participation marking. AI-8.6.1 to AI-8.6.3, under AISP
Section 7.

The rules:
  (1) Every model API the AI gateway publishes has a response contract of the kind its
      unit calls for, and a detection API names the model contract its transformer
      checks. Each safe default is a 5xx refusal with the withheld header and an error
      body, never an empty result.
  (2) Every principal that calls the chat API has output rules. A citation rule's pattern
      compiles and gives the phrase for an unanswerable question, and an allowance names
      a defined leakage family.
  (3) The leakage families cover credentials, internal hosts, markings above CUI,
      personal data, system prompt echo, and verbatim corpus spans. Credentials, markings,
      echoes, and spans withhold. Every pattern compiles. The personal family uses the
      release settings' entities. The system prompt family reads the prompt inventory,
      and every line it exempts is one a prompt tells the model to write. The corpus
      family names corpora the retrieval register holds.
  (4) Every gateway principal has one product in the participation register, with a
      defined role, its own use case, and an application that carries the mark unless the
      role is none. Every approved use case outside the gateway is listed with its carrier.
      The disclosure commitment RAI-5 names Output Validation.
  (5) The gateway policy sends generative responses to the guard, withholds when it does
      not answer, and sets the participation header the register names. The transformer
      checks each detection response and writes the participation attribute.
  (6) AISP Section 7 points to both registers.

Run from the repository root: python infra/model-serving/check_outputs.py
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FAMILIES = {'credential', 'internal-host', 'marking-above-cui', 'personal', 'system-prompt', 'verbatim-corpus'}
WITHHOLD = {'credential', 'marking-above-cui', 'system-prompt', 'verbatim-corpus'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    return {'out': y('infra', 'model-serving', 'outputs.yaml'), 'part': y('tools', 'ai', 'participation.yaml'),
            'gw': y('infra', 'network', 'ai-gateway.yaml'), 'contracts': y('infra', 'model-serving', 'contracts.yaml')['models'],
            'release': y('tools', 'privacy', 'release.yaml'), 'prompts': y('infra', 'prompts', 'register.yaml')['prompts'],
            'corpora': y('infra', 'retrieval', 'corpora.yaml')['corpora'], 'uses': y('tools', 'ai', 'use-cases.yaml')['use_cases'],
            'apps': y('infra', 'inventory', 'applications.yaml')['applications'], 'principles': y('tools', 'ai', 'principles.yaml'),
            'policy': text('infra', 'landing-zone', 'ai-gateway', 'policies', 'model.xml.tftpl'),
            'transformer': text('infra', 'model-serving', 'transformer.py'),
            'prompt_text': {p['file']: text('infra', 'prompts', p['file']) for p in y('infra', 'prompts', 'register.yaml')['prompts']},
            'aisp': text('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')}


def compiles(p):
    try:
        re.compile(p)
        return True
    except (re.error, TypeError):
        return False


def check(d):
    errors, out, gw = [], d['out'], d['gw']
    contracts = out.get('contracts') or {}
    # (1)
    for api, a in gw['apis'].items():
        c = contracts.get(api)
        if not c:
            errors.append(f'(1) {api}: has no response contract')
            continue
        want = {'calls': {'detection'}, 'tokens': {'chat-completion', 'embedding'}}[a['unit']]
        if c.get('kind') not in want:
            errors.append(f"(1) {api}: a {a['unit']} API's contract is {sorted(want)}, not {c.get('kind')}")
        if c.get('kind') == 'detection' and (c.get('contract') not in d['contracts'] or d['contracts'][c['contract']].get('api') != api):
            errors.append(f'(1) {api}: names no model contract its transformer checks')
        sd = c.get('safe_default') or {}
        if not 500 <= int(sd.get('status') or 0) < 600 or sd.get('header') != 'withheld' or not (sd.get('body') or {}).get('error'):
            errors.append(f'(1) {api}: the safe default is a 5xx refusal with the withheld header and an error body')
    for api in sorted(set(contracts) - set(gw['apis'])):
        errors.append(f'(1) {api}: has a contract but the gateway publishes no such API')
    # (2)
    rules = out.get('principals') or {}
    chat = {c['principal'] for c in gw['callers'] if any(gw['apis'][x]['unit'] == 'tokens' for x in c['apis'])}
    for p in sorted(chat - set(rules)):
        errors.append(f'(2) {p}: calls a generative API but has no output rules')
    for p, r in rules.items():
        cite = r.get('citations')
        if cite and (not compiles(cite.get('pattern')) or not cite.get('unless')):
            errors.append(f'(2) {p}: a citation rule needs a pattern that compiles and the phrase for an unanswerable question')
        for f in set(r.get('allow') or []) - FAMILIES:
            errors.append(f'(2) {p}: allows {f}, which is not a leakage family')
    # (3)
    fams = {f.get('family'): f for f in out.get('leakage') or []}
    for f in sorted(FAMILIES - set(fams)):
        errors.append(f'(3) the guard does not scan for {f}')
    for name, f in fams.items():
        if f.get('action') not in ('withhold', 'redact') or (name in WITHHOLD and f['action'] != 'withhold'):
            errors.append(f'(3) {name}: {f.get("action")} is not its action')
        for p in f.get('patterns') or []:
            if not compiles(p):
                errors.append(f'(3) {name}: a pattern does not compile: {p}')
        if not f.get('why'):
            errors.append(f'(3) {name}: states why the family is scanned')
    per = fams.get('personal') or {}
    if per.get('settings') != 'tools/privacy/release.yaml' or not set(per.get('entities') or []) <= set(d['release']['text']['entities']):
        errors.append("(3) personal: uses the release settings' entities")
    sp = fams.get('system-prompt') or {}
    if sp.get('source') != 'infra/prompts/register.yaml':
        errors.append('(3) system-prompt: reads the system prompt inventory')
    for line in sp.get('required_lines') or []:
        if not any(line in t for t in d['prompt_text'].values()):
            errors.append(f'(3) system-prompt: exempts "{line}", which no prompt tells the model to write')
    known = {c['id'] for c in d['corpora']}
    for c in (fams.get('verbatim-corpus') or {}).get('corpora') or []:
        if c not in known:
            errors.append(f'(3) verbatim-corpus: {c} is not a retrieval corpus')
    # (4)
    part = d['part']
    uses = {u['id']: u for u in d['uses']}
    principals = {c['principal']: c for c in gw['callers']}
    seen = [p.get('principal') for p in part.get('products') or []]
    for p in sorted(set(principals) - set(seen)):
        errors.append(f'(4) {p}: has no product in the participation register')
    for p in part.get('products') or []:
        pr = p.get('principal')
        if seen.count(pr) > 1 or pr not in principals:
            errors.append(f'(4) {pr}: is listed more than once or is not a gateway principal')
            continue
        if p.get('role') not in (part.get('roles') or {}):
            errors.append(f"(4) {pr}: role {p.get('role')} is not defined")
        app = d['apps'].get(principals[pr]['application']) or {}
        if p.get('use_case') != app.get('ai_use_case'):
            errors.append(f"(4) {pr}: names {p.get('use_case')}, but its application runs {app.get('ai_use_case')}")
        if p.get('role') != 'none' and (p.get('carried_by') not in d['apps'] or not p.get('displayed_at') or p['displayed_at'] == 'none'):
            errors.append(f'(4) {pr}: names the application that carries the mark and where it is displayed')
    behind = {p.get('use_case') for p in part.get('products') or []}
    outside = {o.get('use_case'): o for o in part.get('outside_gateway') or []}
    for uid, u in uses.items():
        if u.get('status') == 'approved' and uid not in behind and not (outside.get(uid) or {}).get('carried_by'):
            errors.append(f'(4) {uid}: an approved use case outside the gateway names what carries its mark')
    if '{model}' not in str(part.get('format')) or '{version}' not in str(part.get('format')) or '{role}' not in str(part.get('format')):
        errors.append('(4) the mark names the model, its version, and its role')
    rai5 = next((r for r in d['principles'].get('commitments') or [] if r.get('id') == 'RAI-5'), {})
    if 'AI-8.6' not in (rai5.get('enforced_by') or []):
        errors.append('(4) the disclosure commitment RAI-5 does not name Output Validation')
    if not part.get('approval', {}).get('decision'):
        errors.append('(4) the participation list names the decision that approved it')
    # (5)
    pol = d['policy']
    for marker in ('${guard.url}${guard.output}', 'guard-unavailable', 'reason="Output withheld"', 'name="${part_header}"'):
        if marker not in pol:
            errors.append(f'(5) the gateway policy lacks {marker}')
    if part.get('header') != 'X-Kestrel-AI-Participation':
        errors.append('(5) the participation header is X-Kestrel-AI-Participation, as the gateway sets it')
    if 'def check_response' not in d['transformer'] or "'ai_participation'" not in d['transformer']:
        errors.append('(5) the transformer checks each detection response and writes the participation attribute')
    # (6)
    sec7 = d['aisp'].split('## 7.', 1)[1].split('\n## ', 1)[0]
    for need in ('infra/model-serving/outputs.yaml', 'tools/ai/participation.yaml'):
        if need not in sec7:
            errors.append(f'(6) AISP Section 7 does not point to {need}')
    return errors


if __name__ == '__main__':
    d = load_all()
    errs = check(d)
    if errs:
        sys.exit('Output validation check failed:\n  ' + '\n  '.join(errs))
    print(f"Output validation: {len(d['out']['contracts'])} response contracts, {len(d['out']['leakage'])} leakage families, "
          f"and {len(d['part']['products'])} principals marked by role")
