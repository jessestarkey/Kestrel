"""Prove the intake logic routes requests, and check.py rejects broken settings.

Part one routes sample requests and validates bad answers. Part two writes edited copies
of intake.yaml and the ASP, and expects check.py to fail on each.
Run from the repository root: python infra/jira/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import intake as I

form = I.load()
failed = []
BASE = {q['item']: 'None' if 'None' in q['options'] else q['options'][-1] for q in form['questions']}
BASE.update({'Users and exposure': 'Internal users', 'Development and delivery': 'Custom-developed code'})
FIELDS = {f['id']: 'set' for f in form['fields']}


def req(**answers):
    a = dict(BASE)
    a.update({k.replace('_', ' '): v for k, v in answers.items()})
    return {'fields': FIELDS, 'answers': a}


# Part one: routing. Each case is (request, outcomes it must open, outcomes it must not).
ROUTES = {
    'a built service': (req(), {'GV-5.11', 'AP-4.7', 'AP-1.3', 'AP-1.4'}, {'GV-3.1', 'AI-1.1'}),
    'a COTS product': (req(Development_and_delivery=I.COTS), {'GV-5.11', 'AP-4.7', 'GV-3.1', 'AP-1.4.5', 'DI-3.4.2', 'DI-4.8'},
                       {'AP-1.3', 'AI-1.1'}),
    'an agent': (req(Agent_capabilities='Tool calls, MCP servers', AI_use_and_model_sourcing='Vendor-hosted model'),
                 {'AP-1.3', 'AP-1.4', 'AI-1.1', 'AI-1.7'}, set()),
    'a service with a SaaS part': (req(**{'Vendor-hosted or SaaS components': 'Yes'}), {'AP-1.4', 'GV-3.1'}, set()),
    'an AI answer still unconfirmed': (req(AI_inputs_and_outputs='Prompts from end users [ANSWER REQUIRED]'), {'AI-1.1'}, set()),
    'an exposed API': (req(Interfaces_exposed='Internal or service-to-service API'), {'AP-3.4', 'AP-5.7', 'DE-2.4'}, {'GV-5.6', 'AI-8.3'}),
    'personal information': (req(Sensitive_data_handled='Personal information'), {'CO-4.2.1'}, set()),
    'no personal information': (req(), set(), {'CO-4.2.1'}),
    'search alone is not an API': (req(Interfaces_exposed='Search over an index'), set(), {'AP-3.4', 'AP-5.7', 'DE-2.4'}),
    'calls to other services': (req(APIs_it_calls='Internal services, Partner or outside services, Third-party model APIs'),
                                {'AP-5.7', 'GV-5.6', 'AI-8.3'}, {'AP-3.4'}),
}
for name, (r, need, never) in ROUTES.items():
    errs, got = I.validate(form, r), set(I.route(form, r))
    ok = not errs and need <= got and not (never & got)
    failed += [] if ok else [name]
    print(f"{'routed' if ok else 'MISROUTED'}: {name}")
pre = I.prefill(form, req())
if not pre or not all(v.endswith(form['unconfirmed_marker']) for v in pre.values()) or 'Feature: Reach into the fleet' in pre:
    failed.append('prefill marks every library answer unconfirmed, and carries no KESTREL question')

BAD = {
    'an option the question lacks': req(Users_and_exposure='Everyone'),
    'None with another answer': req(Agent_capabilities='None, Tool calls'),
    'two answers to a one-answer question': req(**{'Reach into the fleet': 'Yes, No'}),
    'COTS mixed with a build answer': req(Development_and_delivery=f'{I.COTS}, Custom-developed code'),
    'a question left unanswered': {'fields': FIELDS, 'answers': {k: v for k, v in BASE.items() if k != 'Sensitive data handled'}},
    'a field left empty': {'fields': {**FIELDS, 'product_owner': ''}, 'answers': BASE},
    'an exposed API with no schema': {'fields': {**FIELDS, 'api_schemas': 'None'}, 'answers': {**BASE, 'Interfaces exposed': 'GraphQL'}},
}
for name, r in BAD.items():
    ok = bool(I.validate(form, r))
    failed += [] if ok else [name]
    print(f"{'invalid' if ok else 'ACCEPTED'}: {name}")


# The AI section. A sound AI request proposes the tier its answers give.
def ai_req(**changes):
    r = req(AI_use_and_model_sourcing='Vendor-hosted model')
    r['ai_use_case'] = 'AIUC-007'
    r['ai'] = {'fields': {f['id']: 'set' for f in form['ai_section']['fields']},
               'answers': {'Data': 'None of these', 'Origin': 'Used as the provider delivers it', 'Reach': 'KESTREL users',
                           'Effect': 'Proposes code changes a person approves', 'Consequence': 'No'},
               'proposed_tier': 'Moderate'}
    for k, v in changes.items():
        if k == 'field':
            r['ai']['fields'][v] = ''
        elif k == 'use_case':
            r.pop('ai_use_case')
        elif k == 'tier':
            r['ai']['proposed_tier'] = v
        else:
            r['ai']['answers'][k] = v
    return r


TIERS = {'an agent acting alone proposes High': (dict(Effect='Takes effect without a person approving it', tier='High'), 'High'),
         'partner reach proposes Moderate for support': (dict(Effect='Internal support with no mission effect', Reach='KESTREL users, Mission partners', tier='Moderate'), 'Moderate'),
         'internal support proposes Low': (dict(Effect='Internal support with no mission effect', tier='Low'), 'Low')}
for name, (ch, want) in TIERS.items():
    r = ai_req(**ch)
    ok = not I.validate_ai(form, r) and I.propose_tier(form, r) == want
    failed += [] if ok else [name]
    print(f"{'proposed' if ok else 'MISPROPOSED'}: {name}")
AI_BAD = {
    'a sound AI request': (ai_req(), False),
    'an AI field left empty': (ai_req(field='model_owner'), True),
    'an AI answer the question lacks': (ai_req(Reach='Everyone'), True),
    'two answers to a one-answer AI question': (ai_req(Consequence='Yes, No'), True),
    'a proposed tier the answers do not give': (ai_req(tier='Low'), True),
    'an AI request naming no use case': (ai_req(use_case=True), True),
}
for name, (r, bad) in AI_BAD.items():
    ok = bool(I.validate_ai(form, r)) == bad
    failed += [] if ok else [name]
    print(f"{'as expected' if ok else 'WRONG'}: {name}")

# Part two: broken settings.
FORM = open(os.path.join(HERE, 'intake.yaml'), encoding='utf-8').read()
ASP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
BROKEN = {
    'a field the ASP does not list': ('form', '    label: The expected delivery date', '    label: The go-live date'),
    'a question the ASP does not list': ('asp', '- **Called by AI agents.**', '- **Agent callers.**'),
    'questions out of the ASP order': ('form', '  - item: Users and exposure\n    source: library\n    select: multiple\n    options: [Internal users, Mission partners, Public users, Internet-facing endpoints]\n  - item: Interfaces exposed\n',
                                       '  - item: Interfaces exposed\n    source: library\n    select: multiple\n    options: [Internal users, Mission partners, Public users, Internet-facing endpoints]\n  - item: Users and exposure\n'),
    'an option holding a comma': ('form', 'options: [Administrative interface, Vendor remote support, None]', "options: [Administrative interface, 'Vendor remote support, or both', None]"),
    'an import with no commit': ('form', 'commit: 77b9e672de541348f6316743cd77d9be86a86275', 'commit: main'),
    'an API with no inventory entry': ('form', '    open: [AP-3.4, AP-5.7, DE-2.4]', '    open: [AP-3.4, DE-2.4]'),
    'a library copy that is not in the repository': ('form', 'file: threat-models/models/central-security-repo/libraries/01-metadata-lib.yml', 'file: threat-models/libraries/01-metadata-lib.yml'),
    'a rigor rule that leaves out agents': ('form', "    - { item: Called by AI agents, any_of: ['Yes'] }\n", ''),
    'a rigor rule on an option the form lacks': ('form', '{ item: Reach into the fleet, any_of: [', '{ item: Reach into the fleet, any_of: [Sometimes, '),
    'a way around the approval': ('form', 'transitions: [Approve, Decline]', 'transitions: [Approve, Decline, Skip approval]'),
    'an approver other than the PMO ISSE': ('form', 'approvers: [PMO ISSE]', 'approvers: [Product owner]'),
    'built software with no threat model': ('form', '    open: [AP-1.3, AP-1.4]', '    open: [AP-1.3]'),
    'COTS with no vendor assessment': ('form', '    open: [GV-3.1, AP-1.4.5, DI-3.4.2, DI-4.8]', '    open: [AP-1.4.5, DI-3.4.2, DI-4.8]'),
    'a route to no SABER outcome': ('form', '    open: [AI-1.1, AI-1.7]', '    open: [AI-1.99, AI-1.7]'),
    'an AI request with no threat model at intake': ('form', '    open: [AI-1.1, AI-1.7]', '    open: [AI-1.1]'),
    'an AI review the board does not decide': ('form', 'decides: AI/ML Governance Review Board', 'decides: PMO ISSE'),
    'an approval with no privacy handoff': ('form', '    open: [AI-1.2]', '    open: []'),
    'an AI question the AISP does not list': ('form', '    - item: Consequence', '    - item: Impact'),
    'an AI field the AISP does not list': ('form', '      label: The model owner in the ML Team', '      label: The data scientist'),
    'a filed record the form now rejects': ('form', 'options: [Internal users, Mission partners, Public users, Internet-facing endpoints]',
                                            'options: [KESTREL staff, Mission partners, Public users, Internet-facing endpoints]'),
}
for name, (which, old, new) in BROKEN.items():
    texts = {'form': FORM, 'asp': ASP}
    assert texts[which].count(old) == 1, f'{name}: the case no longer matches its file'
    texts[which] = texts[which].replace(old, new)
    paths = []
    for t in texts.values():
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
            f.write(t)
        paths.append(f.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), *paths], capture_output=True, text=True)
    for x in paths:
        os.unlink(x)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

if failed:
    sys.exit(f'{len(failed)} cases failed: {", ".join(failed)}')
print(f'{len(ROUTES)} requests routed, {len(BAD)} bad answers refused, {len(TIERS)} AI tiers proposed, '
      f'{len(AI_BAD)} AI sections judged, and {len(BROKEN)} broken settings rejected')
