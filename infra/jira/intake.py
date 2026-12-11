"""Validate, route, and carry forward an application intake request. AP-1.2.1 to AP-1.2.4.

The Application Intake request type is defined in intake.yaml. This module holds its
logic, which the Automation for Jira rule and the threat model both follow:
  validate(form, request)  the request answers every field and question, with options
                           the question offers, None alone, and a build answer never
                           mixed with "Commercial or open-source software only", and
                           an exposed API given its schema
  route(form, request)     the SABER outcomes whose linked items open on approval
  prefill(form, request)   the library answers as 01-metadata.yml questions, each
                           marked unconfirmed until the threat model confirms it
  is_ai(form, request)     the request has an AI answer other than None
  validate_ai(form, req)   an AI request completes the AI section and its questions
  propose_tier(form, req)  the tier the AI answers give, under the charter's criteria
  rigor(form, request)     the threat model rigor the answers require, full or
                           data-flow, under ASP Section 2. AP-1.4.3

Run from the repository root to route a filed record:
  python infra/jira/intake.py infra/jira/records/<record>.yaml
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools', 'ai'))
from tiers import tier
COTS = 'Commercial or open-source software only'
AI_ITEMS = ('AI use and model sourcing', 'Agent capabilities', 'AI inputs and outputs')
API_OPTIONS = ('Public or B2B API', 'Internal or service-to-service API', 'GraphQL', 'WebSockets', 'Webhook receiver')


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'intake.yaml'), encoding='utf-8'))


def answers(request, item, marker='[ANSWER REQUIRED]'):
    """The options selected for an item, without the unconfirmed marker."""
    raw = (request.get('answers') or {}).get(item)
    return [] if raw is None else [a.replace(marker, '').strip() for a in str(raw).split(',') if a.strip()]


def validate(form, request):
    errors = []
    for f in form['fields']:
        if not str((request.get('fields') or {}).get(f['id']) or '').strip():
            errors.append(f"field {f['id']!r} is empty")
    for q in form['questions']:
        got = answers(request, q['item'], form['unconfirmed_marker'])
        if not got:
            errors.append(f"question {q['item']!r} is unanswered")
            continue
        for a in got:
            if a not in q['options']:
                errors.append(f"question {q['item']!r}: {a!r} is not one of its options")
        if q['select'] == 'one' and len(got) > 1:
            errors.append(f"question {q['item']!r} takes one answer")
        if 'None' in got and len(got) > 1:
            errors.append(f"question {q['item']!r}: None cannot be combined with another answer")
    exposed = answers(request, 'Interfaces exposed', form['unconfirmed_marker'])
    schemas = str((request.get('fields') or {}).get('api_schemas') or '').strip()
    if any(a in API_OPTIONS for a in exposed) and schemas == 'None':
        errors.append('an API it exposes needs its schema, so the API inventory has something to compare with')
    dd = answers(request, 'Development and delivery', form['unconfirmed_marker'])
    if COTS in dd and len(dd) > 1:
        errors.append(f'Development and delivery: {COTS!r} cannot be combined with a build answer')
    extra = set((request.get('answers') or {})) - {q['item'] for q in form['questions']}
    for x in sorted(extra):
        errors.append(f'{x!r} is not a question on the form')
    return errors


def is_ai(form, request):
    return any(a != 'None' for i in AI_ITEMS for a in answers(request, i, form['unconfirmed_marker']))


def criteria(form, request):
    """The tier criteria the AI section's answers set, or None if any answer is invalid."""
    c = {'data': [], 'reach': []}
    got = (request.get('ai') or {}).get('answers') or {}
    for q in form['ai_section']['questions']:
        picked = [a.strip() for a in str(got.get(q['item']) or '').split(',') if a.strip()]
        opts = {o['option']: o['sets'] for o in q['options']}
        if not picked or any(p not in opts for p in picked) or (q['select'] == 'one' and len(picked) > 1):
            return None
        for p in picked:
            for k, v in opts[p].items():
                if k in ('data', 'reach'):
                    c[k].append(v)
                else:
                    c[k] = v
    return c if all(k in c for k in ('affects_flight', 'acts', 'output', 'reviewed')) else None


def propose_tier(form, request):
    c = criteria(form, request)
    return tier(c) if c else None


def validate_ai(form, request):
    """An AI request completes the AI section, answers its questions, and proposes the tier they give."""
    errors = []
    ai = request.get('ai') or {}
    for f in form['ai_section']['fields']:
        if not str((ai.get('fields') or {}).get(f['id']) or '').strip():
            errors.append(f"AI field {f['id']!r} is empty")
    got = ai.get('answers') or {}
    for q in form['ai_section']['questions']:
        picked = [a.strip() for a in str(got.get(q['item']) or '').split(',') if a.strip()]
        opts = [o['option'] for o in q['options']]
        if not picked:
            errors.append(f"AI question {q['item']!r} is unanswered")
        elif any(p not in opts for p in picked) or (q['select'] == 'one' and len(picked) > 1):
            errors.append(f"AI question {q['item']!r}: {', '.join(picked)!r} is not a valid answer")
    proposed = propose_tier(form, request)
    if proposed and ai.get('proposed_tier') != proposed:
        errors.append(f"the AI section proposes {ai.get('proposed_tier')}, but its answers give {proposed}")
    if not request.get('ai_use_case'):
        errors.append('the AI request names no use case in the inventory')
    return errors


def route(form, request):
    opened = []
    for r in form['routing']:
        w = r['when']
        if w == 'always':
            hit = True
        else:
            items = w['item'] if isinstance(w['item'], list) else [w['item']]
            got = [a for i in items for a in answers(request, i, form['unconfirmed_marker'])]
            hit = any(a in w['any_of'] for a in got) if 'any_of' in w else any(a != w['any_but'] for a in got)
        if hit:
            opened += [o for o in r['open'] if o not in opened]
    return opened


def rigor(form, request):
    """The threat model rigor the request's answers require: full or data-flow."""
    for w in form['rigor']['full_when']:
        if any(a in w['any_of'] for a in answers(request, w['item'], form['unconfirmed_marker'])):
            return 'full'
    return form['rigor']['otherwise']


def prefill(form, request):
    """The library questions, ready for the threat model's 01-metadata.yml."""
    m = form['unconfirmed_marker']
    return {f"Feature: {q['item']}": f"{', '.join(answers(request, q['item'], m))} {m}"
            for q in form['questions'] if q['source'] == 'library'}


if __name__ == '__main__':
    form, req = load(), yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errors = validate(form, req)
    if errors:
        sys.exit('\n'.join(errors))
    print(json.dumps({'opens': route(form, req), 'questions': prefill(form, req)}, indent=1))
