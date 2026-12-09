"""Validate, route, and carry forward an application intake request. AP-1.2.1 to AP-1.2.4.

The Application Intake request type is defined in intake.yaml. This module holds its
logic, which the Automation for Jira rule and the threat model both follow:
  validate(form, request)  the request answers every field and question, with options
                           the question offers, None alone, and a build answer never
                           mixed with "Commercial or open-source software only"
  route(form, request)     the SABER outcomes whose linked items open on approval
  prefill(form, request)   the library answers as 01-metadata.yml questions, each
                           marked unconfirmed until the threat model confirms it

Run from the repository root to route a filed record:
  python infra/jira/intake.py infra/jira/records/<record>.yaml
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
COTS = 'Commercial or open-source software only'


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
    dd = answers(request, 'Development and delivery', form['unconfirmed_marker'])
    if COTS in dd and len(dd) > 1:
        errors.append(f'Development and delivery: {COTS!r} cannot be combined with a build answer')
    extra = set((request.get('answers') or {})) - {q['item'] for q in form['questions']}
    for x in sorted(extra):
        errors.append(f'{x!r} is not a question on the form')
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
