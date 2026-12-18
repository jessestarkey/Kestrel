"""Check the AI threat taxonomy and every AI threat model against it. AI-1.7.1 to AI-1.7.3.

The rules, from the AI-1.7 design and AISP Section 4:
  (1) Every class in threat-models/ai-taxonomy.yaml has a name, a scope, a route, and at
      least one rule. Every rule is an AI rule of the engine's rule reference, every AI
      rule there belongs to exactly one class, and every ATLAS technique and OWASP
      identifier a class lists is one its rules cite. AI-1.7.1.
  (2) AISP Section 4 names MITRE ATLAS, links the taxonomy, and states each element of
      the completed model standard word for word. AI-1.7.1.
  (3) Every current AI use case's register entry has exactly one profile, every model in
      the use case inventory is covered by a profile, and each profile answers every
      element. A use case whose model calls tools or runs code also lists each tool,
      memory store, and input source with its trust. AI-1.7.1.
  (4) Every class in a profile's scope was raised by the gate snapshot, ruled out with a
      reason, or open as a coverage gap. A ruled-out class the run did raise is stale.
      AI-1.7.2.
  (5) A modeled profile with a coverage gap has a returned gate, and no profile may be
      left pending past its due date. AI-1.7.2.
  (6) The basis the gate reviewed is today's: the catalog datasets and base models behind
      the use case's models, who can reach the inference interface, and whether it acts.
      A changed basis sends the model back to the design gate. AI-1.7.2.
  (7) Every backlog item carrying an AI finding or a coverage gap names the routes its
      classes give, and every coverage gap is a backlog item. AI-1.7.3.

Run from the repository root: python tools/threat-models/check_ai.py
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TM = os.path.join(ROOT, 'threat-models')
ROUTES = ('data engineering', 'serving interface owner', 'selection decision')
AGENT_ANSWERS = ('Tool calls', 'Code execution by the agent')


def load(*parts):
    return yaml.safe_load(open(os.path.join(ROOT, *parts), encoding='utf-8'))


def engine_rules():
    """Each AI rule of the rule reference, with the ATLAS and OWASP identifiers it cites."""
    text = open(os.path.join(TM, 'docs', 'rule-reference.md'), encoding='utf-8').read()
    section = text.split('\n## Artificial Intelligence\n', 1)[1].split('\n## ', 1)[0]
    out = {}
    for block in section.split('\n### ')[1:]:
        rid = re.search(r'\*`([^`]+)`', block).group(1)
        refs = ' '.join(block.split('**References.**', 1)[-1].split()) if '**References.**' in block else ''
        out[rid] = set(re.findall(r'AML\.T\d{4}(?:\.\d{3})?', refs)) | set(re.findall(r'\b(?:LLM\d\d|ASI\d\d)\b', refs))
    return out


def basis(uc, catalog):
    ms = set(uc['models'])
    rely = lambda cats: sorted(e['id'] for e in catalog['entries'] if e['category'] in cats and ms & set(e.get('used_by') or []))  # noqa: E731
    return {'datasets': rely(('dataset',)), 'bases': rely(('model', 'guardrail')),
            'reach': sorted(uc['criteria']['reach']), 'acts': uc['criteria']['acts']}


def check(tax=None, prof=None, uses=None, catalog=None, register=None, backlog=None, aisp=None):
    tax = tax or load('threat-models', 'ai-taxonomy.yaml')
    prof = prof or load('threat-models', 'ai-profiles.yaml')
    uses = uses or load('tools', 'ai', 'use-cases.yaml')
    catalog = catalog or load('tools', 'ai', 'catalog.yaml')
    register = register or load('threat-models', 'register.yaml')
    backlog = backlog or json.load(open(os.path.join(TM, 'backlog.json'), encoding='utf-8'))
    aisp = aisp if aisp is not None else open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = []

    # (1) The taxonomy against the engine.
    rules = engine_rules()
    classes = tax.get('classes') or {}
    owner = {}
    for k, c in classes.items():
        if not c.get('name') or c.get('scope') not in ('all', 'agent') or c.get('route') not in ROUTES or not c.get('rules') \
                or not isinstance(c.get('robustness'), bool):
            errors.append(f'(1) class {k} needs a name, a scope of all or agent, a known route, a robustness flag, and its rules')
        cited = set()
        for r in c.get('rules') or []:
            if r not in rules:
                errors.append(f'(1) class {k} names rule {r}, which is not an AI rule of the engine')
                continue
            owner.setdefault(r, []).append(k)
            cited |= rules[r]
        for ident in (c.get('atlas') or []) + (c.get('owasp') or []):
            if ident not in cited:
                errors.append(f'(1) class {k} lists {ident}, which none of its rules cites')
    for r in sorted(rules):
        if len(owner.get(r, [])) != 1:
            errors.append(f'(1) engine rule {r} belongs to {len(owner.get(r, []))} classes, not exactly one')

    # (2) AISP Section 4.
    s4 = aisp.split('\n## 4. ', 1)[-1].split('\n## 5. ', 1)[0] if '\n## 4. ' in aisp else ''
    std = tax.get('standard') or {}
    for text in list((std.get('elements') or {}).values()) + list((std.get('agent_elements') or {}).values()):
        if text not in s4:
            errors.append(f'(2) AISP Section 4 does not state the standard element "{text}"')
    if 'MITRE ATLAS' not in s4 or 'threat-models/ai-taxonomy.yaml' not in s4:
        errors.append('(2) AISP Section 4 must name MITRE ATLAS and link the taxonomy')

    # (3) One complete profile per current AI use case.
    entries = {e['id']: e for e in register.get('models') or []}
    current = {u['id']: u for u in uses['use_cases'] if u.get('status') != 'retired'}
    by_intake = {f"{u['intake']}.yaml": u for u in current.values()}
    profiles = prof.get('profiles') or []
    seen = {}
    for p in profiles:
        seen.setdefault(p.get('register'), []).append(p)
    for e in entries.values():
        u = by_intake.get(e.get('intake'))
        if u and len(seen.get(e['id'], [])) != 1:
            errors.append(f"(3) {e['id']}, the threat model of {u['id']}, needs exactly one AI profile")
    covered = set()
    for p in profiles:
        where = p.get('register', '?')
        e = entries.get(where)
        u = current.get(p.get('use_case'))
        if not e or not u or by_intake.get(e.get('intake')) is not u:
            errors.append(f'(3) {where}: is not the register entry of current use case {p.get("use_case")}')
            continue
        covered |= set(p.get('models') or [])
        if set(p.get('models') or []) != set(u['models']):
            errors.append(f"(3) {where}: covers {sorted(p.get('models') or [])}, but {u['id']} runs {sorted(u['models'])}")
        for el in std.get('elements') or {}:
            if len(' '.join(str((p.get('elements') or {}).get(el, '')).split())) < 40:
                errors.append(f'(3) {where}: does not answer {el}')
        meta_path = os.path.join(TM, e.get('model', ''), '01-metadata.yml') if e.get('model') else ''
        answers = ''
        if meta_path and os.path.exists(meta_path):
            answers = str((yaml.safe_load(open(meta_path, encoding='utf-8')).get('questions') or {}).get('Feature: Agent capabilities', ''))
        is_agent = any(a in answers for a in AGENT_ANSWERS)
        if is_agent:
            for el in std.get('agent_elements') or {}:
                rows = (p.get('agent') or {}).get(el) or []
                if not rows or any(not r.get('name') or not r.get('trust') for r in rows):
                    errors.append(f'(3) {where}: the model calls tools, so it must list each of its {el} with its trust')
        elif p.get('agent'):
            errors.append(f'(3) {where}: lists agent tools, but its feature checklist answers no tool calls or code execution')

        # (4) Class coverage, against the gate snapshot.
        snap_path = os.path.join(TM, (e.get('gate') or {}).get('snapshot', ''))
        raised = set()
        if e.get('status') == 'modeled' and os.path.isfile(snap_path):
            raised = {x['category'] for x in json.load(open(snap_path, encoding='utf-8')).get('risks') or []}
        ruled, gaps = p.get('ruled_out') or {}, p.get('gaps') or {}
        for k, c in classes.items():
            if c.get('scope') == 'agent' and not is_agent:
                if k in ruled or k in gaps:
                    errors.append(f'(4) {where}: rules out or opens {k}, an agent class outside its scope')
                continue
            fired = bool(raised & set(c.get('rules') or []))
            if fired and (k in ruled or k in gaps):
                errors.append(f'(4) {where}: the run raised {k}, so it is neither ruled out nor a gap')
            elif not fired and k in ruled and k in gaps:
                errors.append(f'(4) {where}: {k} is both ruled out and a gap')
            elif not fired and k in ruled and len(' '.join(str(ruled[k]).split())) < 40:
                errors.append(f'(4) {where}: rules out {k} with no reason')
            elif not fired and k not in ruled and k not in gaps:
                errors.append(f'(4) {where}: the run raised no {k} finding, and the profile neither rules it out nor opens a gap')
        for k in set(ruled) | set(gaps):
            if k not in classes:
                errors.append(f'(4) {where}: names {k}, which is not a taxonomy class')

        # (5) Gaps hold the gate.
        g = e.get('gate') or {}
        if gaps and e.get('status') == 'modeled' and g.get('decision') != 'returned':
            errors.append(f'(5) {where}: has coverage gaps in {", ".join(sorted(gaps))}, so its gate cannot be cleared')
        for k, gap in gaps.items():
            due = gap.get('due')
            if not due or (due if isinstance(due, datetime.date) else datetime.date.fromisoformat(str(due))) < clock:
                errors.append(f'(5) {where}: the coverage gap in {k} has no due date or is past it')

        # (6) The basis.
        now = basis(u, catalog)
        was = p.get('basis') or {}
        for key in ('datasets', 'bases', 'reach'):
            if sorted(was.get(key) or []) != now[key]:
                errors.append(f"(6) {where}: its {key} changed from {sorted(was.get(key) or [])} to {now[key]}, so the model goes back to the design gate")
        if was.get('acts') != now['acts']:
            errors.append(f"(6) {where}: the use case now acts as {now['acts']}, not {was.get('acts')}, so the model goes back to the design gate")
    for m in sorted(set(uses.get('models') or {}) - covered):
        errors.append(f'(3) model {m} is covered by no AI threat model')

    # (7) Routes in the backlog.
    route_of = {r: [c['route']] + (['robustness requirements (AI-1.6)'] if c.get('robustness') else [])
                for c in classes.values() for r in c.get('rules') or []}
    class_routes = {k: [c['route']] + (['robustness requirements (AI-1.6)'] if c.get('robustness') else []) for k, c in classes.items()}
    items = {i['ticket']: i for i in backlog.get('items') or []}
    for i in items.values():
        want = set()
        for cat in i.get('categories') or []:
            want.update(route_of.get(cat, []) if not cat.startswith('coverage:') else class_routes.get(cat.split(':', 1)[1], []))
        if sorted(want) != sorted(i.get('routes') or []):
            errors.append(f"(7) {i['ticket']}: routes to {i.get('routes') or 'nothing'}, but its AI classes route to {sorted(want) or 'nothing'}")
    for p in profiles:
        for k, gap in (p.get('gaps') or {}).items():
            it = items.get(gap.get('ticket'))
            if not it or f"coverage:{k}" not in it.get('categories', []):
                errors.append(f"(7) {p.get('register')}: the coverage gap in {k} is not a backlog item")
    return errors


if __name__ == '__main__':
    found = check()
    if found:
        sys.exit('AI threat model check failed:\n  ' + '\n  '.join(found))
    prof = load('threat-models', 'ai-profiles.yaml')['profiles']
    tax = load('threat-models', 'ai-taxonomy.yaml')['classes']
    print(f"AI threat taxonomy: {len(tax)} classes over {sum(len(c['rules']) for c in tax.values())} engine rules. "
          f"{len(prof)} AI threat models answer the standard, with "
          f"{sum(len(p.get('gaps') or {}) for p in prof)} coverage gaps routed to the backlog")
